"""Add Rabbi Reuven Chaim Klein's shiurim on Pirkei DeRabbi Eliezer to public/series-index.json and public/series/. Links only, files unchanged.
License on the item page (26.12.2026): CC BY-NC-ND 4.0, https://archive.org/details/pirkei-drabbi-eliezer . Usage: python3 build_klein.py [metadata.json]"""
import json, re, sys, urllib.request
ITEM, W = 'pirkei-drabbi-eliezer', 'midrash-pirkei-derabbi-eliezer'
d = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else urllib.request.urlopen('https://archive.org/metadata/' + ITEM, timeout=60))
assert d['metadata']['licenseurl'] == 'https://creativecommons.org/licenses/by-nc-nd/4.0/', 'license changed'
rows = []
for f in d['files']:
    if f['format'] != 'VBR MP3': continue
    n = f['name']; m = re.search(r'chapter[ -](\d+)(?:-(\d+))?([a-z]?)', n, re.I)
    a, b, part = (int(m[1]), int(m[2] or 0), m[3]) if m else (0, 0, '')
    title = f"Pirkei DeRabbi Eliezer, {('chapters %d-%d' % (a, b)) if b else ('chapter %d%s' % (a, part)) if a else 'introduction'}"
    rows.append(((a, part, b), [title, n, [a, b] if b else a, round(int(f['size']) / 1024)]))
rows = [r for _, r in sorted(rows)]
got = {k for r in rows for k in (range(r[2][0], r[2][1] + 1) if isinstance(r[2], list) else [r[2]])} - {0}
print(len(rows), 'recordings; perakim with a shiur:', len(got), 'missing:', sorted(set(range(1, 55)) - got))
json.dump({'base': f'https://archive.org/download/{ITEM}/', 'all': rows}, open(f'public/series/{W}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
idx = json.load(open('public/series-index.json'))
idx[W] = ['פרקי דרבי אליעזר', len(rows), '1', 'klein']
json.dump(idx, open('public/series-index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
