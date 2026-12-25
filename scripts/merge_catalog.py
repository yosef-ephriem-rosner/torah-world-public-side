#!/usr/bin/env python3
"""Make the ready-made catalog that /api/catalog streams: cache/catalog-<signature>.json in R2. Run after every upload that changes catalog.json or catalog/*
(upload_pack.py does it by itself). Without it the Worker merges about 100 files itself and can go over its CPU limit (error 503)."""
import hashlib, json, os, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import upload_r2 as u

def objects(base, prefix):
    out, cur = [], None
    while True:
        j = json.loads(u.call('GET', f'{base}?prefix={prefix}&per_page=1000' + (f'&cursor={urllib.parse.quote(cur)}' if cur else ''))[1])
        out += j['result']; i = j.get('result_info') or {}
        if not i.get('is_truncated'): return out
        cur = i['cursor']

def main(bucket='torah-world-data'):
    base = f'{u.API}/accounts/{u.account()}/r2/buckets/{bucket}/objects'
    parts = [o for o in objects(base, 'catalog') if o['key'] == 'catalog.json' or o['key'].startswith('catalog/')]
    sig = hashlib.sha256('\n'.join(sorted(o['key'] + ':' + o['etag'] for o in parts)).encode()).hexdigest(); key = f'cache/catalog-{sig}.json'
    old = [o['key'] for o in objects(base, 'cache/catalog-')]
    if key in old: print('catalog already merged:', key); return
    keys = ['catalog.json'] + sorted((o['key'] for o in parts if o['key'] != 'catalog.json'), key=lambda k: (k.replace('-', ''), k))
    with ThreadPoolExecutor(4) as ex: docs = list(ex.map(lambda k: json.loads(u.call('GET', base + '/' + urllib.parse.quote(k, safe='/'))[1]).get('books') or [], keys))
    books, dup = {}, []
    for d in docs:
        for b in d:
            if b['id'] in books: dup.append(b['id'])
            books[b['id']] = b
    u.call('PUT', f'{base}/{key}', json.dumps({'schema': 1, 'books': list(books.values())}, ensure_ascii=False, separators=(',', ':')).encode(), 'application/json; charset=utf-8')
    print(f'merged {len(parts)} parts, {len(books)} books, {len(dup)} ids in more than one part {dup[:5]}: {key}')
    for k in old: u.call('DELETE', f'{base}/{k}')   # older merged copies only (made by this script or by the Worker)

if __name__ == '__main__': main()
