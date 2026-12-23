#!/usr/bin/env python3
"""Build the offline edition folder: offline/pack.py R2DIR OUTDIR [--books id,id,...]
R2DIR = copy made by offline/fetch_r2.py. The data are the live site's own files; holy names are written the same way as on the site
(scripts/divine_name/names.py is applied once more to every file, so nothing that was missed online gets in)."""
import base64, gzip, hashlib, json, os, re, shutil, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'divine_name'))
import names as N
SRC, OUT = sys.argv[1], sys.argv[2]; ONLY = set(sys.argv[sys.argv.index('--books') + 1].split(',')) if '--books' in sys.argv else None
PARTIAL = '--partial' in sys.argv   # leave out links that were not fetched yet
CHUNK = 2 << 20
GOD = re.compile(N.L(N.ALEF) + N.M + N.L(N.LAMED) + N.M + '(?:' + N.L(N.HE) + N.M + N.L(N.YOD) + '|' + N.L(N.VAV) + N.M + N.L(N.HE) + ')')
def dirty(t): return bool(N.FOUR.search(t) or GOD.search(t))
def rd(k): return open(os.path.join(SRC, k), 'rb').read()
def ex(k): return os.path.exists(os.path.join(SRC, k))
dumps = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode()
def fix(b, cnt):
    """bytes of a JSON file -> bytes with names rewritten (unchanged bytes when nothing is found)"""
    if not dirty(b.decode()): return b
    c = N.NEW(); o = N.walk(json.loads(b), c)
    for k in c: cnt[k] = cnt.get(k, 0) + c[k]
    cnt['files'] = cnt.get('files', 0) + 1; return dumps(o)
class Group:
    def __init__(s, name): s.name, s.buf, s.off, s.n, s.keys, s.size = name, bytearray(), 0, 0, {}, 0; os.makedirs(os.path.join(OUT, 'data', name), exist_ok=True)
    def add(s, key, b): s.keys[key] = [s.off, len(b)]; s.off += len(b); s.buf += b; s.flush(False)
    def flush(s, end=True):
        while len(s.buf) >= CHUNK or (end and s.buf):
            raw = bytes(s.buf[:CHUNK]); del s.buf[:CHUNK]; z = gzip.compress(raw, 9, mtime=0)
            z = z.replace(b'\\', b'\\\\').replace(b'"', b'\\"').replace(b'\r', b'\\r').replace(b'\n', b'\\n')
            d = b'TWD("%s/%d","' % (s.name.encode(), s.n) + z + b'")\n'; s.size += len(d)
            open(os.path.join(OUT, 'data', s.name, f'{s.n}.js'), 'wb').write(d); s.n += 1
BOOKS = {}
def single(w, kind):
    """[(section, bytes)] of a book that is stored as one file per section"""
    d = {'': 'sections/' + w.replace('-', '/', 1), 'clauses.': 'clauses/' + w.replace('-', '/', 1)}.get(kind, kind[:-1] + '/' + w); p = os.path.join(SRC, d)
    if not os.path.isdir(p): return []
    return [(s, rd(f'{d}/{s}.json')) for s in BOOKS[w] if ex(f'{d}/{s}.json')]
def book(w, secl):
    cnt = {}; BOOKS[w] = secl; g = Group(w); nsec = 0
    for d, kinds in (('packs', ['']), ('clausepacks', ['clauses.']), ('linkpacks', ['placement.', 'links.', 'linksin.'])):
        for kind in kinds:
            ik = f'{d}/{w}/{kind}index.json'
            files, secs, out = {}, {}, bytearray(); name = kind + 'all.bin'
            if not ex(ik):
                for sec, b in single(w, kind):
                    b = fix(b, cnt); secs[sec] = [0, len(out), len(b)]; out += b; nsec += d == 'packs'
                if secs: g.add(ik, dumps({'files': [name], 'secs': secs})); g.add(f'{d}/{w}/{name}', bytes(out))
                continue
            idx = json.loads(rd(ik))
            if PARTIAL and d != 'packs' and not all(ex(f'{d}/{w}/' + idx['files'][e[0]]) for e in idx['secs'].values()): continue
            for sec, e in idx['secs'].items():
                f = idx['files'][e[0]]
                if f not in files: files[f] = rd(f'{d}/{w}/{f}')
                b = files[f][e[1]:e[1] + e[2]]
                if len(b) != e[2]: raise SystemExit(f'short section {w} {sec} {kind}')
                b = fix(b, cnt); secs[sec] = [0, len(out), len(b)]; out += b
                if d == 'packs': nsec += 1
            g.add(ik, dumps({'files': [name], 'secs': secs})); g.add(f'{d}/{w}/{name}', bytes(out))
    for k in (f'manifest/{w}.json', f'layouts/{w}.json'):
        if ex(k): g.add(k, fix(rd(k), cnt))
    g.flush(); return w, g.keys, cnt, nsec, g.size
def misc(name):
    cnt = {}; g = Group(name)
    for r, _, fs in sorted(os.walk(os.path.join(SRC, name))):
        for f in sorted(fs):
            k = os.path.relpath(os.path.join(r, f), SRC).replace(os.sep, '/')
            b = rd(k); g.add(k, fix(b, cnt) if name == 'topics' else b)
    g.flush(); return name, g.keys, cnt, 0, g.size
if __name__ == '__main__':
    t0 = time.time()
    if os.path.exists(os.path.join(OUT, 'data')): shutil.rmtree(os.path.join(OUT, 'data'))
    os.makedirs(os.path.join(OUT, 'app'), exist_ok=True)
    books = {}
    for k in ['catalog.json'] + ['catalog/' + f for f in sorted(os.listdir(os.path.join(SRC, 'catalog')))]:
        for b in json.loads(rd(k)).get('books', []): books[b['id']] = b
    hasdoc = lambda i: ex(f'packs/{i}/index.json') or ex('sections/' + i.replace('-', '/', 1))
    ids = [i for i in books if hasdoc(i) and (not ONLY or i in ONLY)]
    lost = [i for i in books if not hasdoc(i)]
    groups, total, secs, size, sizes = {}, {}, {}, 0, {}
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        jobs = [pool.submit(misc, m) for m in ('search', 'topics')] + [pool.submit(book, i, books[i]['secs']) for i in sorted(ids, key=lambda i: -sum(os.path.getsize(os.path.join(SRC, d, i, f)) for d in ('packs', 'linkpacks') if ex(d + '/' + i) for f in os.listdir(os.path.join(SRC, d, i))))]
        for j in jobs:
            n, keys, c, s, z = j.result(); groups[n] = keys; secs[n] = s; size += z; sizes[n] = z
            for k in c: total[k] = total.get(k, 0) + c[k]
    cnt = {}; core = Group('core')
    core.add('catalog.json', fix(dumps({'schema': 1, 'books': [books[i] for i in books if i in groups]}), cnt))
    core.add('hier.json', fix(open(os.path.join(ROOT, 'public', 'hier.json'), 'rb').read(), cnt))
    if ex('offline/legacy.json'): core.add('offline/legacy.json', fix(rd('offline/legacy.json'), cnt))
    core.flush(); groups['core'] = core.keys; size += core.size
    open(os.path.join(OUT, 'data', 'dir.js'), 'wb').write(b'TWDIR(' + dumps({'chunk': CHUNK, 'groups': groups}) + b')\n')
    short = [i for i in ids if secs[i] != len(books[i]['secs'])]
    info = {'built': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), 'books': len(ids), 'sections': sum(secs.values()), 'mb': round(size / 1e6)}
    print(json.dumps({**info, 'names rewritten in books': total, 'in core': cnt, 'books without data': len(lost), 'first': lost[:10], 'section count differs from catalog': [(i, secs[i], len(books[i]['secs'])) for i in short[:20]], 'search MB': round(sizes['search'] / 1e6), 'seconds': round(time.time() - t0)}, ensure_ascii=False))
    json.dump(info, open(os.path.join(OUT, 'app', 'build.json'), 'w'))
