#!/usr/bin/env python3
"""Discover openly licensed (CC-BY-SA / public domain) Hebrew texts on Hebrew Wikisource: mefarshim, rishonim, responsa, halakhah.
Walks category trees via the MediaWiki API (polite: UA with contact, 1 req/0.3s), writes docs/wikisource/discovered.json
{category: {pages:[titles], subcats:[...]}} plus a flat list with page counts, to review BEFORE importing.
Usage: discover.py [--depth 4]   Wikisource text is CC-BY-SA 4.0 (attribution + same license for adapted copies); each page's history gives contributors.
"""
import json, sys, time, urllib.parse, urllib.request, os
API = 'https://he.wikisource.org/w/api.php'
UA = 'TorahWorldBot/1.0 (free non-commercial Torah site; https://github.com/yosef-ephriem-rosner/torah-world-public-side)'
ROOTS = ['שו"ת', 'ראשונים', 'פרשנות המקרא', 'פרשנות התלמוד', 'פרשני המשנה', 'הלכה', 'ספרות ההלכה', 'ספרי מוסר', 'מדרש', 'אחרונים', 'גאונים']
depth = int(sys.argv[sys.argv.index('--depth') + 1]) if '--depth' in sys.argv else 3
def get(**p):
    p.update(format='json'); u = API + '?' + urllib.parse.urlencode(p)
    for i in range(4):
        try:
            time.sleep(0.3); return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'user-agent': UA}), timeout=60))
        except Exception as e: time.sleep(2 * (i + 1)); err = e
    print('fail', p, err, file=sys.stderr); return {}
def members(cat):
    pages, subs, cont = [], [], {}
    while True:
        r = get(action='query', list='categorymembers', cmtitle='קטגוריה:' + cat, cmlimit=500, cmtype='page|subcat', **cont)
        for m in r.get('query', {}).get('categorymembers', []):
            (subs if m['ns'] == 14 else pages).append(m['title'].replace('קטגוריה:', ''))
        if 'continue' not in r: return pages, subs
        cont = r['continue']
out, seen = {}, set()
def walk(cat, d):
    if cat in seen or d > depth: return
    seen.add(cat); pages, subs = members(cat); out[cat] = {'pages': len(pages), 'sample': pages[:15], 'subcats': subs}
    print(d, cat, len(pages), len(subs), flush=True)
    for s in subs: walk(s, d + 1)
for r in ROOTS: walk(r, 0)
os.makedirs('docs/wikisource', exist_ok=True)
json.dump(out, open('docs/wikisource/discovered.json', 'w'), ensure_ascii=False, indent=1)
tot = sum(v['pages'] for v in out.values()); print('categories', len(out), 'pages', tot)
