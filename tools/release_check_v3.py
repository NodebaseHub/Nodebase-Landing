"""NodeBase release check for the v3 site (Field Notes). Run from the repo root:
    python tools/release_check_v3.py
Rebuilds production/v3 from content/ first, then checks the output.
FAIL = do not merge or launch. WARN = known issue, allowed only if JT accepts it.
(tools/release_check.py is the old v2.2 check; it is retired when v3 goes live.)"""
import os, re, json, sys, subprocess, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, 'production', 'v3')
GA4 = 'G-WK983SLBZX'
EVENTS = ['cafe_card_click', 'get_directions_click', 'curator_profile_click', 'discovery_directions_click',
          'whatsapp_join_click', 'scroll_depth_90', 'map_loaded']          # v2.2 names, must survive
EXTRA = ['language_switch', 'gathering_view', 'scroll_depth', 'time_on_page', 'pick_view', 'area_view', 'area_jump_click',
         'browse_mode_start', 'nav_click', 'internal_link_click', 'cafe_owner_contact_click']   # v3 additions, see docs/GA4-Measurement-Plan.md                              # additive in v3
OLD_URLS = ['index-zh', 'cafe-hoppers', 'cafe-hoppers-zh', 'cafe-owners', 'cafe-owners-zh',
            'contact', 'contact-zh', 'privacy', 'privacy-zh']
SECTIONS = ['', 'curators/', 'picks/', 'gatherings/', 'about/', 'contact/', 'privacy/']
SITE_EXT = {'.html', '.css', '.js', '.png', '.jpg', '.jpeg', '.webp', '.woff2', '.svg', '.ico', '.xml', '.txt'}
ALLOWED_OTHER = {'_headers', '_redirects'}
LEAKS = [r'\bCursor\b', r'\bClaude\b', r'cryptocafe', r'investor', r'@gmail\.com', r'C:\\', r'Users\\', r'OpenClaw',
         r'\bPWA\b', r'Phase [0-9]', r'draft', r'TODO', r'lorem']
DRIFT = [r'\bplatform\b', r'\bdirectory\b', r'\bloyalty\b', r'\brewards?\b', r'\btokens?\b', r'\bcrypto\b', r'\bCRM\b',
         r'\bratings?\b', r'\breviews?\b', r'\bapp\b']
IMG_WARN_KB = 250
res = []
def add(level, check, msg): res.append((level, check, msg))
def read(p): return open(p, encoding='utf-8').read()

# 0. Rebuild from content (the build itself validates data and stops on errors)
r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'build_site.py')], capture_output=True, text=True)
if r.returncode != 0: print('FAIL build:', r.stdout, r.stderr); sys.exit(1)
add('INFO', 'build', r.stdout.strip())

cur = json.load(open(os.path.join(ROOT, 'content', 'curators.json'), encoding='utf-8'))
slugs = [c['slug'] for c in cur['curators']]
n_picks = sum(1 for c in cur['curators'] for p in c['picks'] if p.get('status') != 'hidden')

# 1. Only site files are public
for dp, _, fs in os.walk(WEB):
    for f in fs:
        if f in ALLOWED_OTHER: continue
        if os.path.splitext(f)[1].lower() not in SITE_EXT: add('FAIL', 'served-files', f'non-site file is public: {os.path.relpath(os.path.join(dp, f), WEB)}')

# 2. Every page exists in EN and 繁中
expected = SECTIONS + [f'curators/{s}/' for s in slugs]
pages = {}
for path in expected:
    for pre in ('', 'zh/'):
        fp = os.path.join(WEB, pre + path, 'index.html')
        if not os.path.exists(fp): add('FAIL', 'parity', f'missing /{pre}{path}'); continue
        pages['/' + pre + path] = read(fp)
if not os.path.exists(os.path.join(WEB, '404.html')): add('FAIL', '404', 'no 404.html (unknown links would show the home page)')
else: pages['/404.html'] = read(os.path.join(WEB, '404.html'))

js = ''.join(read(f) for f in glob.glob(os.path.join(WEB, 'assets', 'js', '*.js')))
titles = {}
for u, s in pages.items():
    nf = u == '/404.html'
    if s.count('googletagmanager.com/gtag/js?id=' + GA4) != 1 or f'data-ga4="{GA4}"' not in s: add('FAIL', 'ga4', f'{u}: GA4 loader missing or duplicated')
    if len(re.findall(r'<h1\b', s)) != 1: add('FAIL', 'a11y', f'{u}: needs exactly one h1')
    if re.search(r'<img(?![^>]*\balt=)', s): add('FAIL', 'a11y', f'{u}: image without alt text')
    if re.search(r'\sstyle="', s): add('FAIL', 'security', f'{u}: inline style (blocked by the CSP)')
    if re.search(r'<script(?![^>]*(src=|application/ld\+json))', s): add('FAIL', 'security', f'{u}: inline script (blocked by the CSP)')
    if re.search(r'href="http://', s): add('FAIL', 'security', f'{u}: http:// link')
    lang = re.search(r'<html[^>]*lang="([^"]+)"', s).group(1)
    if u.startswith('/zh/') and lang != 'zh-Hant-HK': add('FAIL', 'parity', f'{u}: html lang {lang}')
    if not nf:
        if 'noindex' in s: add('FAIL', 'seo', f'{u}: noindex')
        for tag, pat in (('description', r'name="description" content="[^"]{15,}'), ('canonical', r'rel="canonical"'),
                         ('og:image', r'property="og:image"'), ('hreflang zh-HK', r'hreflang="zh-HK"'), ('hreflang x-default', r'hreflang="x-default"')):
            if not re.search(pat, s): add('FAIL', 'seo', f'{u}: no {tag}')
        t = re.search(r'<title>(.*?)</title>', s).group(1)
        if t in titles: add('WARN', 'seo', f'{u}: same title as {titles[t]}')
        titles[t] = u
    text = re.sub(r'<script.*?</script>|<[^>]+>', ' ', s, flags=re.S)
    for pat in LEAKS:
        if re.search(pat, text, re.I): add('FAIL', 'leak', f'{u}: matches {pat}')
    for pat in DRIFT:
        m = re.search(pat, text, re.I)
        if m: add('WARN', 'positioning', f'{u}: says "{m.group(0)}" - check against locked positioning')

# 3. GA4 events: same names as v2.2, all wired
allhtml = ''.join(pages.values())
for ev in EVENTS + EXTRA:
    if f'data-ga="{ev}"' not in allhtml and f"'{ev}'" not in js: add('FAIL', 'ga4', f'event {ev} not wired anywhere')
if 'nodebasehub' not in js: add('WARN', 'ga4', 'GA4 not limited to the live domain (previews will count as visits)')

# 3b. /join ad landing page (served as join.html so UTM query strings survive)
jp = os.path.join(WEB, 'join.html')
if not os.path.exists(jp): add('FAIL', 'join', 'no join.html (ads link to /join)')
else:
    js_ = read(jp)
    if 'noindex' not in js_: add('FAIL', 'join', 'join page must be noindex')
    if 'chat.whatsapp.com' not in js_: add('FAIL', 'join', 'join page has no visible WhatsApp link')
    jsrc = re.search(r'src="(/assets/js/join\.[^"]+)"', js_)
    if not jsrc or 'whatsapp_join_click' not in read(os.path.join(WEB, jsrc.group(1).lstrip('/'))): add('FAIL', 'join', 'join page does not send whatsapp_join_click')
    if re.search(r'^/join\b', read(os.path.join(WEB, '_redirects')), re.M): add('FAIL', 'join', '_redirects catches /join (would drop UTM codes)')

# 4. Content matches the data
picks_html = pages.get('/picks/', '')
m = re.search(r'<ul class="cards">', picks_html)
shown = len(set(re.findall(r'data-ga="cafe_card_click" data-ga-cafe-name="([^"]+)" data-ga-recommender="([^"]+)"', picks_html)))
if shown != n_picks: add('FAIL', 'content', f'Picks page shows {shown} picks, data has {n_picks}')
for c in cur['curators']:
    if not c.get('consent_named'): add('FAIL', 'consent', f'{c["slug"]}: no consent to be named')
    if 'draft' in (c.get('descriptor_status') or ''): add('WARN', 'content', f'{c["slug"]}: one-liner is still a draft awaiting JT')
    for p in c['picks']:
        if not p.get('quote'): add('WARN', 'content', f'{c["slug"]}/{p["slug"]}: no quote yet')
        if not p.get('location'): add('WARN', 'content', f'{c["slug"]}/{p["slug"]}: area to confirm')
pj = json.load(open(os.path.join(ROOT, 'content', 'pages.json'), encoding='utf-8'))
for k, v in pj.get('_status', {}).items():
    if 'draft' in v: add('WARN', 'content', f'{k} page copy: {v}')

# 5. Internal links all resolve
redir = {}
rp = os.path.join(WEB, '_redirects')
if os.path.exists(rp):
    for line in read(rp).splitlines():
        if line and not line.startswith('#'): a, b, *_ = line.split(); redir[a] = b
def exists(href):
    h = href.split('#')[0].split('?')[0]
    if not h: return True
    if h in redir: return True
    fp = os.path.join(WEB, h.lstrip('/'))
    return os.path.isfile(fp) or os.path.isfile(os.path.join(fp, 'index.html'))
bad = set()
for u, s in pages.items():
    for h in re.findall(r'(?:href|src|srcset)="(/[^"\s,]*)', s):
        if not exists(h): bad.add(f'{u} -> {h}')
for b in sorted(bad): add('FAIL', 'links', f'broken link {b}')

# 6. Old URLs keep working (301s) and Cloudflare files are right
for o in OLD_URLS:
    for v in (f'/{o}', f'/{o}.html'):
        if v not in redir and not os.path.isdir(os.path.join(WEB, v.lstrip('/'))): add('FAIL', 'redirects', f'old link {v} has no redirect')
        elif v in redir and not exists(redir[v]): add('FAIL', 'redirects', f'{v} redirects to missing {redir[v]}')
hd = read(os.path.join(WEB, '_headers')) if os.path.exists(os.path.join(WEB, '_headers')) else ''
for h in ('Content-Security-Policy', 'Strict-Transport-Security', 'X-Content-Type-Options', 'Referrer-Policy'):
    if h not in hd: add('FAIL', 'headers', f'_headers missing {h}')
rb = read(os.path.join(WEB, 'robots.txt'))
if 'Sitemap:' not in rb: add('WARN', 'seo', 'robots.txt has no sitemap line')
if re.search(r'investor|join-the-mission', rb, re.I): add('FAIL', 'leak', 'robots.txt advertises hidden pages')
sm = read(os.path.join(WEB, 'sitemap.xml'))
for loc in re.findall(r'<loc>https://nodebasehub\.com(/[^<]*)</loc>', sm):
    if not exists(loc): add('FAIL', 'seo', f'sitemap lists missing page {loc}')

# 7. Weight
for f in glob.glob(os.path.join(WEB, 'assets', 'img', '*')):
    kb = os.path.getsize(f) // 1024
    if kb > IMG_WARN_KB: add('WARN', 'speed', f'{os.path.basename(f)} is {kb} KB')
tot = sum(os.path.getsize(f) for f in glob.glob(os.path.join(WEB, '**', '*'), recursive=True) if os.path.isfile(f)) / 1048576
add('INFO', 'speed', f'whole site {tot:.1f} MB, {len(pages)} pages')

# report
fails = [x for x in res if x[0] == 'FAIL']; warns = [x for x in res if x[0] == 'WARN']
for lv in ('FAIL', 'WARN', 'INFO'):
    for x in res:
        if x[0] == lv: print(f'{x[0]:4} [{x[1]}] {x[2]}')
print(f'\nRESULT: {"NO-GO" if fails else "GO"}  ({len(fails)} FAIL, {len(warns)} WARN)')
sys.exit(1 if fails else 0)
