#!/usr/bin/env python3
"""Write the divine name as ד' inside R2 section packs (packs/<book>/index.json + *.bin, read by the Worker with range requests).
Per book that contains the name: back up the old index to sections/_dont-use/packs/<book>/index.json, write NEW .bin files (same grouping, new offsets)
and then the new index.json LAST. The old .bin files are left in place (referenced only by the backed-up index); move them afterwards with --archive-old.
Usage: CLOUDFLARE_API_TOKEN=... python3 convert_packs.py [--write] [--only book,...] [--state packs_done.txt] [--archive-old]"""
import json, sys, os, re, time, copy, argparse, urllib.request, urllib.parse, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import conv
from convert_sections import call, walk, tok, API
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--write', action='store_true'); ap.add_argument('--only', default=''); ap.add_argument('--state', default='packs_done.txt'); ap.add_argument('--bucket', default='torah-world-data'); ap.add_argument('--archive-old', action='store_true'); ap.add_argument('--skip', default='', help='comma list of book ids to leave alone (e.g. books with stored page layouts)')
    a = ap.parse_args()
    acct = os.environ.get('CLOUDFLARE_ACCOUNT_ID') or json.loads(call('GET', API + '/accounts'))['result'][0]['id']
    base = f'{API}/accounts/{acct}/r2/buckets/{a.bucket}/objects'; u = lambda k: base + '/' + urllib.parse.quote(k, safe='/')
    books = []; cur = None
    while True:
        r = json.loads(call('GET', base + '?per_page=1000&prefix=packs/' + ('&cursor=' + cur if cur else ''))); books += [x['key'] for x in r['result'] if x['key'].endswith('/index.json')]
        cur = (r.get('result_info') or {}).get('cursor')
        if not cur or not r['result']: break
    books = sorted(k.split('/')[1] for k in books)
    if a.only: books = [b for b in books if b in a.only.split(',')]
    books = [b for b in books if b not in a.skip.split(',')]
    done = set(open(a.state).read().split()) if os.path.exists(a.state) else set(); log = open(a.state, 'a')
    stamp = time.strftime('dn%Y%m%d%H%M%S'); res = dict(changed=0, names=0, none=0, bad=[])
    for b in books:
        if b in done: continue
        raw_idx = call('GET', u(f'packs/{b}/index.json')); idx = json.loads(raw_idx)
        if a.archive_old:
            # move old (unreferenced) bins of an already converted book to _dont-use: copy, verify, delete
            if not idx['files'][0].startswith('dn'): continue
            old = json.loads(call('GET', u(f'sections/_dont-use/packs/{b}/index.json')))
            for f in old['files']:
                d = call('GET', u(f'packs/{b}/{f}'))
                if d is None: continue
                call('PUT', u(f'sections/_dont-use/packs/{b}/{f}'), d)
                if call('GET', u(f'sections/_dont-use/packs/{b}/{f}')) == d: call('DELETE', u(f'packs/{b}/{f}'))
            continue
        files = {}; new = {f: bytearray() for f in range(len(idx['files']))}; secs = {}; n = 0; ok = True
        order = sorted(idx['secs'].items(), key=lambda kv: (kv[1][0], kv[1][1]))
        for sec, (fi, off, ln) in order:
            if fi not in files: files[fi] = call('GET', u(f'packs/{b}/{idx["files"][fi]}'))
            blob = files[fi][off:off + ln]; d = json.loads(blob); c = [0]; o = copy.deepcopy(d)
            for f in ('text', 'commentary'):
                if f in d: d[f] = walk(d[f], c)
            if c[0]:
                if conv.NAME.search(json.dumps([d.get('text'), d.get('commentary')], ensure_ascii=False)) or len(tok(o)) != len(tok(d)) or any(x != y and not conv.NAME.search(x) for x, y in zip(tok(o), tok(d))): ok = False; break
                blob = json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode(); n += c[0]
            secs[sec] = [fi, len(new[fi]), len(blob)]; new[fi] += blob
        if not ok: res['bad'].append(b); continue
        if n == 0: res['none'] += 1; log.write(b + '\n'); log.flush(); continue
        if a.write:
            call('PUT', u(f'sections/_dont-use/packs/{b}/index.json'), raw_idx)
            if call('GET', u(f'sections/_dont-use/packs/{b}/index.json')) != raw_idx: res['bad'].append(b + ' backup'); continue
            nidx = dict(idx); nidx['files'] = [f'{stamp}-{i}.bin' for i in range(len(idx['files']))]; nidx['secs'] = secs
            for i, data in new.items():
                call('PUT', u(f'packs/{b}/{nidx["files"][i]}'), bytes(data))
                if len(call('GET', u(f'packs/{b}/{nidx["files"][i]}'))) != len(data): res['bad'].append(b + ' upload'); ok = False; break
            if not ok: continue
            call('PUT', u(f'packs/{b}/index.json'), json.dumps(nidx, ensure_ascii=False, separators=(',', ':')).encode())
        res['changed'] += 1; res['names'] += n; log.write(b + '\n'); log.flush(); print(b, n, flush=True)
    print(json.dumps(res, ensure_ascii=False))
if __name__ == '__main__': main()
