#!/usr/bin/env python3
"""Drop candidates that the site already links (Sefaria links / string-match), using the public /api/links.
Usage: dedupe.py <candidates.jsonl> <new.jsonl> [--catalog catalog.json] [--cache linkcache]"""
import sys, json, os, argparse, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
H = 'https://torah-world.yosefrosner39.workers.dev'
def g(path, **q):
    u = H + path + ('?' + urllib.parse.urlencode(q) if q else ''); err = None
    for _ in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 tw-ai'}), timeout=60))
        except Exception as e: err = e
    raise err
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--catalog', default='catalog.json'); ap.add_argument('--cache', default='linkcache'); a = ap.parse_args()
cat = {b['id']: b['title'] for b in json.load(open(a.catalog))['books']}
def key(t): return f"{cat[t['work']]} {t['sec']}:{t['idx']}" if 'work' in t and t['work'] in cat else (t.get('sefaria') or '')
def load(work, sec):
    fn = f'{a.cache}/{work}__{sec}.json'
    if os.path.exists(fn): return json.load(open(fn))
    d = g('/api/links', work=work, sec=sec); json.dump(d, open(fn, 'w')); return d
os.makedirs(a.cache, exist_ok=True)
R = [json.loads(l) for l in open(a.inp)]; secs = sorted({(r['work'], r['sec']) for r in R}); print(len(secs), 'sections')
with ThreadPoolExecutor(10) as ex: D = dict(zip(secs, ex.map(lambda s: load(*s), secs)))
have = {k: {(l['from'].get('idx'), key(l['to'])) for l in d['links'] if l.get('source') != 'model'} for k, d in D.items()}
new = [r for r in R if (r['idx'], key(r['to'])) not in have[(r['work'], r['sec'])]]
with open(a.out, 'w') as f:
    for r in new: f.write(json.dumps(r, ensure_ascii=False) + '\n')
print(len(R), '->', len(new), 'new')
