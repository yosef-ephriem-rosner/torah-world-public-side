#!/usr/bin/env python3
"""Map every live section of an archive.org OCR book to its exact scan pages, line by line. Writes <work>/<book-id>.map.json.
Page n = n-th <OBJECT> of the item's djvu.xml = /page/n<n> on archive.org. Each line of the live section votes for the page (of the WHOLE book) that holds most of its words,
looked up in (a) the item's own per-page OCR and (b) where the page was re-read from its image, the page file data/ocr_work/<slug>/pages/n<n>.txt.
A page is confirmed for a section with >= 2 agreeing lines (>= half of the line's words found), or 1 line when the page is the expected one and next to a confirmed page (a boundary) or has <= 6 lines. The expected pages (spec.json, made earlier
from line positions) are only compared, never trusted alone: expected pages without votes are recorded as left out.
Usage: map_sections.py --book <id> --ia <archive id> --work <dir with <ia>.xml> --ocr data/ocr_work/<slug>"""
import argparse, collections, html, json, os, re, urllib.request
from concurrent.futures import ThreadPoolExecutor
ap = argparse.ArgumentParser(); [ap.add_argument('--' + k) for k in ('book', 'ia', 'work', 'ocr')]; a = ap.parse_args()
UA = {'user-agent': 'TorahWorldBot/1.0 (nonprofit)'}; SITE = 'https://torah-world.yosefrosner39.workers.dev'
get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
# holy-name spellings differ between the live text and the OCR; those words simply do not vote
toks = lambda s: [w for w in (x.strip('.,:;()[]"\'״׳') for x in re.sub(r'<[^>]*>', '', html.unescape(s)).split()) if len(w) > 2]
raw = open(os.path.join(a.work, a.ia + '.xml'), encoding='utf-8').read().split('<OBJECT')[1:]
src = []
for i, o in enumerate(raw):
    lines = [' '.join(html.unescape(w) for w in re.findall(r'<WORD[^>]*>([^<]*)</WORD>', l)) for l in o.split('<LINE')[1:]]; f = os.path.join(a.ocr, 'pages', f'n{i}.txt')
    re_read = [l for l in open(f, encoding='utf-8').read().split('\n') if l.strip() and '|SPLIT|' not in l] if os.path.exists(f) else []
    src.append((set(toks(' '.join(lines))), set(toks(' '.join(re_read))), max(len([l for l in lines if l.strip()]), len(re_read))))
secs = next(b for b in get(SITE + '/api/catalog')['books'] if b['id'] == a.book)['secs']
def load(s):
    p = os.path.join(a.work, 'sec', a.book, s + '.json')
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True); d = get(f'{SITE}/api/section?work={a.book}&sec={s}'); json.dump(d, open(p, 'w'), ensure_ascii=False)
    return json.load(open(p))
with ThreadPoolExecutor(4) as ex: data = dict(zip(secs, ex.map(load, secs)))
spec = json.load(open(os.path.join(a.ocr, 'spec.json'))); out, tot, voted = {}, 0, 0
for s in secs:
    v = collections.Counter(); n = 0
    for x in data[s]['segments']:
        w = toks(x['he'])
        if not w: continue
        n += 1; sc = [max(sum(y in p[0] for y in w), sum(y in p[1] for y in w)) for p in src]; b = max(sc)
        if b * 2 < len(w): continue
        best = [i for i, z in enumerate(sc) if z == b]
        if len(best) == 1: v[best[0]] += 1       # ambiguous lines do not vote
    exp = [p for p, _ in spec.get(s, [])]
    ok = sorted(p for p, c in v.items() if c >= 2 or (c == 1 and p in exp and (src[p][2] <= 6 or v[p - 1] >= 2 or v[p + 1] >= 2)))
    med = sorted(v.elements())[sum(v.values()) // 2] if v else None
    far = [p for p in ok if abs(p - med) > 8]; ok = [p for p in ok if p not in far]    # stray repeated headings
    tot += n; voted += sum(v[p] for p in ok)
    out[s] = {'pages': ok, 'votes': {p: v[p] for p in ok}, 'lines': n, 'expected': exp, 'left_out': [{'page': p, 'votes': v[p], 'ocr_lines': src[p][2]} for p in exp if p not in ok], 'extra': [p for p in ok if p not in exp], 'far': far}
json.dump(out, open(os.path.join(a.work, a.book + '.map.json'), 'w'), ensure_ascii=False, indent=0)
print(a.book, len(raw), 'pages;', len(secs), 'sections;', f'{voted}/{tot} lines confirm; pages used', len({p for o in out.values() for p in o['pages']}))
for s, o in out.items():
    if o['left_out'] or o['extra'] or not o['pages'] or o['far']: print(s, o['votes'], 'of', o['lines'], 'left', [(x['page'], x['votes'], x['ocr_lines']) for x in o['left_out']], 'extra', o['extra'], 'far', o['far'])
