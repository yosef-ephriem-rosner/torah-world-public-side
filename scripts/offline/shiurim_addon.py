#!/usr/bin/env python3
"""The optional shiurim folder (about 11.6 GB for all masechtos), apart from the texts:
  python3 scripts/offline/shiurim_addon.py <new folder> [--only bavli-berakhot,bavli-makkot] [--dafs 4]
Copy what is inside <new folder> over the library folder (it adds shiurim/ and replaces app/addons.js): a player then stands above every daf that has a shiur.
Rav Dovid Grossman, Dafyomi.org, CC BY-NC-ND 3.0: the recordings stay unchanged, free of charge, with his name. Can be stopped and started again."""
import argparse, json, os, time, urllib.request
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--only', default=''); ap.add_argument('--dafs', type=int, default=0); a = ap.parse_args()
L = json.load(open(os.path.join(ROOT, 'public', 'daf-shiurim.json'), encoding='utf-8')); L = {k: v for k, v in L.items() if not a.only or k in a.only.split(',')}; have = {}
for b, x in L.items():
    n, side = int(x['first'][:-1]), x['first'][-1]; got = 0; have[b] = {'item': x['item'], 'pre': x['pre'], 'secs': []}
    while got < (min(a.dafs, x['n']) if a.dafs else x['n']) and n < 180:
        s = f'{n}{side}'; f = f'{x["pre"]}_{n:03d}{side}.MP3'; p = os.path.join(a.out, 'shiurim', x['item'], f); n, side = (n, 'b') if side == 'a' else (n + 1, 'a')
        if s in x.get('miss', []): continue
        got += 1
        if not os.path.exists(p):
            os.makedirs(os.path.dirname(p), exist_ok=True)
            for t in range(4):
                try:
                    with urllib.request.urlopen(urllib.request.Request(f'https://archive.org/download/{x["item"]}/{f}', headers={'User-Agent': 'Mozilla/5.0'}), timeout=300) as r, open(p + '.part', 'wb') as o:
                        while (c := r.read(1 << 20)): o.write(c)
                    os.replace(p + '.part', p); break
                except Exception as e: print(f, e); time.sleep(5 * t + 2)
            else: continue
        have[b]['secs'].append(s)
    print(b, len(have[b]['secs']), 'shiurim', flush=True)
os.makedirs(os.path.join(a.out, 'app'), exist_ok=True); open(os.path.join(a.out, 'app', 'addons.js'), 'w').write('var TWSH=' + json.dumps(have, separators=(',', ':')) + ';\n')
open(os.path.join(a.out, 'shiurim', 'LICENSE.txt'), 'w').write('Shiurim by Rav Dovid Grossman, Dafyomi.org. License: CC BY-NC-ND 3.0 (creativecommons.org/licenses/by-nc-nd/3.0).\nKeep his name, do not change the recordings, never charge money.\n')
