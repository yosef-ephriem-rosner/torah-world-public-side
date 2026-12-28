#!/usr/bin/env python3
"""python3 scripts/offline/stale.py <cache>   Which files of the cache were changed on the site after they were downloaded? Moves those out of the cache (to <cache>/_old), so that fetch.py gets them again."""
import calendar, json, os, sys, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r2 import R2, API
C = sys.argv[1]; r = R2(C, 3.5); old = n = 0
def names(prefix, delim=False):
    cur = ''
    while True:
        q = {'prefix': prefix, 'per_page': 1000, **({'cursor': cur} if cur else {}), **({'delimiter': '/'} if delim else {})}; d = json.loads(r._call(API + '?' + urllib.parse.urlencode(q)))
        if delim: yield from (d.get('result_info') or {}).get('delimited') or []
        else: yield from d['result']
        i = d.get('result_info') or {}; cur = i.get('cursor')
        if not cur or not i.get('is_truncated', True): return
P = ['catalog', 'packs/', 'enpacks/', 'linkpacks/', 'altbase/', 'tie/', 'placement/', 'manifest/'] + [f'sections/{d}/' for d in sorted(os.listdir(os.path.join(C, 'sections')))]
for p in P:
    k0 = old
    for o in names(p):
        f = os.path.join(C, o['key'])
        if not os.path.exists(f): continue
        n += 1; t = calendar.timegm(time.strptime(o['last_modified'][:19], '%Y-%m-%dT%H:%M:%S'))
        if t > os.path.getmtime(f) - 30 or int(o['size']) != os.path.getsize(f):
            g = os.path.join(C, '_old', o['key']); os.makedirs(os.path.dirname(g), exist_ok=True); os.replace(f, g); old += 1
    print(p, old - k0, 'changed', flush=True)
print(n, 'files looked at,', old, 'changed on the site since')
