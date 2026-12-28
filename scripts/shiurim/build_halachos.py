"""Rabbi Yitzhak Grossman, "Halachos of the Daf" (English), Greater Washington Community Kollel. Builds public/halachos-daf.json:
links only, files unchanged, each with its own license. Not the same person or license as Rav Dovid Grossman (build_daf_shiurim.py).
The list of items is docs/shiurim/halachos_of_the_daf.json. Usage: python3 scripts/shiurim/build_halachos.py [dir with <item>.json metadata]"""
import json, re, sys, urllib.parse, urllib.request
M = dict(Brachos='berakhot', Shabbos='shabbat', Eruvin='eruvin', Pesachim='pesachim', Shekalim='shekalim', Yoma='yoma', Sukkah='sukkah')
LIC = {'https://creativecommons.org/licenses/by-nc-nd/4.0/': 'BY-NC-ND', 'https://creativecommons.org/licenses/by-nd/4.0/': 'BY-ND'}
out, seen, n = {}, set(), 0
for x in json.load(open('docs/shiurim/halachos_of_the_daf.json')):
    i = x['id']
    if len(sys.argv) > 1: d = json.load(open(f'{sys.argv[1]}/{i}.json')); title, lic, creator = d['title'], d['lic'], d['creator']
    else:
        d = json.load(urllib.request.urlopen('https://archive.org/metadata/' + i, timeout=60)); m = d['metadata']; title, lic, creator = m['title'], m['licenseurl'], m['creator']
    assert lic in LIC and creator == 'Rabbi Yitzhak Grossman', i
    f, = [f for f in d['files'] if f['format'] == 'VBR MP3']
    same = (f['size'], f.get('length'))
    if same in seen: print('same file uploaded twice, left out:', i); continue
    seen.add(same); n += 1
    text = title if 'Brachos 63-64' in title else f['name'][:-4]      # that file name is cut off; other titles may lack dashes
    parts = re.findall(r'(%s) (\d+) ?- ?(\d+)' % '|'.join(M), text)
    assert parts, (i, text)
    url = f"https://archive.org/download/{i}/" + urllib.parse.quote(f['name'])
    name = ', '.join(f'{t} {a}-{b}' for t, a, b in parts)
    for t, a, b in parts:
        out.setdefault('bavli-' + M[t], []).append([name, url, int(a), int(b), round(int(f['size']) / 1024), LIC[lic]])
for v in out.values(): v.sort(key=lambda r: (r[2], r[3], r[0]))
json.dump(out, open('public/halachos-daf.json', 'w'), separators=(',', ':'))
print(n, 'recordings;', {k: (len(v), v[0][2], max(r[3] for r in v)) for k, v in out.items()})
