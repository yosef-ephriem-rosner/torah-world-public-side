#!/usr/bin/env python3
"""data/gilyonos/hilchata-simanim.json -> public/siman-leaflets.json {part: {siman: [leaflet, ...]}, titles: {leaflet: title}}.
A place counts only if the leaflet itself names the part of Shulchan Aruch and the siman exists; nothing is guessed. Shown by public/siman-leaflets.js."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); J = lambda p: json.load(open(os.path.join(ROOT, p), encoding='utf-8'))
PARTS = [('orach-chayim', 697, r'או"?ח|אורח חיים'), ('yoreh-de-ah', 403, r'יו"?ד|יורה דעה'), ('even-haezer', 178, r'אבה"?ע|אה"?ע|אבן העזר'), ('choshen-mishpat', 427, r'חו"?מ|חושן משפט')]
NUM = dict(zip('אבגדהוזחטיכלמנסעפצקרשת', [*range(1, 10), *range(10, 100, 10), 100, 200, 300, 400])); FIN = str.maketrans('ךםןףץ', 'כמנפצ')
def heb(s):
    """siman in letters -> number; 0 if the letters do not stand as in a number"""
    v = [NUM.get(c, 0) for c in s.translate(FIN)]
    if not v or 0 in v or v != sorted(v, reverse=True) and s not in ('רעה', 'שדמ', 'ער'): return 0
    return sum(v)
def place(k):
    k = re.sub("''|״|”|“", '"', k).replace('׳', "'").strip()
    for part, last, rx in PARTS:
        m = re.fullmatch(rf'(?:{rx})\s+(?:סי\'?\s*|סימן\s+)?([א-ת"\']+)', k)
        if m: n = heb(re.sub('["\']', '', m[1])); return (part, n) if 0 < n <= last else (part, 0)
    return None, 0
def main():
    src = J('data/gilyonos/hilchata-simanim.json')['places']; title = {str(e['n']): e['title'] for e in J('data/gilyonos/hilchata.json')['leaflets']}
    out = {p: {} for p, *_ in PARTS}; unnamed = []; bad = []
    for k, v in src.items():
        p, n = place(k)
        if not p: unnamed.append(k)
        elif not n: bad.append(k)
        else: d = out[p].setdefault(str(n), {}); [d.__setitem__(l, d.get(l, 0) + c) for l, c in v.items()]
    res = {p: {n: sorted(map(int, d), key=lambda l: (-d[str(l)], l)) for n, d in sorted(x.items(), key=lambda i: int(i[0]))} for p, x in out.items()}
    res['titles'] = {str(l): title[str(l)] for l in sorted({l for p in out for L in res[p].values() for l in L})}
    json.dump(res, open(os.path.join(ROOT, 'public/siman-leaflets.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print({p: len(res[p]) for p in out}, 'links', sum(len(L) for p in out for L in res[p].values()), 'leaflets', len(res['titles'])); print('part not named, left out:', len(unnamed), unnamed[:8]); print('part named, siman not readable, left out:', bad)
if __name__ == '__main__': main()
