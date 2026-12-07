#!/usr/bin/env python3
"""Step 1+2: list Hebrew public-domain book scans on archive.org that the site does not have yet -> docs/ia/book_candidates.json (for review).
PD signal: licenseurl publicdomain/CC0, or possible-copyright-status NOT_IN_COPYRIGHT, or publication date < 1900 (pre-1900 print is PD in Israel/US/EU). Edition rights are still checked by a human before import."""
import json, os, re, urllib.parse, urllib.request, time
UA = {'user-agent': 'TorahWorldBot/1.0 (nonprofit)'}
KW = ['שו"ת', 'שות', 'תשובות', 'פירוש', 'חידושי', 'ביאור', 'מדרש', 'ספר', 'responsa', 'commentary', 'chidushei', 'teshuvot', 'perush']
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90))
cat = json.load(urllib.request.urlopen(urllib.request.Request('https://torah-world.yosefrosner39.workers.dev/api/catalog', headers=UA), timeout=60)); cat = cat.get('books', cat)
have = {re.sub(r'[^א-ת]', '', (b.get('he') or '')) for b in cat}; have.discard('')
seen, out = set(), []
for k in KW:
    for pg in (1, 2, 3):
        q = f'mediatype:texts AND language:(Hebrew OR heb) AND title:({k}) AND (possible-copyright-status:NOT_IN_COPYRIGHT OR licenseurl:(*publicdomain* OR *zero*) OR date:[1000-01-01 TO 1899-12-31])'
        u = 'https://archive.org/advancedsearch.php?' + urllib.parse.urlencode({'q': q, 'fl[]': ['identifier', 'title', 'creator', 'date', 'downloads', 'licenseurl', 'possible-copyright-status'], 'rows': 200, 'page': pg, 'output': 'json'}, doseq=True)
        try: docs = get(u)['response']['docs']
        except Exception as e: print('err', k, e); break
        for d in docs:
            i = d['identifier']; t = str(d.get('title', ''))
            if i in seen: continue
            seen.add(i); h = re.sub(r'[^א-ת]', '', t)
            if h and any(h == x or (len(x) > 5 and x in h) for x in have): continue    # already on the site
            out.append({'id': i, 'title': t, 'creator': d.get('creator'), 'date': d.get('date'), 'downloads': d.get('downloads'), 'pd_signal': d.get('licenseurl') or d.get('possible-copyright-status') or 'date<1900', 'url': 'https://archive.org/details/' + i})
        time.sleep(1)
out.sort(key=lambda x: -int(x.get('downloads') or 0))
os.makedirs('docs/ia', exist_ok=True); json.dump(out, open('docs/ia/book_candidates.json', 'w'), ensure_ascii=False, indent=1); print(len(out), 'candidates')
