#!/usr/bin/env python3
"""Find the scan leaf of every amud. For each volume: archive.org OCR text per leaf vs the site's text of each amud.

Usage: python3 map.py --work DIR [A01 A02 ... | all]     -> data/scans/<tractate>.json
Score = share of the amud's words (weighted by rarity in the volume) that the leaf's OCR contains. An increasing path through the
volume (one leaf at most per amud) with the best total is chosen; an amud is 'ocr' (confirmed) only if its score is high, it beats every
other leaf by a clear margin and the leaf matches no other amud better. All else is 'unconfirmed' and gets no image unless it is listed,
after somebody looked at the page, in data/scans/eye.json: {"<tractate>": {"<sec>": <leaf> or null}}  (null = never show).
"""
import argparse, gzip, json, math, os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from common import *
MIN, MARGIN = 0.30, 0.10

def site(t, secs, work):
    p = os.path.join(work, 'site-' + t + '.json')
    if os.path.exists(p): return json.load(open(p))
    def one(s): return ' '.join(x.get('he') or '' for x in get_json(f'{SITE}/api/section?work=bavli-{t}&sec={s}')['segments'])
    with ThreadPoolExecutor(6) as ex: d = dict(zip(secs, ex.map(one, secs)))
    json.dump(d, open(p, 'w'), ensure_ascii=False); return d

def leaves(vol, work):
    stem = VOLS[vol][0]; a, b = (os.path.join(work, vol + x) for x in ('.txt.gz', '.idx.gz'))
    if not os.path.exists(a): fetch(ia_url(stem, '_hocr_searchtext.txt.gz'), a)
    if not os.path.exists(b): fetch(ia_url(stem, '_hocr_pageindex.json.gz'), b)
    raw = gzip.open(a).read(); idx = json.load(gzip.open(b)); txt = raw.decode('utf-8', 'replace')
    src = txt if abs(idx[-1][1] - len(txt)) < abs(idx[-1][1] - len(raw)) else None
    return [set(words(src[i[0]:i[1]] if src is not None else raw[i[0]:i[1]].decode('utf-8', 'replace'))) for i in idx]

def run(vol, work, cat, eye):
    L = leaves(vol, work); n = len(L); df = {}
    for s in L:
        for w in s: df[w] = df.get(w, 0) + 1
    ts = VOLS[vol][2]; keys = []; M = []
    for t in ts:
        S = site(t, cat[t], work)
        for sec in cat[t]:
            ws = [w for w in set(words(S[sec])) if w in df]; allw = set(words(S[sec]))
            wt = {w: math.log((n + 1) / df[w]) for w in ws}; tot = sum(wt.values()) + 0.0 or 1
            M.append([sum(wt[w] for w in ws if w in l) / tot for l in L]); keys.append((t, sec))
    M = np.array(M)
    for t in ts:                                   # tractates are independent: printed order in the volume is not assumed
        rows = [i for i, k in enumerate(keys) if k[0] == t]; m = M[rows]; k = len(rows)
        sure = [(int(q.argmax()) - i) for i, q in enumerate(m) if np.sort(q)[-1] - np.sort(q)[-2] > .3]; mid = int(np.median(sure)) if sure else 0
        near = np.abs(np.arange(n)[None, :] - np.arange(k)[:, None] - mid) <= 8     # a leaf far from the run is a quotation elsewhere, never the page itself
        D = np.zeros((k + 1, n + 1)); G = np.where(near, m - 0.2, -1)
        for i in range(1, k + 1):
            best = np.maximum(D[i-1][1:], D[i-1][:-1] + G[i-1]); D[i][1:] = np.maximum.accumulate(best)
        i, j, path = k, n, {}
        while i > 0 and j > 0:
            if D[i][j] == D[i][j-1]: j -= 1
            elif D[i][j] == D[i-1][j]: i -= 1
            else: path[i-1] = j - 1; i -= 1; j -= 1
        out = {}; stat = {'ocr': 0, 'eye': 0, 'unconfirmed': 0}
        for r in range(k):
            sec = keys[rows[r]][1]; lf = path.get(r); e = eye.get(t, {})
            row = {'leaf': lf, 'score': None, 'margin': None, 'status': 'unconfirmed'}
            if lf is not None:
                sc = m[r][lf]; oth = np.delete(m[r], lf).max(); col = np.delete(M[:, lf], rows[r]).max()
                row.update(score=round(float(sc), 3), margin=round(float(sc - oth), 3), rival=round(float(sc - col), 3))
                if sc >= MIN and sc - oth >= MARGIN and sc - col >= MARGIN: row['status'] = 'ocr'
            if sec in e: row = {**row, 'leaf': e[sec], 'status': 'eye' if e[sec] is not None else 'unconfirmed'}
            stat[row['status']] += 1; out[sec] = row
        ks = list(out); off = lambda i: out[ks[i]]['leaf'] - i; ch = True
        while ch:                                                 # a match that stands alone at its own offset is not trusted
            ch = False; con = [i for i, s in enumerate(ks) if out[s]['status'] != 'unconfirmed']
            for q, i in enumerate(con):
                nb = con[max(0, q - 1):q] + con[q + 1:q + 2]
                if out[ks[i]]['status'] == 'ocr' and all(off(i) != off(x) for x in nb): out[ks[i]]['status'] = 'unconfirmed'; ch = True; break
        conf = [i for i, s in enumerate(ks) if out[s]['status'] != 'unconfirmed']   # a run of open amudim that fits exactly between two confirmed ones: a guess to look at, still not shown
        for x, y in zip(conf, conf[1:]):
            if out[ks[y]]['leaf'] - out[ks[x]]['leaf'] == y - x:
                for i in range(x + 1, y):
                    if ks[i] not in eye.get(t, {}): out[ks[i]]['guess'] = out[ks[x]]['leaf'] + i - x
        for x, r in ((conf[0], range(conf[0])), (conf[-1], range(conf[-1] + 1, k))):          # before the first / after the last confirmed one
            for i in r:
                if ks[i] not in eye.get(t, {}) and 0 <= out[ks[x]]['leaf'] + i - x < n: out[ks[i]]['guess'] = out[ks[x]]['leaf'] + i - x
        for i, s in enumerate(ks):                                 # sequence and text agree: the guessed leaf is also the best leaf for this amud and vice versa
            g = out[s].get('guess')
            if g is not None and conf[0] - 2 < i < conf[-1] + 2 and g < n and m[i][g] >= .2 and m[i].argmax() == g and M[:, g].argmax() == rows[i]:
                out[s] = {'leaf': g, 'score': round(float(m[i][g]), 3), 'status': 'ocr'}
        stat = {q: sum(v['status'] == q for v in out.values()) for q in stat}
        used = [v['leaf'] for v in out.values() if v['status'] != 'unconfirmed']; assert used == sorted(set(used)), t
        jumps = []; prev = None
        for ix, (s, v) in enumerate(out.items()):
            if v['status'] == 'unconfirmed': continue
            if prev is not None and v['leaf'] - ix != prev: jumps.append(f'{s}:{v["leaf"] - ix - prev:+d}')
            prev = v['leaf'] - ix
        json.dump({'work': 'bavli-' + t, 'volume': vol, 'file': VOLS[vol][0], 'year': VOLS[vol][1], 'leaves': n, 'pages': out},
                  open(os.path.join(DATA, t + '.json'), 'w'), indent=0)
        ok = [v['score'] for v in out.values() if v['status'] == 'ocr']
        bad = [f'{s}@{v["leaf"]}({v["score"]},{v["margin"]},{v.get("rival")})' for s, v in out.items() if v['status'] == 'unconfirmed' and 'guess' not in v]
        ng = sum('guess' in v for v in out.values())
        print(f'{vol} {t}: {len(out)} amudim {stat}, leaves {used[:1]}..{used[-1:]}, score min/median {min(ok, default=0)}/{float(np.median(ok or [0])):.2f}; offset changes {jumps}; guesses to look at {ng}; no guess {bad[:12]}{len(bad) if len(bad) > 12 else ""}', flush=True)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--work', required=True); ap.add_argument('vols', nargs='+'); a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True); os.makedirs(DATA, exist_ok=True)
    c = {b['id'][6:]: b['secs'] for b in get_json(SITE + '/api/catalog')['books'] if b['id'].startswith('bavli-')}
    ep = os.path.join(DATA, 'eye.json'); eye = json.load(open(ep)) if os.path.exists(ep) else {}
    for v in (VOLS if a.vols == ['all'] else a.vols):
        try: run(v, a.work, c, eye)
        except Exception as ex: print(v, 'FAILED', repr(ex), flush=True)
