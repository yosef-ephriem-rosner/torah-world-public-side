#!/usr/bin/env python3
"""Turns the result of align.py into what the site reads: tie/<base sefer>.json = for every daf / siman / perek, which seforim explain it and where.

  python3 scripts/tie/build_tie.py --in <align out> --catalog <catalog.json> --out <dir>      then upload <dir> with scripts/upload_pack.py
{"v":1,"books":[ids],"secs":{"24a":[[book, page, first line, last line, line of the base text or 0], ...]}}
Two tiers. Whole sefer: its places can be trusted (85% of its printed marks agree, 10 marks or more; or, with fewer marks, at least half of its comments
were matched by their own words). Otherwise only the comments that clearly quote a line of the base text (strength 6 = two shared runs of three words).
Measured with the marks hidden (align.py --blind): such comments are on the exact daf in about 90% and within one daf in 93-94%, in both groups."""
import argparse, collections, json, os
ap = argparse.ArgumentParser(); ap.add_argument('--in', dest='src', required=True); ap.add_argument('--catalog', required=True); ap.add_argument('--out', required=True); a = ap.parse_args()
R = {r['id']: r for r in json.load(open(os.path.join(a.src, '_report.json')))}; T = collections.defaultdict(lambda: {'v': 1, 'books': [], 'secs': {}}); used, part, left = [], [], []
def good(r):
    if not r['segs']: return False
    own = r['own'] / r['segs']
    if r['marks'] >= 10: return r['ok'] / r['marks'] >= .85 and own >= .25
    return own >= .5 and (r['marks'] < 3 or r['near'] / r['marks'] >= .6)
for b in sorted(R):
    r = R[b]
    P = json.load(open(os.path.join(a.src, b + '.json'))); g = good(r)
    if not g:
        k = sum(x[5] == 2 and x[6] >= 6 for x in P)
        if r['own'] / max(1, r['segs']) < .2 or (r['marks'] >= 20 and r['ok'] / r['marks'] < .4): k = 0   # hardly quotes the base text, or its marks say the places are wrong
        (part if k >= 5 else left).append([b, r['segs'], k, round(r['own'] / max(1, r['segs']), 2), r['marks'], r['ok']])
        if k < 5: continue
    else: used.append(b)
    n = len(P); runs = []; last_own = -99
    # a comment without a match of its own counts only close to one that has it, and between two that agree
    nxt = [None] * n; j = None
    for i in range(n - 1, -1, -1):
        if P[i][5] == 2: j = i
        nxt[i] = j
    for i, (pg, ix, w, sec, line, k, power) in enumerate(P):
        if k == 2: last_own = i
        if w is None: continue
        ok = (k == 2 and power >= 6) if not g else k == 2 or (last_own >= 0 and i - last_own <= 6 and P[last_own][2:4] == [w, sec]) or (nxt[i] is not None and nxt[i] - i <= 3 and P[nxt[i]][2:4] == [w, sec])
        if not ok: continue
        if runs and runs[-1][0] == (w, sec) and runs[-1][1] == pg and runs[-1][3] == ix - 1 and (not line or line == runs[-1][4]): runs[-1][3] = ix
        else: runs.append([(w, sec), pg, ix, ix, line])
    for (w, sec), pg, x, y, line in runs:
        t = T[w]
        if b not in t['books']: t['books'].append(b)
        t['secs'].setdefault(sec, []).append([t['books'].index(b), pg, x, y, line])
os.makedirs(os.path.join(a.out, 'tie'), exist_ok=True); size = 0
for w, t in T.items():
    s = json.dumps(t, ensure_ascii=False, separators=(',', ':')); size = max(size, len(s)); open(os.path.join(a.out, 'tie', w + '.json'), 'w').write(s)
m = sum(R[b]['marks'] for b in used); rep = {'used': len(used), 'part': part, 'left': left, 'base': len(T), 'places': sum(len(v) for t in T.values() for v in t['secs'].values()), 'marks': m, 'marks_ok': sum(R[b]['ok'] for b in used), 'within_one': sum(R[b]['near'] for b in used), 'largest_file': size}
json.dump({**rep, 'books': used}, open(os.path.join(a.out, 'report.json'), 'w'), ensure_ascii=False, indent=1); print({k: v for k, v in rep.items() if k not in ('left', 'part')}); print('only clear quotes from', len(part), '; left out', len(left)); [print(' ', *x) for x in left]
