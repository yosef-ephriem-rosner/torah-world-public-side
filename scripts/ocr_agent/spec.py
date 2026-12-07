# spec.py <bookdir> : make spec.json {sec:[[page,part],...]} from map.json; part all|pre|post
import json, sys
d = sys.argv[1]; m = json.load(open(f'{d}/map.json')); lp = m['lines_per_page']; out = {}
for s in m['secs']:
    (p0, a), (p1, b) = s['from'], s['to']; parts = []
    for p in range(p0, p1 + 1):
        first, last = p == p0, p == p1
        if first and a > 0 and a >= lp[p] - 1 and p1 > p0 and a >= lp[p]-2: continue   # only a trailing junk line
        if first and last: part = 'all' if a == 0 and b >= lp[p]-1 else ('post' if a > 0 else 'pre')
        elif first: part = 'post' if a > 0 else 'all'
        elif last: part = 'pre' if b < lp[p] - 1 else 'all'
        else: part = 'all'
        parts.append([p, part])
    out[s['sec']] = parts
json.dump(out, open(f'{d}/spec.json', 'w'), indent=0)
for k, v in out.items(): print(k, v)
