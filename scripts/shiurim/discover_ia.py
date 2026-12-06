#!/usr/bin/env python3
"""Find candidate openly licensed (CC / public domain) Torah audio on archive.org. Output docs/shiurim/ia_candidates.json for HUMAN review - nothing is added to the site automatically.
Keeps only items whose licenseurl is CC-BY, CC-BY-SA, CC0 or PD (NC allowed, ND excluded) and whose title/subject/creator matches Jewish-learning keywords."""
import json, re, urllib.parse, urllib.request, time
KW = ['shiur', 'daf yomi', 'gemara', 'talmud', 'mishna', 'parsha', 'parasha', 'halacha', 'halakha', 'torah', 'tanach', 'chumash', 'rashi', 'rambam', 'yeshiva', 'מסכת', 'שיעור', 'פרשת', 'גמרא', 'הלכה', 'דף יומי']
OKLIC = re.compile(r'creativecommons\.org/(licenses/(by|by-sa|by-nc|by-nc-sa)|publicdomain|licenses/publicdomain|publicdomain/zero)', re.I)
def q(query, rows=200, page=1):
    u = 'https://archive.org/advancedsearch.php?' + urllib.parse.urlencode({'q': query, 'fl[]': ['identifier', 'title', 'creator', 'licenseurl', 'subject', 'language', 'downloads', 'item_size'], 'rows': rows, 'page': page, 'output': 'json'}, doseq=True)
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'user-agent': 'TorahWorldBot/1.0 (nonprofit)'}), timeout=90))['response']['docs']
seen, out = set(), []
for k in KW:
    for pg in (1, 2):
        try: docs = q(f'mediatype:audio AND licenseurl:(*creativecommons*) AND (title:("{k}") OR subject:("{k}"))', 200, pg)
        except Exception as e: print('err', k, e); break
        for d in docs:
            i = d['identifier']
            if i in seen or not OKLIC.search(d.get('licenseurl', '')) or 'nd' in d.get('licenseurl', '').split('/licenses/')[-1].split('/')[0].split('-'): continue
            seen.add(i); out.append({'id': i, 'title': d.get('title'), 'creator': d.get('creator'), 'license': d.get('licenseurl'), 'lang': d.get('language'), 'url': 'https://archive.org/details/' + i})
        time.sleep(1)
out.sort(key=lambda x: str(x['creator']))
import os; os.makedirs('docs/shiurim', exist_ok=True)
json.dump(out, open('docs/shiurim/ia_candidates.json', 'w'), ensure_ascii=False, indent=1); print(len(out), 'candidates')
