#!/usr/bin/env python3
"""Fetch the confirmed scan pages of a book (map_sections.py output) from archive.org and convert them to webp 1400-1800 px wide (never enlarged beyond the scan).
Usage: fetch_pages.py --book <id> --ia <archive id> --work <dir> [--zip <ia>_jp2.zip already downloaded: much faster than the page service; page n -> file name through djvu.xml]   -> <work>/img/<book-id>/n<leaf>.webp ; resumable. 3 parallel requests at most."""
import argparse, io, json, os, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
ap = argparse.ArgumentParser(); [ap.add_argument('--' + k) for k in ('book', 'ia', 'work', 'zip')]; a = ap.parse_args()
m = json.load(open(os.path.join(a.work, a.book + '.map.json'))); pages = sorted({p for o in m.values() for p in o['pages']}); d = os.path.join(a.work, 'img', a.book); os.makedirs(d, exist_ok=True)
W = 1600
if a.zip:
    import re, zipfile
    Z = zipfile.ZipFile(a.zip); names = {os.path.splitext(os.path.basename(x))[0]: x for x in Z.namelist()}
    leaf = [re.search(r'name="PAGE" value="([^"]*)\.djvu"', o, re.I).group(1) for o in open(os.path.join(a.work, a.ia + '.xml'), encoding='utf-8').read().split('<OBJECT')[1:]]
def fetch(p):
    if a.zip: return zipfile.ZipFile(a.zip).read(names[leaf[p]])
    return urllib.request.urlopen(urllib.request.Request(f'https://archive.org/download/{a.ia}/page/n{p}_w1800.jpg', headers={'user-agent': 'TorahWorldBot/1.0 (nonprofit)'}), timeout=120).read()
def one(p):
    f = os.path.join(d, f'n{p}.webp')
    if os.path.exists(f): return
    for t in range(6):
        try:
            b = fetch(p)
            im = Image.open(io.BytesIO(b)); im.load(); break
        except Exception as e: err = e; time.sleep(min(60, 3 * 2 ** t))
    else: print('FAILED', p, err); return
    im = im.convert('RGB')
    if im.width > W: im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    for q in (82, 75, 66, 56, 46):
        o = io.BytesIO(); im.save(o, 'WEBP', quality=q, method=4)
        if o.tell() <= 450_000: break
    open(f + '.t', 'wb').write(o.getvalue()); os.rename(f + '.t', f)
with ThreadPoolExecutor(3) as ex: list(ex.map(one, pages))
s = [os.path.getsize(os.path.join(d, f)) for f in os.listdir(d) if f.endswith('.webp')]
print(a.book, len(s), 'of', len(pages), 'images; KB min/avg/max', min(s) // 1000, sum(s) // len(s) // 1000, max(s) // 1000)
