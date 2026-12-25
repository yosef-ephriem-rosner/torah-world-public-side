#!/usr/bin/env python3
"""Download (read only) everything the offline library needs into a cache folder. Can be stopped and started again; what is there is skipped.
Usage: python3 scripts/offline/fetch.py <cache dir> [--size basic|full] [--rate 2.5] [--threads 6]"""
import argparse, os, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r2 import R2
import books

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cache'); ap.add_argument('--size', default='basic'); ap.add_argument('--rate', type=float, default=2.5); ap.add_argument('--english', action='store_true'); ap.add_argument('--threads', type=int, default=6)
    a = ap.parse_args(); r = R2(a.cache, a.rate); cat = books.catalog(r); ids = books.choose(cat, a.size)
    t0 = time.time(); n = 0; packed, single = books.where(r)
    alt = {k for k, _ in r.list('altbase/')}; place = {k.split('/')[1] for k, _ in r.list('linkpacks/') if k.endswith('/placement.index.json')}
    tie = {k[4:-5] for k, _ in r.list('tie/')}; en = {k.split('/')[1] for k, _ in r.list('enpacks/') if k.endswith('/index.json')}
    pl1 = {}      # placement of mefarshim: packed, or one small file per section
    for k, _ in r.list('placement/'): pl1.setdefault(k.split('/')[1], []).append(k)
    def one(i):
        try:
            r.get(f'manifest/{i}.json')
            if i in place:
                ix = r.json(f'linkpacks/{i}/placement.index.json')
                for f in ix['files']: r.get(f'linkpacks/{i}/{f}')
            if i in tie: r.get(f'tie/{i}.json')
            if a.english and i in en: ex_ = r.json(f'enpacks/{i}/index.json'); r.get(f'enpacks/{i}/{ex_["file"]}')
            if f'altbase/{i}.json' in alt: r.get(f'altbase/{i}.json')
            if i in packed:
                ix = r.json(f'packs/{i}/index.json')
                for f in sorted({ix['files'][e[0]] for e in ix['secs'].values()}): r.get(f'packs/{i}/{f}')
                miss = [s for s in cat[i]['secs'] if s not in ix['secs']]
            else: miss = cat[i]['secs']
            miss += ['*' + k for k in pl1.get(i, [])]
            return [k[1:] if k[0] == '*' else f'sections/{i.replace("-", "/", 1)}/{k}.json' for k in miss]
        except Exception as e: print('FAILED', i, e, flush=True); return []
    with ThreadPoolExecutor(a.threads) as ex:
        secs = []
        for k, l in enumerate(ex.map(one, ids)):
            secs += l
            if k % 50 == 0: print(f'{k}/{len(ids)} seforim, {r.count} requests, {time.time()-t0:.0f}s', flush=True)
        print(len(secs), 'single sections', flush=True)
        def s1(k):
            try: return r.get(k) is not None
            except Exception as e: print('FAILED', k, e, flush=True); return False
        ok = 0
        for k, g in enumerate(ex.map(s1, secs)):
            ok += g
            if k % 500 == 0: print(f'{k}/{len(secs)} sections, {r.count} requests, {time.time()-t0:.0f}s', flush=True)
    print('done', len(ids), 'seforim;', ok, 'of', len(secs), 'single sections found', flush=True)
main()
