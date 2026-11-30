#!/usr/bin/env python3
"""Resume the upload phase of publish.py from its out/ + cache/ dirs (after a crash/hang): repack every book found in out/ (per kind) and upload the per-file objects.
Safe to repeat (packs are versioned, index uploaded last). Usage: finish_upload.py [--cache cache] [--out out]"""
import sys, os, json, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'links')); sys.path.insert(0, os.path.join(HERE, '..'))
import r2
from pack_links import pack
ap = argparse.ArgumentParser(); ap.add_argument('--cache', default='cache'); ap.add_argument('--out', default='out'); ap.add_argument('--skip-packs', action='store_true'); a = ap.parse_args()
ups = []
for kind in ('links', 'linksin'):
    root = os.path.join(a.out, kind)
    if not os.path.isdir(root): continue
    books = {}
    for book in os.listdir(root):
        secs = {f[:-5] for f in os.listdir(os.path.join(root, book))} | ({f[:-5] for f in os.listdir(os.path.join(a.cache, kind, book))} if os.path.isdir(os.path.join(a.cache, kind, book)) else set())
        books[book] = sorted(secs)
        for f in os.listdir(os.path.join(root, book)): ups.append((f'{kind}/{book}/{f}', os.path.join(root, book, f)))
    if not a.skip_packs: pack(books, a.out, a.cache, kinds=(kind,), threads=2)
rp = os.path.join(a.out, 'reports', 'ai', 'links')
if os.path.isdir(rp): ups += [(f'reports/ai/links/{f}', os.path.join(rp, f)) for f in os.listdir(rp)]
ok = r2.put_many(ups); bad = [u for u, k in zip(ups, ok) if not k]; print('uploaded', len(ups) - len(bad), 'failed', len(bad))
