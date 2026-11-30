#!/usr/bin/env python3
"""Idea 1: paraphrased / broken pasuk references. Segment words are matched to a verse by rare-word coverage (order-insensitive,
gaps allowed), skipping exact contiguous quotations (those are already found by scripts/links/stringmatch.py).
Usage: pasuk.py <corpus dir> <out.jsonl> [--src-prefix bavli-] ; each output line = candidate with score features."""
import sys, os, json, math, collections, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hebnlp import *

INTRO = {'שנאמר', 'נאמר', 'דכתיב', 'כתיב', 'שנא', 'הכתוב', 'קרא', 'אומר', 'ואומר', 'שנאמ', 'דכתי', 'דכתיבי', 'כתיבי', 'לאמר', 'מקרא', 'וכתיב', 'שנ', 'כדכתיב', 'דאמר', 'אמר'}

def build_verses(corpus):
    V = []   # (work, sec, idx, stems)
    for w, secs in corpus.items():
        if not w.startswith('tanakh-'): continue
        for s, segs in secs.items():
            for idx, t in segs:
                st, _ = toks(t)
                if st: V.append((w, s, idx, st))
    return V

def run(corpus, src_prefix, out, min_cov=0.75, min_match=3, max_df=250):
    V = build_verses(corpus); N = len(V)
    df = collections.Counter(); [df.update(set(v[3])) for v in V]
    idf = {w: math.log(N / c) for w, c in df.items()}
    stop = {w for w, c in df.most_common(120)}     # את אשר כי על אל לא ... : no evidence
    post = collections.defaultdict(list)
    for vi, v in enumerate(V):
        for w in set(v[3]) - stop:
            if df[w] <= max_df: post[w].append(vi)
    vcont = [set(v[3]) - stop for v in V]
    vtot = [sum(idf[w] for w in c) for c in vcont]
    n = 0; groups = {}
    with open(out, 'w') as fo:
        for work, secs in corpus.items():
            if not work.startswith(tuple(src_prefix.split(','))): continue
            for sec, segs in secs.items():
                for idx, text in segs:
                    st, pos = toks(text)
                    if len(st) < 4: continue
                    first = {}                                 # stem -> positions
                    for i, w in enumerate(st): first.setdefault(w, []).append(i)
                    cand = collections.Counter()
                    for w in first:
                        for vi in post.get(w, ()): cand[vi] += 1
                    for vi, c in cand.items():
                        if c < min_match: continue
                        vc = vcont[vi]
                        if len(vc) < 3: continue
                        mt = [w for w in vc if w in first]
                        if len(mt) < min_match: continue
                        cov = sum(idf[w] for w in mt) / vtot[vi]
                        if cov < min_cov: continue
                        # tightest window containing all matched stems (one occurrence each): positions sorted, minimal span
                        pl = sorted((p, w) for w in mt for p in first[w])
                        need = len(mt); best = None; cnt = collections.Counter(); l = 0; have = 0
                        for r in range(len(pl)):
                            cnt[pl[r][1]] += 1
                            if cnt[pl[r][1]] == 1: have += 1
                            while have == need:
                                sp = (pl[r][0] - pl[l][0] + 1, pl[l][0], pl[r][0])
                                if best is None or sp < best: best = sp
                                cnt[pl[l][1]] -= 1
                                if cnt[pl[l][1]] == 0: have -= 1
                                l += 1
                        if not best: continue
                        span, a, b = best
                        if span > 2.2 * len(mt) + 4: continue
                        # exact contiguous quotation? (longest common contiguous run with the verse)
                        vs = V[vi][3]; run = 0
                        for i in range(a, b + 1):
                            for j in range(len(vs)):
                                k = 0
                                while i + k < len(st) and j + k < len(vs) and st[i + k] == vs[j + k]: k += 1
                                run = max(run, k)
                        ctx = st[max(0, a - 7):a] + st[b + 1:b + 3]
                        intro = int(any(x in INTRO for x in ctx))
                        rec = (dict(work=work, sec=sec, idx=idx, ws=pos[a], we=pos[b], to=dict(work=V[vi][0], sec=V[vi][1], idx=V[vi][2]), cov=round(cov, 3), nmatch=len(mt), nverse=len(vc), span=span, run=run, dfmax=max(df[w] for w in mt), dfmin=min(df[w] for w in mt), intro=intro))
                        groups.setdefault((work, sec, idx, pos[a], pos[b]), []).append(rec)
        # identical wording in several verses (Numbers 7, repeated formulas): only keep a verse that is clearly the best
        for g in groups.values():
            g.sort(key=lambda r: -r['cov'])
            if len(g) > 1 and g[0]['cov'] - g[1]['cov'] < 0.1: continue
            g[0]['alt'] = len(g) - 1; fo.write(json.dumps(g[0], ensure_ascii=False) + '\n'); n += 1
    print('candidates', n)
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('corpus'); ap.add_argument('out'); ap.add_argument('--src-prefix', default='bavli-'); ap.add_argument('--only', default='')
    a = ap.parse_args(); c = load_corpus(a.corpus, a.only or None)
    run(c, a.src_prefix, a.out)
