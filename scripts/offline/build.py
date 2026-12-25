#!/usr/bin/env python3
"""Builds the Torah World library that works WITHOUT internet: a folder that opens from index.html by double click.
  1. python3 scripts/offline/fetch.py <cache> --size basic      reads the live data (read only, can be stopped and started again)
  2. python3 scripts/offline/build.py <cache> <out folder> --size basic [--version haredi] [--english] [--zip]
--version leaves out what that version of the site leaves out (public/versions.js): general, haredi (default for basic), strict.
Every text goes through scripts/divine_name again; the build stops if a full holy Name is left anywhere."""
import argparse, base64, collections, datetime, hashlib, html, json, os, re, shutil, subprocess, sys, time, zipfile, zlib
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path[:0] = [HERE, os.path.join(ROOT, 'scripts', 'divine_name')]
import books, names, names_en
from r2 import R2

T_MAX, C_MAX = 700_000, 1_600_000          # characters in one text / mefarshim file before packing
KEEP = {'b', 'i', 'small', 'big', 'br', 'strong', 'em', 'sup', 'sub', 'u'}
TAG = re.compile(r'<(/?)([a-zA-Z][a-zA-Z0-9]*)[^>]*?(/?)>')
def clean(s):
    """only plain layout tags, no attributes (so no pictures, links or scripts can hide in a text)"""
    if '<' in s: s = TAG.sub(lambda m: f'<{m[1]}{m[2].lower()}>' if m[2].lower() in KEEP else (' ' if m[2].lower() in ('p', 'div', 'li', 'tr') else ''), s)
    return s
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))

class Cache(R2):                            # reads the cache only; never the network
    def _call(self, url): raise FileNotFoundError(url)

def section(r, i, sec, ix, bins):
    e = ix and ix['secs'].get(sec)
    if e:
        f = ix['files'][e[0]]
        if f not in bins: bins[f] = r.get(f'packs/{i}/{f}')
        return json.loads(bins[f][e[1]:e[1] + e[2]])
    return r.json(f'sections/{i.replace("-", "/", 1)}/{sec}.json')

def comments(doc, pl, drop, stre):
    """the same placing as worker/index.js /api/section: [who, [[line, html], ...]], line 0 = the whole page"""
    out = []
    for c in doc['commentary']:
        w = c['who']
        if w in drop or (stre and stre.search(c.get('version') or '')): continue
        mv = ((pl or {}).get('moves') or {}).get(w) or {}; pg = set(((pl or {}).get('page') or {}).get(w) or []); l = []
        for seg, arr in c['seg'].items():
            for n, he in enumerate(arr):
                k = f'{seg}:{n + 1}'
                if k in mv: l += [[int(t), n, he] for t in mv[k]] or [[0, n, he]]
                else: l.append([0 if k in pg else int(seg), n, he])
        l += [[0, 1000 + n, he] for n, he in enumerate(c.get('unplaced') or [])]
        l.sort(key=lambda x: (x[0], x[1])); l = [[a, h] for a, _, h in l if h]
        if l: out.append((c, l))
    return out

def one_book(a):
    cache, out, b, ver, opts = a
    i = b['id']; r = Cache(cache); st = collections.Counter(); T = names.NEW(); src = collections.OrderedDict(); fix = 0
    stre = re.compile(ver['src'], re.I) if ver['src'] else None
    private = b.get('data') and json.load(open(os.path.join(opts['private'], b['data']), encoding='utf-8'))
    ix = None if private else r.json(f'packs/{i}/index.json'); bins = {}
    pix = None if private else r.json(f'linkpacks/{i}/placement.index.json'); pb = {}
    alt = r.json(f'altbase/{i}.json') if stre and b['type'] == 'daf' else None
    def he(s):
        nonlocal fix
        s2 = names.rewrite(clean(s))[0]
        if re.search('[A-Za-z]', re.sub('<[^>]*>', '', s2)): s2 = names_en.rewrite_en(s2)
        if s2 != clean(s): fix += 1
        return s2
    def credit(who, x):
        k = J([who, x.get('version') or '', x.get('license') or '', x.get('source') or '']); src[k] = src.get(k, 0) + 1
    folder = os.path.join(out, 'data', i.split('-')[0]); os.makedirs(folder, exist_ok=True)
    chunks = {'t': [], 'c': [], 'e': []}; cur = {'t': {}, 'c': {}, 'e': {}}; size = {'t': 0, 'c': 0, 'e': 0}; bounds = {'t': [], 'c': [], 'e': []}; secs = []; whos = collections.Counter()
    def flush(k):
        if not cur[k]: return
        n = len(chunks[k]); raw = J(cur[k]).encode(); z = zlib.compressobj(9, zlib.DEFLATED, -15); d = z.compress(raw) + z.flush()
        d_ = os.path.join(out, 'english', i.split('-')[0]) if k == 'e' else folder; os.makedirs(d_, exist_ok=True)
        with open(os.path.join(d_, f'{i}.{k}{n}.js'), 'w', newline='\n') as f: f.write(f'TWD("{i}","{k}{n}","{base64.b64encode(d).decode()}")')
        chunks[k].append(len(raw)); bounds[k].append(len(secs)); cur[k] = {}; size[k] = 0
    eix = (r.json(f'enpacks/{i}/index.json') if opts['english'] else None) or {}; ebin = r.get(f'enpacks/{i}/{eix["file"]}') if eix.get('secs') else None
    for sec in b['secs']:
        d = private.get(sec) if private else section(r, i, sec, ix, bins)
        if not d: st['missing'] += 1; st['miss:' + i] += 1; continue
        t = d['text']; seg = t['segments']
        if stre and stre.search(t.get('version') or ''):      # a version without Steinsaltz: the other Gemara text
            s2 = alt and alt['secs'].get(sec)
            if s2 and len(s2) == len(seg): seg, t = s2, {**alt, 'segments': s2}; st['alt'] += 1
            else: st['noalt'] += 1; continue
        pl = None
        if pix and sec in pix['secs']:
            e = pix['secs'][sec]; f = pix['files'][e[0]]
            if f not in pb: pb[f] = r.get(f'linkpacks/{i}/{f}')
            pl = json.loads(pb[f][e[1]:e[1] + e[2]])
        o = {'s': [he(x or '') for x in seg]}
        if isinstance(d.get('at'), list): o['at'] = d['at']
        cs = {}
        for c, l in comments(d, pl, set(ver['who']), stre):
            cs.setdefault(c['who'], []).extend([a_, he(h)] for a_, h in l); whos[c['who']] += len(l); credit(c['who'], c)
        if not any(o['s']) and not cs: st['empty'] += 1; continue
        credit('', t); st['secs'] += 1; st['segs'] += len(o['s']); st['comments'] += sum(map(len, cs.values()))
        n = sum(map(len, o['s'])); st['chars'] += n
        if size['t'] and size['t'] + n > T_MAX: flush('t')
        cur['t'][sec] = o; size['t'] += n
        n = sum(len(x[1]) for l in cs.values() for x in l); st['cchars'] += n
        if size['c'] and size['c'] + n > C_MAX: flush('c')
        if cs: cur['c'][sec] = cs
        size['c'] += n
        if ebin and sec in eix['secs']:
            e = eix['secs'][sec]; vs = [v for v in json.loads(ebin[e[0]:e[0] + e[1]]).get('versions', []) if not (stre and stre.search(v.get('title') or ''))]
            if vs:
                v = vs[0]; es = [names_en.rewrite_en(clean(x or '')) for x in v['segments']]; bad = [y for x in es for y in names_en.scan(x)]
                if bad: raise SystemExit(f'{i} {sec}: holy name in the English: {bad[:3]}')
                n = sum(map(len, es)); credit('English', {'version': v.get('title'), 'license': v.get('license'), 'source': v.get('source')})
                if size['e'] and size['e'] + n > T_MAX: flush('e')
                cur['e'][sec] = es; size['e'] += n
        secs.append(sec)
    for k in 'tce': flush(k)
    if not secs: return i, None, st, fix, [], []
    lab = {s: names.rewrite(str(b['secLabels'][s]).strip())[0] for s in secs if b.get('secLabels') and b['secLabels'].get(s) is not None}
    m = {'secs': secs, 'lab': lab, 'word': b.get('secWord'), 'wordEn': b.get('secWordEn'), 'tb': bounds['t'], 'cb': bounds['c'], 'eb': bounds['e'], 'who': [w for w, _ in whos.most_common()], 'src': [json.loads(k) for k in src]}
    with open(os.path.join(folder, f'{i}.m.js'), 'w', encoding='utf-8', newline='\n') as f: f.write(f'TWM("{i}",{J(m)})')
    return i, {'n': len(secs), 'first': secs[0], 'en': len(chunks['e'])}, st, fix, m['src'], sorted(whos)

BIG4 = names.FOUR
def check_names(out):
    """opens every finished file again, unpacks it, and looks for a full holy Name (Hebrew, or Latin letters)"""
    bad = []; n = 0
    for root, _, fs in os.walk(out):
        for f in fs:
            p = os.path.join(root, f)
            if not f.endswith(('.js', '.html', '.txt', '.css')): continue
            s = open(p, encoding='utf-8').read(); n += 1
            if s.startswith('TWD('): s = zlib.decompress(base64.b64decode(s.split('","')[2][:-2]), -15).decode()
            plain = re.sub(r'<[^>]*>', '', s) if ('data' + os.sep in p or 'english' + os.sep in p) else s
            if BIG4.search(plain) or names.rewrite(s)[0] != s: bad.append((p, 'he'))
            if 'english' + os.sep in p and names_en.scan(s): bad.append((p, 'en'))
    return n, bad

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cache'); ap.add_argument('out'); ap.add_argument('--size', default='basic', choices=['basic', 'full']); ap.add_argument('--version', choices=['general', 'haredi', 'strict'])
    ap.add_argument('--english', action='store_true'); ap.add_argument('--zip', action='store_true'); ap.add_argument('--private', default='.'); ap.add_argument('--only', default=''); a = ap.parse_args()
    version = a.version or ('haredi' if a.size == 'basic' else 'general'); t0 = time.time()
    X = json.loads(subprocess.check_output(['node', os.path.join(HERE, 'extract.js')])); ver = X['VERSIONS'][version]; r = Cache(a.cache); cat = books.catalog(r)
    ids = [i for i in books.choose(cat, a.size) if not any(re.search(p, i) for p in ver['ids'])]
    if a.only: ids = [i for i in ids if re.search(a.only, i)]
    if os.path.exists(a.out):
        if not os.path.exists(os.path.join(a.out, 'app', 'catalog.js')) and os.listdir(a.out): sys.exit(a.out + ' is not an offline library: choose an empty folder')
        shutil.rmtree(a.out)
    os.makedirs(os.path.join(a.out, 'app'))
    jobs = [(a.cache, a.out, cat[i], ver, {'english': a.english, 'private': a.private}) for i in ids]; st = collections.Counter(); C = []; S = []; fixes = 0; W = set()
    with ProcessPoolExecutor() as ex:
        for i, info, s, fix, src, whos in ex.map(one_book, jobs):
            st += s; fixes += fix; b = cat[i]
            if not info: print('left out (no text):', i); continue
            h = X['HIER'].get(i); g = h if h else [[g, X['HEGROUP'].get(g, '')] for g in (b.get('group') or '').split(' / ') if g]; W.update(whos)
            C.append([i, b['he'], b['title'], b['cat'], g, b.get('order') or 0, {'daf': 'd', 'chumash': 'c'}.get(b['type'], 'm'), info['n'], info['first'], b.get('author') or '', info['en']]); S.append([i, src])
    order = list(X['CAT']) + ['Responsa', 'Jewish Thought', 'Second Temple']; C.sort(key=lambda x: (order.index(x[3]) if x[3] in order else 99, x[5]))
    day = datetime.date.today().isoformat(); info = {'size': a.size, 'version': version, 'versionHe': ver['he'], 'versionEn': ver['en'], 'date': day, 'seforim': len(C), 'english': int(a.english)}
    w = lambda p, s: open(os.path.join(a.out, p), 'w', encoding='utf-8', newline='\n').write(s)
    w('app/catalog.js', f'var TWI={J(info)};\nvar TWC={names.rewrite(J(C))[0]};\nvar TWN={J({"who": X["HEWHO"], "cat": X["CAT"], "order": X["ORDER"]})};\n')
    w('app/sources.js', f'TWS({names.rewrite(J(S))[0]});\n')
    A = os.path.join(HERE, 'reader')
    for f in ('app.js', 'inflate.js', 'about.js'): shutil.copy(os.path.join(A, f), os.path.join(a.out, 'app', f))
    shutil.copy(os.path.join(ROOT, 'public', 'companions.js'), os.path.join(a.out, 'app', 'companions.js')); shutil.copy(os.path.join(A, 'index.html'), a.out)
    F = os.path.join(ROOT, 'public', 'fonts'); b64 = lambda f: 'data:font/woff2;base64,' + base64.b64encode(open(os.path.join(F, f), 'rb').read()).decode()
    css = open(os.path.join(A, 'style.css'), encoding='utf-8').read()
    w('app/style.css', re.sub(r'url\(([\w-]+\.woff2)\)', lambda m: f'url({b64(m[1])})', css))
    os.makedirs(os.path.join(a.out, 'licenses'))
    for f in ('OFL-FrankRuhlLibre.txt', 'OFL-NotoRashiHebrew.txt'): shutil.copy(os.path.join(F, f), os.path.join(a.out, 'licenses', f))
    L = [f'Torah World, library without internet. Sources and licenses of all {len(C)} seforim in this folder ({day}).', 'Keep this file with every copy. License texts: creativecommons.org/licenses', '']
    for i, src in S:
        L += ['', f'{cat[i]["he"]} | {cat[i]["title"]}'] + [f'  {who or "text"}: {v} | {li} | {so}' for who, v, li, so in src]
    w('licenses/SOURCES.txt', names.rewrite('\n'.join(L))[0]); shutil.copy(os.path.join(A, 'READ-ME.txt'), a.out)
    n, bad = check_names(a.out)
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(a.out) for f in fs)
    rep = {**info, 'files': n, 'folder_mb': round(size / 1e6, 1), 'texts_changed_by_name_check': fixes, 'files_with_full_name': len(bad), 'counts': {k: v for k, v in st.items() if not k.startswith('miss:')}, 'missing_sections': {k[5:]: v for k, v in st.items() if k.startswith('miss:')}, 'seconds': round(time.time() - t0)}
    if bad: print(J(rep)); print('STOP, full Name in:', bad[:10]); sys.exit(2)
    if a.zip:
        z = a.out.rstrip('/') + '.zip'
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as Z:
            for d, _, fs in os.walk(a.out):
                for f in sorted(fs): p = os.path.join(d, f); Z.write(p, os.path.join(os.path.basename(a.out.rstrip('/')), os.path.relpath(p, a.out)))
        rep['zip_mb'] = round(os.path.getsize(z) / 1e6, 1); rep['zip_sha256'] = hashlib.sha256(open(z, 'rb').read()).hexdigest()
    json.dump(rep, open(a.out.rstrip('/') + '.report.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(rep, indent=1, ensure_ascii=False))
if __name__ == '__main__': main()
