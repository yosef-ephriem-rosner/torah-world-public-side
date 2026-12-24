#!/usr/bin/env python3
"""After looking at a tractate's contact sheets: record its guesses as seen. accept.py <tractate> [sec=leaf | sec=null ...]
Without sec= arguments every guess of the tractate is accepted; with them, those override. Then run map.py again for the volume."""
import json, os, sys
from common import *
t = sys.argv[1]; p = os.path.join(DATA, 'eye.json'); e = json.load(open(p)) if os.path.exists(p) else {}
P = json.load(open(os.path.join(DATA, t + '.json')))['pages']; d = e.setdefault(t, {})
d.update({s: v['guess'] for s, v in P.items() if 'guess' in v})
for a in sys.argv[2:]:
    s, l = a.split('='); x, _, y = s.partition('-'); k = list(P)            # sec=leaf, sec=null or sec-sec=null
    for q in k[k.index(x):k.index(y or x) + 1]: d[q] = json.loads(l)
json.dump(e, open(p, 'w'), indent=0); print(t, len(d), 'by eye')
