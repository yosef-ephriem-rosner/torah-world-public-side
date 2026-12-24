#!/usr/bin/env python3
"""Sheets with the top of pages (running title and folio number) for checking by eye.
Usage: contact.py --work DIR <tractate>...        first, middle, last, both sides of every offset change, and all guesses
Label: section, leaf, ? = a guess. Right folio: a-side prints the daf in letters, b-side prints twice the daf in digits (7b = 14)."""
import argparse, json, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
from common import *
from build import raster, crop_box, pdf_of
ap = argparse.ArgumentParser(); ap.add_argument('--work', required=True); ap.add_argument('--rows', type=int, default=15); ap.add_argument('what', nargs='+'); a = ap.parse_args()
for t in a.what:
    m = json.load(open(os.path.join(DATA, t + '.json'))); pdf = pdf_of(m['volume'], a.work); P = m['pages']; pick = {}
    c = [(i, s, v['leaf']) for i, (s, v) in enumerate(P.items()) if v['status'] != 'unconfirmed']
    for i, s, l in (c[0], c[len(c) // 2], c[-1]): pick[s] = (l, '')
    for x, y in zip(c, c[1:]):
        if y[2] - y[0] != x[2] - x[0]: pick[x[1]] = (x[2], '<'); pick[y[1]] = (y[2], '>')
    pick.update({s: (v['guess'], '?') for s, v in P.items() if 'guess' in v})
    order = sorted(pick, key=list(P).index)
    def strip(s):
        im = raster(pdf, pick[s][0], 1400); im = im.crop(crop_box(im)); im = im.crop((0, 0, im.width, int(im.height * .075))); im = im.resize((740, max(1, im.height * 740 // im.width)))
        o = Image.new('RGB', (860, 82), 'white'); o.paste(im.crop((0, 0, 740, 80)), (0, 0)); ImageDraw.Draw(o).text((748, 25), f'{s} {pick[s][1]}\n n{pick[s][0]}', fill='red', font_size=22); return o
    with ThreadPoolExecutor(4) as ex: S = list(ex.map(strip, order))
    n = a.rows * 2
    for k in range(0, len(S), n):
        q = S[k:k+n]; r = (len(q) + 1) // 2; sh = Image.new('RGB', (1720, 82 * r), 'white')
        for i, im in enumerate(q): sh.paste(im, (860 * (i // r), 82 * (i % r)))
        p = os.path.join(a.work, f'sheet-{t}-{k // n}.png'); sh.save(p); print(p, len(q))
