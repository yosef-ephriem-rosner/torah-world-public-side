#!/usr/bin/env python3
"""upload_img.py OUT : puts OUT/img/** into R2; can be run again (a list of what is there is read first)."""
import os, sys, threading, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); os.environ.setdefault('CLOUDFLARE_API_TOKEN', 'dummy')
import upload_r2 as u, merge_catalog as mc
out = sys.argv[1]; base = f'{u.API}/accounts/{u.account()}/r2/buckets/torah-world-data/objects'; F = [os.path.relpath(os.path.join(r, f), out) for r, _, n in os.walk(out + '/img') for f in n if f.endswith('.webp')]
have = {o['key'] for d in {os.path.dirname(f) for f in F} for o in mc.objects(base, urllib.parse.quote(d + '/'))}; todo = [f for f in F if f not in have]; bad = []
gate, last = threading.Lock(), [0.0]
def put(f):
    with gate: time.sleep(max(0, last[0] + .34 - time.monotonic())); last[0] = time.monotonic()      # at most 3 requests a second: the account is shared
    try: u.call('PUT', base + '/' + urllib.parse.quote(f, safe='/'), open(os.path.join(out, f), 'rb').read(), 'image/webp')
    except Exception as e: bad.append((f, str(e)[:80]))
with ThreadPoolExecutor(8) as ex: list(ex.map(put, todo))
print(len(F), 'pictures,', len(todo), 'sent,', len(bad), 'failed', bad[:3]); sys.exit(1 if bad else 0)
