#!/usr/bin/env python3
"""Write the four-letter divine name as ד' in R2 section files (text + commentary), keeping every original.
For each sections/<key>.json that contains the name: copy the untouched original to sections/_dont-use/<rest>, verify the copy,
then overwrite the live file with the converted one. Files without the name are not touched. Resumable (done.txt).
Usage: CLOUDFLARE_API_TOKEN=... python3 convert_sections.py keys.json [--write] [--threads 3] [--state done.txt]
Verification per file: no name left, same number of whitespace tokens, only name tokens differ."""
import json, sys, os, re, time, copy, argparse, urllib.request, urllib.parse, urllib.error
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import conv
API = 'https://api.cloudflare.com/client/v4'; TOKEN = os.environ.get('CLOUDFLARE_API_TOKEN', '')
def call(method, url, data=None, tries=25):
    for i in range(tries):
        h = {'Authorization': 'Bearer ' + TOKEN} if TOKEN else {}
        if data: h['Content-Type'] = 'application/json; charset=utf-8'
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method, headers=h), timeout=120) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if e.code not in (429, 500, 502, 503, 504): raise
        except Exception: pass
        time.sleep(min(60, 2 ** (i + 1)))
    raise RuntimeError(url)
def walk(x, c):
    if isinstance(x, str): c[0] += len(conv.NAME.findall(x)); return conv.conv(x)
    if isinstance(x, list): return [walk(i, c) for i in x]
    if isinstance(x, dict): return {k: walk(v, c) for k, v in x.items()}
    return x
tok = lambda x: re.findall(r'\S+', json.dumps(x, ensure_ascii=False))
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('keys'); ap.add_argument('--write', action='store_true'); ap.add_argument('--threads', type=int, default=3); ap.add_argument('--state', default='done.txt'); ap.add_argument('--bucket', default='torah-world-data')
    a = ap.parse_args()
    acct = os.environ.get('CLOUDFLARE_ACCOUNT_ID') or json.loads(call('GET', API + '/accounts'))['result'][0]['id']
    base = f'{API}/accounts/{acct}/r2/buckets/{a.bucket}/objects/'; u = lambda k: base + urllib.parse.quote(k, safe='/')
    keys = json.load(open(a.keys)); done = set(open(a.state).read().split()) if os.path.exists(a.state) else set()
    st = dict(changed=0, names=0, none=0, bad=[]); log = open(a.state, 'a')
    def job(k):
        if k in done: return
        raw = call('GET', u(k))
        if raw is None: st['bad'].append((k, 'missing')); return
        d = json.loads(raw); c = [0]; o = copy.deepcopy(d)
        for f in ('text', 'commentary'):
            if f in d: d[f] = walk(d[f], c)
        if c[0] == 0: st['none'] += 1; log.write(k + '\n'); log.flush(); return
        if 'text' in d and isinstance(d['text'], dict) and c[0]:
            pass
        if conv.NAME.search(json.dumps([d.get('text'), d.get('commentary')], ensure_ascii=False)) or any(x != y and not conv.NAME.search(x) for x, y in zip(tok(o), tok(d))) or len(tok(o)) != len(tok(d)):
            st['bad'].append((k, 'verify')); return
        if a.write:
            bk = 'sections/_dont-use/' + k[len('sections/'):]
            call('PUT', u(bk), raw)
            if call('GET', u(bk)) != raw: st['bad'].append((k, 'backup mismatch')); return
            call('PUT', u(k), json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode())
        st['changed'] += 1; st['names'] += c[0]; log.write(k + '\n'); log.flush()
    with ThreadPoolExecutor(a.threads) as ex: list(ex.map(job, keys))
    print(json.dumps(dict(changed=st['changed'], names=st['names'], files_without_name=st['none'], problems=st['bad'][:10], n_problems=len(st['bad'])), ensure_ascii=False))
if __name__ == '__main__': main()
