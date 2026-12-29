#!/usr/bin/env python3
"""The catalog of the strict address: takes the live catalog of the main site, leaves out what scripts/strict/rules.mjs names, writes strict/catalog.json and strict/books.json to R2.
Run after new seforim were checked for this address. Without --write it only counts."""
import json, os, subprocess, sys, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H)); import upload_r2 as u
def main():
    d = json.loads(urllib.request.urlopen(urllib.request.Request('https://torah-world.yosefrosner39.workers.dev/api/catalog', headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read())
    js = "import {ruleOut} from '" + H + "/rules.mjs';let s='';for await(const c of process.stdin)s+=c;console.log(JSON.stringify(JSON.parse(s).filter(b=>!ruleOut(b)).map(b=>b.id)))"
    ids = json.loads(subprocess.run(['node', '--input-type=module', '-e', js], input=json.dumps(d['books']), capture_output=True, text=True, check=True).stdout); keep = set(ids)
    print(len(d['books']), 'seforim on the main site,', len(ids), 'on the strict address,', len(d['books']) - len(ids), 'left out')
    assert 2000 < len(ids) < len(d['books']) - 80, 'the number looks wrong, nothing written'
    if '--write' not in sys.argv: return
    base = f'{u.API}/accounts/{u.account()}/r2/buckets/torah-world-data/objects'; ct = 'application/json; charset=utf-8'
    u.call('PUT', base + '/strict/books.json', json.dumps(ids).encode(), ct)
    u.call('PUT', base + '/strict/catalog.json', json.dumps({'schema': 1, 'books': [b for b in d['books'] if b['id'] in keep]}, ensure_ascii=False, separators=(',', ':')).encode(), ct); print('written')
if __name__ == '__main__': main()
