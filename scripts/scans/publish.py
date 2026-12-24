#!/usr/bin/env python3
"""Upload the page images, then scans/<book-id>.json (the page-to-section contract), to R2. Only keys scans/<book-id>.json and img/<book-id>/n<leaf>.webp are ever written.
Usage: publish.py --book <id> --ia <archive id> --name "<title, place, year>" --work <dir> [--gap 1.65]   ; resumable (<work>/uploaded.txt), paced below 200 requests / 5 min.
A page whose image is missing is left out of the json."""
import argparse, json, os, time, urllib.error, urllib.request
from PIL import Image
ap = argparse.ArgumentParser(); [ap.add_argument('--' + k) for k in ('book', 'ia', 'name', 'work')]; ap.add_argument('--gap', type=float, default=1.65); ap.add_argument('--dry', action='store_true'); a = ap.parse_args()
assert not a.book.startswith('bavli')
BASE = 'https://api.cloudflare.com/client/v4/accounts/a0f797077a0c7924e2be43c9d174ecb1/r2/buckets/torah-world-data/objects/'
def put(key, data, ctype, tries=7):
    assert key.startswith(('scans/', 'img/')); err = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE + key, data=data, method='PUT', headers={'Authorization': 'Bearer ' + os.environ.get('CLOUDFLARE_API_TOKEN', 'dummy'), 'Content-Type': ctype}), timeout=120) as r: return r.status
        except urllib.error.HTTPError as e:
            err = f'HTTP {e.code} {e.read()[:200]!r}'
            if e.code not in (429, 500, 502, 503, 504): break
            wait = float(e.headers.get('Retry-After') or 0) or min(60, 2 ** (i + 1))
        except Exception as e: err = repr(e); wait = min(60, 2 ** (i + 1))
        time.sleep(wait + i * 0.3)
    raise RuntimeError(key + ' ' + str(err))
m = json.load(open(os.path.join(a.work, a.book + '.map.json'))); log = os.path.join(a.work, 'uploaded.txt'); done = set(open(log).read().split()) if os.path.exists(log) else set()
out, size = {}, {}
for s, o in m.items():
    e = []
    for p in o['pages']:
        f = os.path.join(a.work, 'img', a.book, f'n{p}.webp')
        if not os.path.exists(f): print('no image', s, p); continue
        if p not in size: size[p] = Image.open(f).size
        e.append({'src': 0, 'img': f'img/{a.book}/n{p}.webp', 'w': size[p][0], 'h': size[p][1], 'page_url': f'https://archive.org/details/{a.ia}/page/n{p}'})
    if e: out[s] = e
doc = {'schema': 1, 'work': a.book, 'sources': [{'name': a.name, 'license': 'Public Domain', 'url': f'https://archive.org/details/{a.ia}'}], 'pages': out}
json.dump(doc, open(os.path.join(a.work, a.book + '.scans.json'), 'w'), ensure_ascii=False, indent=1)
print(a.book, len(out), 'sections', len(size), 'pages')
if a.dry: raise SystemExit
for p in sorted(size):
    k = f'img/{a.book}/n{p}.webp'
    if k in done: continue
    t = time.time(); put(k, open(os.path.join(a.work, k), 'rb').read(), 'image/webp'); open(log, 'a').write(k + '\n'); time.sleep(max(0, a.gap - (time.time() - t)))
put(f'scans/{a.book}.json', json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode(), 'application/json; charset=utf-8'); print('done', a.book)
