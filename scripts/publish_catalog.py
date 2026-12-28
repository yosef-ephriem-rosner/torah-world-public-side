#!/usr/bin/env python3
"""Put the catalog parts kept in the repository (data/catalog/*.json) into R2 as catalog/<name>, so that books appear on the site.
Run by hand after the pictures and text are in R2; at most 3 requests a second (the account is shared). A part that is already there unchanged is left alone; after a change the merged catalog is made again."""
import glob, json, os, sys, threading, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import upload_r2 as u, merge_catalog
os.environ.setdefault('CLOUDFLARE_API_TOKEN', 'dummy'); u.TOKEN = u.TOKEN or 'dummy'
_call, _gate, _last = u.call, threading.Lock(), [0.0]
def _slow(*a, **k):
    with _gate: time.sleep(max(0, _last[0] + .34 - time.monotonic())); _last[0] = time.monotonic()
    return _call(*a, **k)
u.call = _slow

def main(bucket='torah-world-data'):
    base = f'{u.API}/accounts/{u.account()}/r2/buckets/{bucket}/objects'
    have = {o['key'] for o in merge_catalog.objects(base, 'catalog/')}; changed = 0
    for p in sorted(glob.glob('data/catalog/*.json')):
        key = 'catalog/' + os.path.basename(p); url = f'{base}/{urllib.parse.quote(key, safe="/")}'; data = u.body(p)
        if key in have and json.loads(u.call('GET', url)[1]) == json.loads(data): continue
        u.call('PUT', url, data, 'application/json; charset=utf-8'); changed += 1; print('published', key)
    if changed: merge_catalog.main(bucket)
    else: print('catalog parts unchanged')

if __name__ == '__main__': main()
