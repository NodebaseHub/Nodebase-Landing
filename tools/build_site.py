"""Build the Café Hoppers v3 site (Field Notes) from content/*.json into production/v3.
Usage (from repo root):  python3 tools/build_site.py
Needs: Python 3.9+ and Pillow (pip install pillow). Nothing else.
Design and decisions: docs/adr/. Do not hand-edit files in production/v3: they are regenerated."""
import json, os, re, sys, shutil, hashlib, html
from datetime import date
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'production', 'v3')
SRC_IMG = os.path.join(ROOT, 'production', 'v2.2')   # original photos (move to assets/photos at launch)
TPL = os.path.join(ROOT, 'templates')
WIDTHS = (480, 960)   # largest display slot is ~460 CSS px, so 960 covers 2x screens
LANGS = ('en', 'zh')
HL = {'en': 'en', 'zh': 'zh-Hant-HK'}
OGL = {'en': 'en_HK', 'zh': 'zh_HK'}

def load(n): return json.load(open(os.path.join(ROOT, 'content', n), encoding='utf-8'))
D, G, S = load('curators.json'), load('gatherings.json'), load('site.json')
SITE, T = S['site'], S['t']
e = lambda s: html.escape(s or '', quote=True)
def q(s): return (s or '').strip().strip('"').strip('“”')

# ---------- validation (fail loudly, never publish a broken page) ----------
def validate():
    errs = []
    for f, d in (('curators.json', D), ('gatherings.json', G), ('site.json', S)):
        if d.get('_schema_version') != 2: errs.append(f'{f}: _schema_version must be 2')
    slugs = set()
    for c in D['curators']:
        for k in ('slug', 'name', 'initial'):
            if not c.get(k): errs.append(f"{c.get('id')}: missing {k}")
        if c['slug'] in slugs: errs.append(f"duplicate curator slug {c['slug']}")
        slugs.add(c['slug'])
        if not c.get('consent_named'): errs.append(f"{c['slug']}: consent_named is not true (see Consent Register)")
        for k in ('descriptor', 'territory'):
            for lg in LANGS:
                if not (c.get(k) or {}).get(lg): errs.append(f"{c['slug']}: missing {k}.{lg}")
        ps = set()
        for p in c['picks']:
            if not p.get('slug'): errs.append(f"{c['slug']}/{p.get('name')}: missing slug")
            if p.get('slug') in ps: errs.append(f"{c['slug']}: duplicate pick slug {p['slug']}")
            ps.add(p.get('slug'))
            if not (p.get('maps_url') or p.get('branches')): errs.append(f"{c['slug']}/{p['slug']}: no map link")
            if p.get('photo') and not os.path.exists(os.path.join(SRC_IMG, p['photo'])): errs.append(f"missing photo {p['photo']}")
            for u in [p.get('maps_url')] + [b['maps_url'] for b in (p.get('branches') or [])]:
                if u and not u.startswith('https://'): errs.append(f"{p['slug']}: non-https link")
    if errs: sys.exit('STOP - fix content first:\n  ' + '\n  '.join(errs))

# ---------- helpers ----------
def url(lang, path=''):
    return ('/zh/' if lang == 'zh' else '/') + path
def live_picks(c): return [p for p in c['picks'] if p.get('status') != 'hidden']
ALL = [(c, p) for c in D['curators'] for p in live_picks(c)]
def t(lang, k, **kw):
    s = T[lang][k]
    return s.format(**kw) if kw else s
def area(p, lang):
    return (p.get('location') or {}).get(lang)

IMG_CACHE = {}
def picture(src, alt, sizes, cls='', eager=False):
    """Responsive WebP + JPEG from an original photo. Returns <picture> HTML."""
    from PIL import Image, ImageOps
    if src not in IMG_CACHE:
        path = os.path.join(SRC_IMG, src)
        stem = re.sub(r'[^a-z0-9]+', '-', os.path.splitext(os.path.basename(src))[0].lower()).strip('-')
        im = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
        out = os.path.join(OUT, 'assets', 'img'); os.makedirs(out, exist_ok=True)
        ws = [w for w in WIDTHS if w < im.width] + [min(im.width, WIDTHS[-1])]
        ws = sorted(set(ws))
        for w in ws:
            h = round(im.height * w / im.width)
            r = im.resize((w, h), Image.LANCZOS)
            for ext, kw in (('webp', dict(quality=78, method=6)), ('jpg', dict(quality=80, optimize=True, progressive=True))):
                fp = os.path.join(out, f'{stem}-{w}.{ext}')
                if not os.path.exists(fp): r.save(fp, **kw)
        IMG_CACHE[src] = (stem, ws, im.width, im.height)
    stem, ws, W, H = IMG_CACHE[src]
    ss = lambda ext: ', '.join(f'/assets/img/{stem}-{w}.{ext} {w}w' for w in ws)
    mid = ws[1] if len(ws) > 1 else ws[0]
    load = 'eager" fetchpriority="high' if eager else 'lazy'
    return (f'<picture><source type="image/webp" srcset="{ss("webp")}" sizes="{sizes}">'
            f'<img src="/assets/img/{stem}-{mid}.jpg" srcset="{ss("jpg")}" sizes="{sizes}" width="{W}" height="{H}" '
            f'alt="{e(alt)}" loading="{load}" decoding="async"{(" class=" + chr(34) + cls + chr(34)) if cls else ""}></picture>')

def asset(name):
    """Copy a template asset with a content hash in its name (safe long caching)."""
    src = open(os.path.join(TPL, name), 'rb').read()
    h = hashlib.sha1(src).hexdigest()[:8]
    base, ext = os.path.splitext(name)
    d = os.path.join(OUT, 'assets', 'css' if ext == '.css' else 'js'); os.makedirs(d, exist_ok=True)
    fn = f'{base}.{h}{ext}'; open(os.path.join(d, fn), 'wb').write(src)
    return f"/assets/{'css' if ext == '.css' else 'js'}/{fn}"

WA = '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3a.5.5 0 0 0 0-.5l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.7-1.2 2.2 2.2 0 0 0 .2-1.2c-.1-.1-.3-.2-.5-.3z"/></svg>'

def join_btn(lang, where, cls='btn', short=False):
    lab = f'<span class="long">{t(lang, "join")}</span><span class="short" hidden>{t(lang, "join_short")}</span>' if short else t(lang, 'join')
    return (f'<a class="{cls}" href="{e(SITE["whatsapp"])}" target="_blank" rel="noopener" '
            f'data-ga="whatsapp_join_click" data-ga-location="{where}">{WA}{lab}</a>')

# ---------- layout ----------
def layout(lang, path, title, desc, body, page, current=None, jsonld=None, og_image=None):
    other = 'zh' if lang == 'en' else 'en'
    canon = SITE['url'] + url(lang, path)
    nav = ''.join(f'<a href="{url(lang, k + "/")}"{" aria-current=page" if current == k else ""}>{v}</a>' for k, v in T[lang]['nav'].items())
    ogi = og_image or SITE['url'] + '/assets/og-share.jpg'
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ''
    return f'''<!doctype html>
<html lang="{HL[lang]}" data-ga4="{SITE['ga4']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="en" href="{SITE['url'] + url('en', path)}">
<link rel="alternate" hreflang="zh-HK" href="{SITE['url'] + url('zh', path)}">
<link rel="alternate" hreflang="x-default" href="{SITE['url'] + url('en', path)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Café Hoppers HK">
<meta property="og:locale" content="{OGL[lang]}"><meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}">
<meta property="og:image" content="{ogi}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F4EEE3">
<link rel="icon" type="image/png" href="/assets/favicon.png">
<link rel="preload" href="/assets/fonts/fraunces-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{CSS}">
<script async src="https://www.googletagmanager.com/gtag/js?id={SITE['ga4']}"></script>
<script defer src="{JS}"></script>
{ld}
</head>
<body data-page="{page}" class="{page}">
<a class="skip" href="#main">{t(lang, 'skip')}</a>
<header class="hd"><div class="wrap">
<a class="logo" href="{url(lang)}">Café Hoppers<small>HK · NodeBase</small></a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav">{t(lang, 'menu')}</button>
<nav class="nav" id="site-nav" aria-label="Main">{nav}</nav>
<a class="lang" href="{url(other, path)}" hreflang="{HL[other]}" lang="{HL[other]}" aria-label="{t(lang, 'lang_label')}" data-ga="language_switch" data-ga-to="{other}">EN | 繁</a>
{join_btn(lang, page + '_header', 'btn', short=True)}
</div></header>
<main id="main">
{body}
</main>
<footer class="ft"><div class="wrap"><span>{t(lang, 'footer')}</span>
<nav aria-label="Footer">{nav}<a href="{url(lang, 'contact/')}">{t(lang, 'contact')}</a><a href="{url(lang, 'privacy/')}">{t(lang, 'privacy')}</a></nav></div></footer>
</body>
</html>
'''

# ---------- components ----------
def mg(name): return f'<span class="mg" aria-hidden="true">{e(name[0])}</span>'

def maps_links(c, p, lang):
    if p.get('branches'):
        return '<p class="maps">' + ''.join(
            f'<a href="{e(b["maps_url"])}" target="_blank" rel="noopener" data-ga="get_directions_click" data-ga-cafe-name="{e(b["id"])}" '
            f'data-ga-recommender="{e(c["id"])}">{e(b["label"][lang])} ↗</a>' for b in p['branches']) + '</p>'
    return (f'<p class="maps"><a href="{e(p["maps_url"])}" target="_blank" rel="noopener" data-ga="get_directions_click" '
            f'data-ga-cafe-name="{e(p.get("directions_id") or p["id"])}" data-ga-recommender="{e(c["id"])}">{t(lang, "maps")} ↗</a></p>')

def pick_card(c, p, lang, h='h3'):
    img = picture(p['photo'], (p.get('photo_alt') or {}).get(lang) or p['name'], '(max-width:760px) 100vw, 380px') if p.get('photo') else ''
    quote = f'<blockquote>“{e(q(p["quote"]))}”</blockquote>' if p.get('quote') else f'<blockquote class="pending">{t(lang, "pending")}</blockquote>'
    tr = (p.get('try') or {}).get(lang)
    tr = f'<p class="tr">{e(tr)}</p>' if tr else ''
    return f'''<li class="card{'' if img else ' noimg'}" data-ga="cafe_card_click" data-ga-cafe-name="{e(p['id'])}" data-ga-recommender="{e(c['id'])}">{img}<div class="b">
<span class="mono">{e(area(p, lang) or t(lang, 'area_tbc'))}</span><{h}>{e(p['name'])}</{h}>{quote}{tr}{maps_links(c, p, lang)}
<a class="by" href="{url(lang, 'curators/' + c['slug'] + '/')}" data-ga="curator_profile_click" data-ga-curator-name="{e(c['id'])}">{mg(c['name'])}<span>{t(lang, 'picked_by')} <b>{e(c['name'])}</b></span></a></div></li>'''

def count_label(n, lang): return f'{n} {t(lang, "pick_one") if n == 1 else t(lang, "pick_many")}'

def toc_row(c, lang):
    n = len(live_picks(c))
    return (f'<li><a href="{url(lang, "curators/" + c["slug"] + "/")}" data-ga="curator_profile_click" data-ga-curator-name="{e(c["id"])}">'
            f'<span class="mono n">No.{c["order"]:02d}</span><span class="nm">{e(c["name"])}</span><span class="ds">{e(c["descriptor"][lang])}</span>'
            f'<span class="mono ar">{e(c["territory"][lang])}</span><span class="ct">{count_label(n, lang)}</span></a></li>')

def join_block(lang, where, h=None, p=None, stamp='café'):
    return f'''<section class="sec" aria-labelledby="join-{where}"><div class="join"><div><h2 id="join-{where}">{h or t(lang, 'join_h')}</h2><p>{e(p) if p else t(lang, 'join_p')}</p></div>
<div>{join_btn(lang, where)}<p class="fine">{t(lang, 'free')}</p></div><span class="stamp" aria-hidden="true">{e(stamp)}</span></div></section>'''

def gathering_card(g, lang):
    show = g.get('photo') if g.get('photo_consent') else g.get('fallback_photo')
    img = picture(show, g['photo_alt'][lang], '(max-width:760px) 100vw, 290px') if show else f'<div class="ph" aria-hidden="true">#{g["n"]}</div>'
    d = date.fromisoformat(g['date'])
    ds = f"{d.day} {d.strftime('%b %Y')}" if lang == 'en' else f'{d.year}年{d.month}月{d.day}日'
    who = g['host'][lang] if g.get('host') else ', '.join(g['attendees'])
    return f'''<li>{img}<span class="mono" style="display:block;margin-top:14px">#{g['n']} · {ds}</span><h3>{e(g['title'][lang])}</h3><p>“{e(g['story'])}”</p><p class="mono" style="margin-top:8px">{e(who)}</p></li>'''

# ---------- pages ----------
def home(lang):
    feat = [p for c, p in ALL if p['slug'] in ('moonary-coffee', 'kactus-koffee', 'sonnecad-coffee')]
    order = {'moonary-coffee': 0, 'kactus-koffee': 1, 'sonnecad-coffee': 2}
    feat.sort(key=lambda p: order[p['slug']])
    who = {p['slug']: c['name'] for c, p in ALL}
    pols = ''.join(f'<figure class="pol">{picture(p["photo"], (p.get("photo_alt") or {}).get(lang) or p["name"], "(max-width:760px) 150px, 290px", eager=i == 0)}'
                   f'<figcaption>{e(p["name"])}<span>{e(who[p["slug"]])}</span></figcaption></figure>' for i, p in enumerate(feat))
    latest, seen = [], set()   # newest first, max one pick per curator so the notebook shows several voices
    for c, p in sorted([(c, p) for c, p in ALL if p.get('added')], key=lambda x: x[1]['added'], reverse=True):
        if c['slug'] not in seen: latest.append((c, p)); seen.add(c['slug'])
    for c, p in ALL:   # top up with photographed picks from other curators (no date known)
        if len(latest) >= 6: break
        if c['slug'] not in seen and p.get('photo') and p.get('quote'): latest.append((c, p)); seen.add(c['slug'])
    latest = latest[:6]
    top = sorted(D['curators'], key=lambda c: (-len(live_picks(c)), c['order']))[:8]
    steps = ''.join(f'<li><b aria-hidden="true">{i + 1}.</b><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(T[lang]['how']))
    nC, nP, nG = len(D['curators']), len(ALL), len(G['gatherings'])
    body = f'''<div class="wrap">
<section class="hero"><div><p class="mono">{t(lang, 'brand_tag')}</p><h1>{t(lang, 'hero_h1')}</h1><p class="lede">{t(lang, 'hero_lede')}</p>
<div class="ctas">{join_btn(lang, 'home_hero', 'btn acc')}<a class="btn ghost" href="{url(lang, 'curators/')}">{t(lang, 'meet')}</a></div><p class="fine">{t(lang, 'free')}</p></div>
<div class="collage">{pols}</div></section>
<div class="ledger" role="list"><div role="listitem"><b>{nC}</b><span>{t(lang, 'stat_curators')}</span></div><div role="listitem"><b>{nP}</b><span>{t(lang, 'stat_picks')}</span></div><div role="listitem"><b>{nG}</b><span>{t(lang, 'stat_gatherings')}</span></div><div class="since" role="listitem"><span>{t(lang, 'stat_since')}</span></div></div>
<section class="sec" aria-labelledby="latest"><div class="sh"><h2 id="latest">{t(lang, 'latest_h')}</h2><a class="link" href="{url(lang, 'picks/')}">{t(lang, 'all_picks', n=nP)} →</a></div>
<ul class="cards">{''.join(pick_card(c, p, lang) for c, p in latest)}</ul></section>
<section class="sec" aria-labelledby="people"><div class="sh"><h2 id="people">{t(lang, 'cur_h')}</h2><a class="link" href="{url(lang, 'curators/')}">{t(lang, 'all_cur', n=nC)} →</a></div><ul class="toc">{''.join(toc_row(c, lang) for c in top)}</ul></section>
<section class="sec" aria-labelledby="how"><div class="sh"><h2 id="how">{t(lang, 'how_h')}</h2></div><ol class="steps">{steps}</ol></section>
<section class="sec" aria-labelledby="gath"><div class="sh"><div><h2 id="gath">{t(lang, 'gath_h')}</h2><p class="sub">{t(lang, 'gath_s')}</p></div><a class="link" href="{url(lang, 'gatherings/')}">{t(lang, 'all_gath')} →</a></div>
<ul class="gal">{''.join(gathering_card(g, lang) for g in G['gatherings'])}</ul></section>
{join_block(lang, 'home_footer')}
</div>'''
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Organization', 'name': 'Café Hoppers HK', 'url': SITE['url'], 'parentOrganization': {'@type': 'Organization', 'name': 'NodeBase'}},
        {'@type': 'WebSite', 'name': 'Café Hoppers HK', 'url': SITE['url'], 'inLanguage': [HL['en'], HL['zh']]}]}
    return layout(lang, '', t(lang, 'meta_home_t'), t(lang, 'meta_home_d'), body, 'home', jsonld=ld)

def curator_page(c, lang):
    ps = live_picks(c)
    ents = ''
    for i, p in enumerate(ps):
        img = picture(p['photo'], (p.get('photo_alt') or {}).get(lang) or p['name'], '(max-width:760px) 100vw, 460px', eager=i == 0) if p.get('photo') else f'<div class="ph" aria-hidden="true">{e(p["name"])}</div>'
        quote = f'<blockquote>“{e(q(p["quote"]))}”</blockquote>' if p.get('quote') else f'<blockquote class="pending">{t(lang, "pending")}</blockquote>'
        tr = (p.get('try') or {}).get(lang)
        tr = f'<p class="note">{e(tr)}</p>' if tr else ''
        ents += (f'<li class="entry" id="{p["slug"]}" data-ga="cafe_card_click" data-ga-cafe-name="{e(p["id"])}" data-ga-recommender="{e(c["id"])}">'
                 f'<span class="no" aria-hidden="true">{i + 1:02d}</span>{img}<div><span class="mono">{e(area(p, lang) or t(lang, "area_tbc"))}</span>'
                 f'<h2>{e(p["name"])}</h2>{quote}{tr}{maps_links(c, p, lang)}</div></li>')
    mine = {d for p in ps for d in p.get('districts', [])}
    others = sorted([x for x in D['curators'] if x is not c], key=lambda x: (-len(mine & {d for p in live_picks(x) for d in p.get('districts', [])}), x['order']))[:5]
    chips = ''.join(f'<a class="chip" href="{url(lang, "curators/" + x["slug"] + "/")}" data-ga="curator_profile_click" data-ga-curator-name="{e(x["id"])}">{mg(x["name"])}<span><b>{e(x["name"])}</b> · {e(x["territory"][lang])}</span></a>' for x in others)
    n = c['name']
    body = f'''<div class="wrap">
<section class="phead"><div><p class="mono">{t(lang, 'curator_no')} {c['order']:02d} · Café Hoppers HK</p><h1>{e(n)}</h1><p class="ds">“{e(c['descriptor'][lang])}”</p></div>
<dl class="facts"><div><dt class="mono">{t(lang, 'territory')}</dt><dd style="margin:0"><b>{e(c['territory'][lang])}</b></dd></div>
<div><dt class="mono">{t(lang, 'on_map')}</dt><dd style="margin:0"><b>{len(ps)}</b></dd></div></dl></section>
<section class="sec" aria-labelledby="trail"><div class="sh"><h2 id="trail">{t(lang, 'trail', name=e(n))}</h2><span class="mono">{t(lang, 'newest', name=e(n))}</span></div><ol>{ents}</ol></section>
{join_block(lang, 'curator_page', h=t(lang, 'like_h', name=e(n)), p=t(lang, 'like_p', name=n), stamp=n[0] + '.')}
<section class="sec" aria-labelledby="more"><div class="sh"><h2 id="more">{t(lang, 'more_cur')}</h2><a class="link" href="{url(lang, 'curators/')}">{t(lang, 'all_cur', n=len(D['curators']))} →</a></div><div class="chips">{chips}</div></section>
</div>'''
    cafes = ', '.join(p['name'] for p in ps)
    ld = {'@context': 'https://schema.org', '@type': 'ProfilePage', 'inLanguage': HL[lang],
          'mainEntity': {'@type': 'Person', 'name': n, 'description': c['descriptor'][lang]},
          'hasPart': {'@type': 'ItemList', 'itemListElement': [
              {'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'CafeOrCoffeeShop', 'name': p['name'],
               **({'address': {'@type': 'PostalAddress', 'addressLocality': area(p, 'en'), 'addressCountry': 'HK'}} if area(p, 'en') else {})}}
              for i, p in enumerate(ps)]}}
    og = None
    first = next((p for p in ps if p.get('photo')), None)
    if first:
        stem = IMG_CACHE[first['photo']][0]; og = f"{SITE['url']}/assets/img/{stem}-{IMG_CACHE[first['photo']][1][-1]}.jpg"
    return layout(lang, f'curators/{c["slug"]}/', t(lang, 'meta_cur_t', name=n), t(lang, 'meta_cur_d', name=n, cafes=cafes), body, 'curator', current='curators', jsonld=ld, og_image=og)

def write(path, s):
    fp = os.path.join(OUT, path); os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w', encoding='utf-8', newline='\n').write(s)

def build():
    validate()
    global CSS, JS
    os.makedirs(OUT, exist_ok=True)
    for sub in ('css', 'js'):
        shutil.rmtree(os.path.join(OUT, 'assets', sub), ignore_errors=True)
    CSS, JS = asset('site.css'), asset('site.js')
    shutil.copy(os.path.join(SRC_IMG, 'assets/images/favicon.png'), os.path.join(OUT, 'assets', 'favicon.png'))
    shutil.copy(os.path.join(SRC_IMG, 'assets/images/og-share.jpg'), os.path.join(OUT, 'assets', 'og-share.jpg'))
    n = 0
    for lang in LANGS:
        write(url(lang).lstrip('/') + 'index.html', home(lang)); n += 1
        for c in D['curators']:
            write(url(lang, f'curators/{c["slug"]}/').lstrip('/') + 'index.html', curator_page(c, lang)); n += 1
    print(f'built {n} pages, {len(IMG_CACHE)} photos -> production/v3')

if __name__ == '__main__':
    build()
