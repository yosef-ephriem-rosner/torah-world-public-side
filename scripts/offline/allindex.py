#!/usr/bin/env python3
"""Word list for the search over everything: python3 scripts/offline/allindex.py <built library folder>   (build.py calls it for the full size)
For every word: in which chapters it stands. Chapters are numbered in the order of importance (main seforim first), so the first numbers are the first results.
Words are brought to a short form, the same as in reader/app.js (stem): prefixes off, vav and yud out. The texts themselves are always checked afterwards, so a short form can only cost time, never a wrong result.
The COMMON words stand in almost every chapter: they are left out alone and kept as pairs of neighbours.
Files: search/<k>.js, base64 of deflate of [4 bytes length of the head][head as JSON: words, bytes of each][numbers as differences, 7 bits a byte]."""
import base64, collections, concurrent.futures as cf, glob, json, os, re, struct, sys, time, zlib
import numpy as np
MK = '[\u0591-\u05bd\u05bf-\u05c7]'
PRE = set('ובהלכמשד'); JOIN = re.compile('(?<=[א-ת])["״”׳\'’]+(?=[א-ת])'); DROP = re.compile(MK + r'|<(?!br)[^>]*>'); WORD = re.compile('[א-ת]{2,}')
COMMON, SHARD = 250, 900_000            # how many words count as common; bytes in one file

def stem(w):
    i = 0
    while len(w) - i > 3 and w[i] in PRE: i += 1
    w = w[i:]; return w[0] + w[1:].replace('ו', '').replace('י', '')
CACHE = {}
def words(s):
    if len(CACHE) > 400_000: CACHE.clear()
    out = []
    for w in WORD.findall(JOIN.sub('', DROP.sub('', s))):
        t = CACHE.get(w)
        if t is None: t = CACHE[w] = stem(w)
        out.append(t)
    return out
def load(p): return json.loads(zlib.decompress(base64.b64decode(open(p, encoding='utf-8').read().split('","')[2][:-2]), -15))
def main_first(c):
    i, cat, typ = c[0], c[3], c[6]; deep = json.dumps(c[4])
    m = typ in 'cd' or re.match(r'halakhah-(mishneh-torah|tur|shulchan-arukh)-', i) or (re.match('(mishnah|yerushalmi|tosefta)-', i) and not re.search('Mefarshim|Commentar', deep))
    return 0 if m else 1 if 'dicta' not in i and '-on-' not in i else 2

def book(a):
    d, i, start, common, kd = a; m = open(os.path.join(d, 'data', i.split('-')[0], i + '.m.js'), encoding='utf-8').read(); m = json.loads(m[m.index('{'):-1]); pos = {s: k for k, s in enumerate(m['secs'])}
    voc = {}; T = []; S = []; df = collections.Counter(); com = set(common or [])
    for n in range(len(m[kd + 'b'])):
        for sec, o in load(os.path.join(d, 'data', i.split('-')[0], f'{i}.{kd}{n}.js')).items():
            have = set()
            for s in (o['s'] if kd == 't' else [x[1] for l in o.values() for x in l]):
                if not s: continue
                w = words(s)
                if common is None: have.update(w); continue
                have.update(x for x in w if x not in com)
                have.update(x + ' ' + y for x, y in zip(w, w[1:]) if x in com and y in com)
            if common is None: df.update(have); continue
            for t in have: T.append(voc.setdefault(t, len(voc)))
            S.extend([start + pos[sec]] * len(have))
    return df if common is None else (list(voc), np.array(T, np.uint32), np.array(S, np.uint32))

def jhash(s):
    h = 0
    for c in s: h = (h * 31 + ord(c)) & 0xffffffff
    return h
def varint(a):
    """differences -> bytes, all at once; also how many bytes each number took"""
    n = np.ones(len(a), np.int64)
    for k in (7, 14, 21): n += a >= (1 << k)
    out = np.zeros(int(n.sum()), np.uint8); p = np.cumsum(n) - n; v = a.astype(np.uint64)
    for k in range(4): z = n > k; out[p[z] + k] = ((v[z] >> np.uint64(7 * k)) & np.uint64(127)).astype(np.uint8) | np.where(n[z] > k + 1, 128, 0).astype(np.uint8)
    return out, n

def build(d):
    """two lists: t = the texts, c = the mefarshim that stand inside them"""
    if os.path.isdir(os.path.join(d, 'search')):
        for x in glob.glob(os.path.join(d, 'search', '*.js')): os.remove(x)
    r = {k: build1(d, k) for k in 'tc'}; r['zip_mb'] = round(r['t']['packed_mb'] + r['c']['packed_mb'], 1); return r

def build1(d, kd):
    t0 = time.time(); cat = json.loads(re.search(r'var TWC=(.*);\n', open(os.path.join(d, 'app', 'catalog.js'), encoding='utf-8').read())[1])
    order = sorted(range(len(cat)), key=lambda k: (main_first(cat[k]), k)); starts = {}; n = 0
    for k in order: starts[cat[k][0]] = n; n += cat[k][7]
    ids = [cat[k][0] for k in order]
    with cf.ProcessPoolExecutor() as ex:
        df = collections.Counter()
        for c in ex.map(book, [(d, i, 0, None, kd) for i in ids], chunksize=4): df.update(c)
        common = [w for w, _ in df.most_common(COMMON)]; print(f'{n} chapters, {len(df)} words, {time.time()-t0:.0f}s', flush=True)
        V = {}; TT = []; SS = []
        for voc, T, S in ex.map(book, [(d, i, starts[i], common, kd) for i in ids], chunksize=4):
            g = np.array([V.setdefault(w, len(V)) for w in voc], np.uint32)
            if len(T): TT.append(g[T]); SS.append(S)
    T = np.concatenate(TT); S = np.concatenate(SS); del TT, SS; print(f'{len(V)} entries, {len(T)} places, {time.time()-t0:.0f}s', flush=True)
    o = np.argsort((T.astype(np.uint64) << np.uint64(32)) | S, kind='stable'); T = T[o]; S = S[o].astype(np.int64); del o
    first = np.r_[True, T[1:] != T[:-1]]; D = np.where(first, S, S - np.r_[0, S[:-1]]); by, ln = varint(D); at = np.flatnonzero(first); size = np.add.reduceat(ln, at); beg = np.cumsum(size) - size
    names = list(V); fam = collections.defaultdict(list)              # one family = same last two letters: a word and the same word with a prefix are always together
    for k in range(len(at)): w = names[T[at[k]]]; fam['+' if ' ' in w else w[-2:]].append((w, k))
    out = os.path.join(d, 'search'); os.makedirs(out, exist_ok=True); files = 0; M = {}; tot = 0; big = 0; cur = []; csz = 0; blob = by.tobytes()
    def write(l):
        nonlocal files, tot, big
        l.sort(); head = json.dumps([[w for w, _ in l], [int(size[k]) for _, k in l]], ensure_ascii=False, separators=(',', ':')).encode(); raw = struct.pack('<I', len(head)) + head + b''.join(blob[beg[k]:beg[k] + size[k]] for _, k in l)
        z = zlib.compressobj(6, zlib.DEFLATED, -15); b = z.compress(raw) + z.flush(); tot += len(b); s = f'TWX("{kd}{files}","{base64.b64encode(b).decode()}")'; big = max(big, len(s)); open(os.path.join(out, f'{kd}{files}.js'), 'w', newline='\n').write(s); files += 1
    for f, l in sorted(fam.items(), key=lambda x: sum(int(size[k]) for _, k in x[1])):
        s = sum(int(size[k]) + len(w) * 2 + 4 for w, k in l); parts = s // SHARD + 1
        if parts > 1:
            M[f] = [files, parts]; P = [[] for _ in range(parts)]
            for w, k in l: P[jhash(w) % parts].append((w, k))
            if cur: M.update({g: [files, 1] for g in [x[0] for x in cur]}); write([y for x in cur for y in x[1]]); cur = []; csz = 0; M[f] = [files, parts]
            for q in P: write(q)
        else:
            if csz + s > SHARD and cur: M.update({x[0]: [files, 1] for x in cur}); write([y for x in cur for y in x[1]]); cur = []; csz = 0
            cur.append((f, l)); csz += s
    if cur: M.update({x[0]: [files, 1] for x in cur}); write([y for x in cur for y in x[1]])
    open(os.path.join(out, kd + 'head.js'), 'w', encoding='utf-8', newline='\n').write(f'TWXH("{kd}",' + json.dumps({'ids': ids, 'common': common, 'fam': M}, ensure_ascii=False, separators=(',', ':')) + ')')
    r = {'chapters': n, 'words': len(df), 'entries': len(V), 'places': len(T), 'files': files + 1, 'packed_mb': round(tot / 1e6, 1), 'folder_mb': round(sum(os.path.getsize(x) for x in glob.glob(out + f'/{kd}*')) / 1e6, 1), 'biggest_file_mb': round(big / 1e6, 2), 'seconds': round(time.time() - t0)}
    print(json.dumps(r), flush=True); return r
if __name__ == '__main__': build(sys.argv[1].rstrip('/'))
