#!/usr/bin/env python3
"""Copy the data the live site reads from R2 (read only) into a local folder: offline/fetch_r2.py OUTDIR
Only objects that are in use: files named by the pack indexes and the current search version. Existing files are kept (resume).
Auth: CLOUDFLARE_API_TOKEN (and optionally CLOUDFLARE_ACCOUNT_ID). Follows the quota Cloudflare reports with every answer (Ratelimit header) and pauses well before it is used up."""
import json, os, re, sys, time, threading, urllib.parse, urllib.request, concurrent.futures as cf
OUT = sys.argv[1]; API = 'https://api.cloudflare.com/client/v4'; BUCKET = 'torah-world-data'; RATE = float(os.environ.get('RATE', 25)); KEEP = 120   # requests left for the site's own jobs
TOK = os.environ.get('CLOUDFLARE_API_TOKEN') or 'dummy'
lock = threading.Lock(); nxt = [0.0]
def req(path, tries=7):
    for t in range(tries):
        with lock:
            now = time.time(); w = max(0, nxt[0] - now); nxt[0] = max(now, nxt[0]) + 1 / RATE
        time.sleep(w)
        try:
            with urllib.request.urlopen(urllib.request.Request(API + path, headers={'Authorization': 'Bearer ' + TOK}), timeout=300) as r:
                b = r.read(); n = r.headers.get('content-length')
                m = re.search(r'r=(\d+);t=(\d+)', r.headers.get('ratelimit') or '')
                if m and int(m[1]) < KEEP:
                    with lock: nxt[0] = max(nxt[0], time.time() + int(m[2]) + 1)
                if n and int(n) != len(b): raise OSError('short read')
                return b
        except Exception as e:
            code = getattr(e, 'code', None)
            if code == 404: return None
            if t == tries - 1: raise
            time.sleep(60 if code == 429 else 2 ** t)
ACC = os.environ.get('CLOUDFLARE_ACCOUNT_ID') or json.loads(req('/accounts'))['result'][0]['id']
B = f'/accounts/{ACC}/r2/buckets/{BUCKET}/objects'
def ls(prefix):
    cur, out = None, {}
    while True:
        q = {'prefix': prefix, 'per_page': 1000}
        if cur: q['cursor'] = cur
        d = json.loads(req(B + '?' + urllib.parse.urlencode(q)))
        for o in d['result']: out[o['key']] = (o['size'], o['etag'])
        ri = d.get('result_info') or {}; cur = ri.get('cursor')
        if not ri.get('is_truncated') or not cur: return out
have_f = os.path.join(OUT, '.etags.json')
os.makedirs(OUT, exist_ok=True); have = json.load(open(have_f)) if os.path.exists(have_f) else {}
ALL = {}
def get(key):
    p = os.path.join(OUT, key); size, et = ALL[key]
    if have.get(key) == et and os.path.exists(p) and os.path.getsize(p) == size: return 0
    b = req(B + '/' + urllib.parse.quote(key, safe='/'))
    if b is None or len(b) != size: raise SystemExit(f'bad object {key}: {None if b is None else len(b)} != {size}')
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True); open(p + '.tmp', 'wb').write(b); os.replace(p + '.tmp', p)
    with lock: have[key] = et
    return size
def many(keys, name):
    keys = sorted(keys); t = time.time(); n = tot = 0
    with cf.ThreadPoolExecutor(20) as ex:
        for s in ex.map(get, keys):
            n += 1; tot += s
            if n % 200 == 0:
                print(f'{name} {n}/{len(keys)} {tot/1e6:.0f} MB {time.time()-t:.0f}s', flush=True)
                with lock: json.dump(have, open(have_f, 'w'))
    json.dump(have, open(have_f, 'w')); print(f'{name}: {len(keys)} objects, {tot/1e6:.0f} MB, {time.time()-t:.0f}s', flush=True)
for p in ['catalog', 'packs/', 'linkpacks/', 'clausepacks/', 'layouts/', 'manifest/', 'topics/', 'search/manifest.json']: ALL.update(ls(p))
many([k for k in ALL if k.startswith(('catalog', 'layouts/', 'topics/')) or k == 'search/manifest.json'], 'core')
books = {}
for k in ['catalog.json'] + sorted(x for x in ALL if x.startswith('catalog/')):
    for b in json.load(open(os.path.join(OUT, k))).get('books', []): books[b['id']] = b
v = json.load(open(os.path.join(OUT, 'search/manifest.json')))['v']; ALL.update(ls(f'search/{v}/'))
idx = [k for k in ALL if k.endswith('index.json') and k.startswith(('packs/', 'linkpacks/', 'clausepacks/')) and k.split('/')[1] in books]
many(idx + [k for k in ALL if k.startswith('manifest/') and k[9:-5] in books], 'indexes')
many([k for k in ALL if k.startswith(f'search/{v}/')], 'search')
need, nopack = [], [b for b in books if f'packs/{b}/index.json' not in ALL]
for k in idx:
    d = json.load(open(os.path.join(OUT, k))); used = {e[0] for e in d['secs'].values()}
    need += [os.path.dirname(k) + '/' + f for i, f in enumerate(d['files']) if i in used]
missing = [k for k in need if k not in ALL]
# books that were never packed: one file per section (same for their links / placement / clauses when those have no index)
single = []
for w in nopack:
    a = ls('sections/' + w.replace('-', '/', 1) + '/'); ALL.update(a); single += [f"sections/{w.replace('-', '/', 1)}/{s}.json" for s in books[w]['secs']]
for kind in ('links', 'linksin', 'placement', 'clauses'):
    d = 'clausepacks' if kind == 'clauses' else 'linkpacks'; lone = [w for w in books if f'{d}/{w}/{kind}.index.json' not in ALL]
    a = {} if not lone else ls(kind + '/') if len(lone) > 60 else {k: v for w in lone for k, v in ls(kind + '/' + (w.replace('-', '/', 1) if kind == 'clauses' else w) + '/').items()}
    keep = {kind + '/' + (w.replace('-', '/', 1) if kind == 'clauses' else w) + '/' for w in lone}; a = {k: v for k, v in a.items() if k.rsplit('/', 1)[0] + '/' in keep}; ALL.update(a); single += list(a); print(kind, 'books without index', len(lone), 'single files', len(a), flush=True)
missing += [k for k in single if k not in ALL]; print('books', len(books), 'without packs', len(nopack), 'missing files', len(missing), missing[:10], flush=True)
many([k for k in need if k in ALL and k.startswith('packs/')], 'packs')
many([k for k in need if k in ALL and k.startswith('clausepacks/')], 'clauses')
many([k for k in single if k in ALL], 'single sections')
many([k for k in need if k in ALL and k.startswith('linkpacks/')], 'links')
json.dump({'time': time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()), 'books': len(books), 'missing': missing, 'nopack': nopack}, open(os.path.join(OUT, 'fetched.json'), 'w'))
print('DONE', flush=True)
