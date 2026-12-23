#!/usr/bin/env python3
"""Cross references + Onkelos word pairs exist only in the online database; read them from the public site (176 pages): offline/legacy.py R2DIR"""
import json, os, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
SRC = sys.argv[1]; BASE = 'https://torah-world.yosefrosner39.workers.dev/api/section'; f = os.path.join(SRC, 'offline/legacy.json')
if os.path.exists(f): sys.exit(print('have', f))
todo = [('tanakh-exodus', str(i)) for i in range(1, 41)] + [('mishnah-berakhot', str(i)) for i in range(1, 10)] + [('bavli-berakhot', f'{n}{x}') for n in range(2, 65) for x in 'ab' if (n, x) != (64, 'b')]
def one(x):
    for t in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(f'{BASE}?work={x[0]}&sec={x[1]}', headers={'User-Agent': 'offline-build'}), timeout=60) as r: j = json.load(r); return '|'.join(x), {'xrefs': j['xrefs'], 'align': j['align']}
        except Exception as e:
            if t == 4: raise
            time.sleep(2 ** t)
with ThreadPoolExecutor(4) as ex: out = {k: v for k, v in ex.map(one, todo) if v['xrefs'] or v['align']}
os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(out, open(f, 'w'), ensure_ascii=False); print('legacy pages', len(todo), 'with data', len(out))
