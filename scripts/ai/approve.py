#!/usr/bin/env python3
"""Apply the measured thresholds (docs/reports/ai-links.md) to a candidate file and write approved links for publish.py.
Usage: approve.py pasuk|halakha|parallel <candidates.jsonl> <approved.jsonl> [--catalog catalog.json]"""
import sys, json, argparse
ap = argparse.ArgumentParser(); ap.add_argument('kind'); ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--catalog', default='catalog.json'); a = ap.parse_args()
T = {b['id']: b['title'] for b in json.load(open(a.catalog))['books']}
def pasuk(r):
    if r['nmatch'] < 4 or r['cov'] < 0.75: return None
    conf = 0.85 if (r['cov'] >= 0.95 and r['intro']) else 0.75
    return conf, f"paraphrase/partial quotation of {T[r['to']['work']]} {r['to']['sec']}:{r['to']['idx']} ({r['nmatch']} of {r['nverse']} key words)"
def halakha(r):
    if r['cos'] < 0.22 or r['nshared'] < 5: return None
    conf = 0.88 if r['cos'] >= 0.4 else 0.8 if r['cos'] >= 0.3 else 0.68
    return conf, f"same halakhah as {T[r['to']['work']]} {r['to']['sec']}:{r['to']['idx']} (shared terms: {' '.join(r['shared'][:5])})"
def halakha_mishnah(r):
    if r['cos'] < 0.3 or r['nshared'] < 5: return None
    return (0.88 if r['cos'] >= 0.4 else 0.8), f"same halakhah as {T[r['to']['work']]} {r['to']['sec']}:{r['to']['idx']} (shared terms: {' '.join(r['shared'][:5])})"
def parallel(r):
    if r['cos'] < 0.3 or r['nshared'] < 5: return None
    return (0.88 if r['cos'] >= 0.4 else 0.8), f"parallel text in {T[r['to']['work']]} {r['to']['sec']}:{r['to']['idx']} (shared terms: {' '.join(r['shared'][:5])})"
F = dict(pasuk=pasuk, halakha=halakha, parallel=parallel, halakha_mishnah=halakha_mishnah)[a.kind]; n = 0
with open(a.out, 'w') as fo:
    for l in open(a.inp):
        r = json.loads(l); v = F(r)
        if not v: continue
        d = dict(work=r['work'], sec=r['sec'], idx=r['idx'], to=r['to'], conf=v[0], note=v[1]); 
        if 'ws' in r: d['ws'] = r['ws']; d['we'] = r['we']
        fo.write(json.dumps(d, ensure_ascii=False) + '\n'); n += 1
print('approved', n)
