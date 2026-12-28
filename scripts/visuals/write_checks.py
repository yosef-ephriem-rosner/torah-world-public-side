"""Writes the table of docs/visuals/CHECKS_REALIA.md from the data. The head of the page is kept."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = ROOT + '/docs/visuals/CHECKS_REALIA.md'
d = json.load(open(ROOT + '/public/visuals/mishnah-shabbat.json', encoding='utf8'))['2']
NOTE = json.load(open(ROOT + '/scripts/visuals/check_notes_shabbat2.json', encoding='utf8'))
def host(u): return 'iNaturalist' if 'inaturalist' in u else 'Commons' if 'commons' in u else 'Wellcome' if 'wellcome' in u else 'The Met' if 'metmuseum' in u else u
rows = []
for i in d:
    src, lic = [], []
    for v in i['views']:
        for s in [v['source']] + [a['source'] for a in v.get('also', [])]:
            for p in s.split('; '):
                if p not in src: src.append(p)
        for p in [v] + v.get('more', []):
            c = p.get('credit')
            if c: lic.append(f"[{host(c['url'])}]({c['url'].replace('(', '%28').replace(')', '%29')}) {c['license']}")
            elif p.get('file'): lic.append('own drawing')
    lic = list(dict.fromkeys(lic))
    res = 'right' if i['checked'] else 'HELD: ' + i.get('held', '')
    if i['id'] in NOTE: res += '; ' + NOTE[i['id']]
    rows.append(f"| {i['id']}, {i['title']['he']} | {'; '.join(src)} | {'; '.join(lic)} | {res} |")
s = open(F, encoding='utf8').read(); s = s[:s.index('| Item |')]
open(F, 'w', encoding='utf8').write(s + '| Item | Sources opened again | License page | Result |\n|---|---|---|---|\n' + '\n'.join(rows) + '\n')
print(len(rows), 'rows')
