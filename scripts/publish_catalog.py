#!/usr/bin/env python3
"""Put the catalog parts kept in the repository (data/catalog/*.json) into R2 as catalog/<name>, so that books appear on the site with the merge to main.
Run it by hand after the merge. A part that is already there unchanged is left alone; after a change the merged catalog is made again."""
import glob, json, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import upload_r2 as u, merge_catalog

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
