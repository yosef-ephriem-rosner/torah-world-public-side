#!/usr/bin/env python3
"""Second pass (all holy-name rules in names.py). MOVE-then-CREATE, never edit in place:
  sections: current live file -> copy to sections/_dont-use-stage1/<rest> (checksum verified) -> delete live key -> write fixed file at the live key.
            A crash between delete and write is repaired from the moved copy on the next run.
  packs:    current index + current .bin files -> copied to sections/_dont-use-stage1/packs/<book>/ ; new .bin (dm<stamp>-N.bin) + new index.json written last.
  packs --archive-old: afterwards, old unreferenced .bin files are moved (copy, verify, delete): names starting 'dn' -> _dont-use-stage1/packs/<book>/, others -> _dont-use/packs/<book>/.
Usage: CLOUDFLARE_API_TOKEN=... python3 convert_move.py sections|packs|archive [--state f] [--skip books] [--threads 2] [--only a,b]
Resumable. Prints counts only (never text)."""
import json, sys, os, re, time, hashlib, argparse, urllib.request, urllib.parse, urllib.error
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import names as N
API = 'https://api.cloudflare.com/client/v4'; TOKEN = os.environ.get('CLOUDFLARE_API_TOKEN', '')
def call(method, url, data=None, tries=30):
    for i in range(tries):
        h = {'Authorization': 'Bearer ' + TOKEN} if TOKEN else {}
        if data is not None: h['Content-Type'] = 'application/json; charset=utf-8'
        wait = min(60, 2 ** (i + 1))
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method, headers=h), timeout=180) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if e.code not in (429, 500, 502, 503, 504): raise
            wait = max(wait, int(e.headers.get('Retry-After') or 0))
        except Exception: pass
        time.sleep(wait)
    raise RuntimeError('gave up: ' + url.split('/objects/')[-1])
md5 = lambda b: hashlib.md5(b).hexdigest()
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('mode', choices=['sections', 'packs', 'archive']); ap.add_argument('--state', default='s2_done.txt'); ap.add_argument('--skip', default=''); ap.add_argument('--only', default=''); ap.add_argument('--threads', type=int, default=2); ap.add_argument('--stage', required=True, help='name of the folder for the originals of THIS run, never used before, e.g. stage2-20261225: an older folder must not be overwritten'); ap.add_argument('--bucket', default='torah-world-data'); ap.add_argument('--include-bavli', action='store_true')
    a = ap.parse_args()
    acct = os.environ.get('CLOUDFLARE_ACCOUNT_ID') or json.loads(call('GET', API + '/accounts'))['result'][0]['id']
    base = f'{API}/accounts/{acct}/r2/buckets/{a.bucket}/objects'; u = lambda k: base + '/' + urllib.parse.quote(k, safe='/')
    def put(k, data):
        r = json.loads(call('PUT', u(k), data))
        if r['result']['etag'] != md5(data): raise RuntimeError('checksum mismatch ' + k)
    def keys(prefix):
        out = []; cur = None
        while True:
            r = json.loads(call('GET', base + '?per_page=1000&prefix=' + urllib.parse.quote(prefix) + ('&cursor=' + cur if cur else ''))); out += [x['key'] for x in r['result']]
            cur = (r.get('result_info') or {}).get('cursor')
            if not cur or not r['result']: return out
    if keys(f'sections/_dont-use-{a.stage}/') and not os.path.exists(a.state): sys.exit('this folder for originals is in use already: choose a new --stage')
    done = set(open(a.state).read().split()) if os.path.exists(a.state) else set(); log = open(a.state, 'a'); skip = set(x for x in a.skip.split(',') if x); only = set(x for x in a.only.split(',') if x)
    tot = N.NEW(); st = dict(moved=0, unchanged=0, bad=[])
    def conv_doc(d):
        c = N.NEW()
        for f in ('text', 'commentary'):
            if f in d: d[f] = N.walk(d[f], c)
        return c
    if a.mode == 'sections':
        ks = [k for k in keys('sections/') if k.endswith('.json') and not k.startswith('sections/_dont-use') and (a.include_bavli or not k.startswith('sections/bavli/'))]
        if only: ks = [k for k in ks if any(k.startswith('sections/' + o.replace('-', '/', 1) + '/') for o in only)]
        # also pick up files that were moved but whose fixed copy was never written (an interrupted run)
        live = set(ks); P = f'sections/_dont-use-{a.stage}/'
        lost = ['sections/' + k[len(P):] for k in keys(P) if k.endswith('.json') and not k.startswith(P + 'packs/')]
        lost = [k for k in lost if k not in live and (a.include_bavli or not k.startswith('sections/bavli/'))]
        if only: lost = [k for k in lost if any(k.startswith('sections/' + o.replace('-', '/', 1) + '/') for o in only)]
        print('missing live copies to rebuild:', len(lost), flush=True); done -= set(lost); ks += lost
        def job(k):
            if k in done: return
            bk = f'sections/_dont-use-{a.stage}/' + k[len('sections/'):]; raw = call('GET', u(k)); recovered = False
            if raw is None:
                raw = call('GET', u(bk)); recovered = True
                if raw is None: st['bad'].append((k, 'missing')); return
            d = json.loads(raw); before = json.dumps([d.get('text'), d.get('commentary')], ensure_ascii=False); c = conv_doc(d)
            if sum(c.values()) == 0 and not recovered: st['unchanged'] += 1; log.write(k + '\n'); log.flush(); return
            if not N.verify(before, json.dumps([d.get('text'), d.get('commentary')], ensure_ascii=False)): st['bad'].append((k, 'verify')); return
            new = json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode()
            if not recovered:
                put(bk, raw); call('DELETE', u(k))
            put(k, new)
            st['moved'] += 1
            for n in c: tot[n] += c[n]
            log.write(k + '\n'); log.flush()
        with ThreadPoolExecutor(a.threads) as ex: list(ex.map(job, ks))
    elif a.mode == 'packs':
        books = sorted(k.split('/')[1] for k in keys('packs/') if k.endswith('/index.json')); books = [b for b in books if b not in skip and (not only or b in only)]
        stamp = time.strftime('dm%Y%m%d%H%M%S')
        for b in books:
            if b in done: continue
            raw_idx = call('GET', u(f'packs/{b}/index.json')); idx = json.loads(raw_idx); files = {}; new = {i: bytearray() for i in range(len(idx['files']))}; secs = {}; ok = True; ct = N.NEW()
            for sec, (fi, off, ln) in sorted(idx['secs'].items(), key=lambda kv: (kv[1][0], kv[1][1])):
                if fi not in files: files[fi] = call('GET', u(f'packs/{b}/{idx["files"][fi]}'))
                blob = files[fi][off:off + ln]; d = json.loads(blob); before = json.dumps([d.get('text'), d.get('commentary')], ensure_ascii=False); c = conv_doc(d)
                if sum(c.values()):
                    if not N.verify(before, json.dumps([d.get('text'), d.get('commentary')], ensure_ascii=False)): ok = False; break
                    blob = json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode()
                    for n in c: ct[n] += c[n]
                secs[sec] = [fi, len(new[fi]), len(blob)]; new[fi] += blob
            if not ok: st['bad'].append(b); continue
            if sum(ct.values()) == 0: st['unchanged'] += 1; log.write(b + '\n'); log.flush(); continue
            mv = f'sections/_dont-use-{a.stage}/packs/{b}/'
            put(mv + 'index.json', raw_idx)
            for fi, data in files.items(): put(mv + idx['files'][fi], data)
            nidx = dict(idx); nidx['files'] = [f'{stamp}-{i}.bin' for i in range(len(idx['files']))]; nidx['secs'] = secs
            for i, data in new.items(): put(f'packs/{b}/{nidx["files"][i]}', bytes(data))
            put(f'packs/{b}/index.json', json.dumps(nidx, ensure_ascii=False, separators=(',', ':')).encode())
            st['moved'] += 1
            for n in ct: tot[n] += ct[n]
            log.write(b + '\n'); log.flush()
    else:
        books = sorted(k.split('/')[1] for k in keys('packs/') if k.endswith('/index.json')); books = [b for b in books if b not in skip and (not only or b in only)]
        for b in books:
            if b in done: continue
            cur = set(json.loads(call('GET', u(f'packs/{b}/index.json')))['files'])
            for k in keys(f'packs/{b}/'):
                f = k.split('/')[-1]
                if f == 'index.json' or f in cur or not f.endswith('.bin'): continue
                data = call('GET', u(k))
                if data is None: continue
                put((f'sections/_dont-use-{a.stage}/packs/' if f.startswith('dn') else 'sections/_dont-use/packs/') + f'{b}/{f}', data); call('DELETE', u(k)); st['moved'] += 1
            log.write(b + '\n'); log.flush()
    print(json.dumps(dict(mode=a.mode, moved=st['moved'], unchanged=st['unchanged'], rewritten=tot, problems=len(st['bad']), first_problems=st['bad'][:5])))
if __name__ == '__main__': main()
