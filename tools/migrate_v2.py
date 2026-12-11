"""One-off: migrate content/curators.json to schema v2 (11 Dec 2026, redesign v3).
Applies the fixes listed in Content Register v1. Safe to re-run (idempotent)."""
import json, os, re, unicodedata
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=os.path.join(ROOT,'content','curators.json')
d=json.load(open(P,encoding='utf-8'))
def slug(s):
    s=unicodedata.normalize('NFKD',s.replace('½','half').replace('&','and')).encode('ascii','ignore').decode()
    return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
DUP={'Halfway Coffee'}  # same café, two branches picked separately
ADDED={'Nook Coffee':'2026-06-26','Dozy':'2026-06-26','Kactus Koffee':'2026-06-26','Moonary Coffee':'2026-07-08',
       'Free D Coffee':'2026-07-18','Winston Coffee':'2026-07-18','AMO AGO':'2026-10-03'}
FIX={  # name -> (location en, zh, reason)
 'Casa Iberica':('Sheung Wan','上環','map link resolves to 18B Tai Ping Shan St, Sheung Wan'),
 'Kactus Koffee':('Sheung Wan','上環','map link place name is "Kactus Koffee (Sheung Wan)"'),
 'Joymore':('King Kwong St, Happy Valley','跑馬地景光街','zh was 英皇道 (King\'s Road) - wrong street'),
}
DIST={'King Kwong St, Happy Valley':['Happy Valley'],'Hong Kong':[]}
PHOTO={'Africa Coffee & Tea':'assets/images/ACT-pourover.jpg'}  # ACT-front shows painted portraits
seen={}
for i,c in enumerate(d['curators']):
    s=slug(c['name'])
    if c['name']=='Adrian': s='adrian-station' if 'Station' in c['descriptor']['en'] else 'adrian-kowloon'
    c.setdefault('slug',s); c.setdefault('order',i+1); c.setdefault('consent_named',True)
    for p in c['picks']:
        if p['name'] in FIX:
            en,zh,_=FIX[p['name']]; p['location']={'en':en,'zh':zh}
        if p['name'] in PHOTO: p['photo']=PHOTO[p['name']]
        base=slug(p['name']); loc=(p['location'] or {}).get('en')
        ps=base+'-'+slug(loc) if p['name'] in DUP else base
        seen[ps]=1; p.setdefault('slug',ps)
        if p.get('branches'): p['districts']=[b['label']['en'] for b in p['branches']]
        elif loc: p['districts']=DIST.get(loc,[loc])
        else: p['districts']=[]
        p.setdefault('added',ADDED.get(p['name']))
        if p.get('photo') and not isinstance(p.get('photo_alt'),dict):
            p['photo_alt']={'en':p.get('photo_alt') or f"{p['name']}", 'zh':f"{p['name']}，{(p['location'] or {}).get('zh') or '香港'}"}
d['_schema_version']=2
d['_about']=('Single source of truth for curators and their café picks (schema v2). Edit here, then run '
             'python3 tools/build_site.py. Quotes are verbatim and stay in English on both languages. '
             'consent_named=true for curators published before v2 (status quo); record new ones in the Consent Register.')
json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=2); open(P,'a').write('\n')
print('migrated', sum(len(c['picks']) for c in d['curators']),'picks')
