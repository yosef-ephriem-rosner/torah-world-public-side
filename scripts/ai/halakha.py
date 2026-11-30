#!/usr/bin/env python3
"""Idea 2: Gemara segment <-> Mishneh Torah halakha / Shulchan Arukh seif by shared rare words (idf-weighted cosine,
mutual-nearest-neighbour filter). Output JSON lines with score features.
Usage: halakha.py <corpus dir> <out.jsonl> [--src bavli-berakhot,bavli-shabbat] [--tgt halakhah-mishneh-torah,halakhah-shulchan-arukh]"""
import sys, os, json, math, collections, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hebnlp import *

def units(corpus, prefixes):
    U = []
    for w, secs in corpus.items():
        if not w.startswith(tuple(prefixes)): continue
        for s, segs in secs.items():
            for idx, t in segs:
                st, pos = toks(t)
                if st: U.append((w, s, idx, st))
    return U

def run(corpus, src, tgt, out, topk=2, max_df=150):
    S = units(corpus, src); T = units(corpus, tgt); allu = S + T; N = len(allu)
    df = collections.Counter(); [df.update(set(u[3])) for u in allu]
    stop = {w for w, _ in df.most_common(250)}
    idf = {w: math.log(N / c) for w, c in df.items()}
    def vec(u): return {w for w in u[3] if w not in stop and len(w) >= 3}
    SV = [vec(u) for u in S]; TV = [vec(u) for u in T]
    SI = [sum(idf[w] for w in v) for v in SV]; TI = [sum(idf[w] for w in v) for v in TV]
    tpost = collections.defaultdict(list); spost = collections.defaultdict(list)
    for i, v in enumerate(TV):
        for w in v:
            if df[w] <= max_df: tpost[w].append(i)
    for i, v in enumerate(SV):
        for w in v:
            if df[w] <= max_df: spost[w].append(i)
    def top(vs, vi, post, other_I, my_I):
        sc = collections.defaultdict(float); ns = collections.Counter()
        for w in vs:
            for j in post.get(w, ()): sc[j] += idf[w]; ns[j] += 1
        res = [(s / math.sqrt(my_I * other_I[j]), j) for j, s in sc.items() if ns[j] >= 4 and my_I > 0]
        res.sort(reverse=True); return res[:topk], ns
    best_s = {}; 
    for i, v in enumerate(SV):
        if len(v) < 6: continue
        r, ns = top(v, i, tpost, TI, SI[i]); best_s[i] = {j: (c, ns[j], k) for k, (c, j) in enumerate(r)}
    best_t = {}
    for j, v in enumerate(TV):
        if len(v) < 6: continue
        r, ns = top(v, j, spost, SI, TI[j]); best_t[j] = {i: (c, ns[i], k) for k, (c, i) in enumerate(r)}
    n = 0
    with open(out, 'w') as fo:
        for i, d in best_s.items():
            for j, (c, ns, k) in d.items():
                if j in best_t and i in best_t[j]:
                    shared = sorted(SV[i] & TV[j], key=lambda w: -idf[w])
                    fo.write(json.dumps(dict(work=S[i][0], sec=S[i][1], idx=S[i][2], to=dict(work=T[j][0], sec=T[j][1], idx=T[j][2]), cos=round(c, 3), nshared=ns, rank_s=k, rank_t=best_t[j][i][2], shared=shared[:8]), ensure_ascii=False) + '\n'); n += 1
    print('sources', len(S), 'targets', len(T), 'mutual candidates', n)
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('corpus'); ap.add_argument('out'); ap.add_argument('--src', default='bavli-'); ap.add_argument('--tgt', default='halakhah-mishneh-torah,halakhah-shulchan-arukh'); ap.add_argument('--only', default='')
    a = ap.parse_args(); c = load_corpus(a.corpus, a.only or None)
    run(c, a.src.split(','), a.tgt.split(','), a.out)
