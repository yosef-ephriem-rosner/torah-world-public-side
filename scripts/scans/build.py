#!/usr/bin/env python3
"""Render the confirmed Vilna Shas pages and put them in R2. Re-runnable: pages already uploaded from the same leaf are skipped.

  1. python3 scripts/scans/map.py --work /tmp/scans all           find the leaf of every amud -> data/scans/*.json (already committed)
  2. python3 scripts/scans/contact.py --work /tmp/scans yoma ...  sheets of page headings to look at; decisions go in data/scans/eye.json, then map.py again
  3. python3 scripts/scans/build.py --work /tmp/scans yoma | A05 | all [--keep-pdf]
Needs: pdftoppm (poppler-utils), pillow, numpy, curl; env CLOUDFLARE_API_TOKEN (and CLOUDFLARE_ACCOUNT_ID).
Writes only R2 keys img/bavli-<tractate>/<sec>.webp and scans/bavli-<tractate>.json.
"""
import argparse, io, json, os, subprocess, sys, threading, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
from PIL import Image, ImageFilter
from common import *
ACCT = os.environ.get('CLOUDFLARE_ACCOUNT_ID') or 'a0f797077a0c7924e2be43c9d174ecb1'
BASE = f'https://api.cloudflare.com/client/v4/accounts/{ACCT}/r2/buckets/{os.environ.get("R2_BUCKET", "torah-world-data")}/objects/'
RATE = float(os.environ.get('SCANS_RATE', '1.2'))     # requests per second (Cloudflare allows 1200 per 5 min for everything together)
_lock = threading.Lock(); _next = [0.0]

def r2(method, key, data=None, ctype=None, tries=8):
    assert key.startswith(('scans/', 'img/'))
    for i in range(tries):
        with _lock:
            t = max(time.time(), _next[0]); _next[0] = t + 1 / RATE
        time.sleep(max(0, t - time.time()))
        h = {'Authorization': 'Bearer ' + os.environ.get('CLOUDFLARE_API_TOKEN', 'dummy')}
        if ctype: h['Content-Type'] = ctype
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE + key, data=data, method=method, headers=h), timeout=120) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404 and method == 'GET': return None
            if e.code not in (429, 500, 502, 503, 504) or i == tries - 1: raise RuntimeError(f'{method} {key}: HTTP {e.code} {e.read()[:200]!r}')
            time.sleep(float(e.headers.get('Retry-After') or 0) or min(60, 2 ** (i + 1)))
        except OSError:
            if i == tries - 1: raise
            time.sleep(min(60, 2 ** (i + 1)))

def raster(pdf, leaf, width=2100):
    out = subprocess.run(['pdftoppm', '-f', str(leaf + 1), '-l', str(leaf + 1), '-scale-to-x', str(width), '-scale-to-y', '-1', pdf], capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(out)).convert('RGB')

def crop_box(im):
    """box around the printing plus a margin; when in doubt keeps more of the page"""
    s = im.convert('L').resize((im.width // 3, im.height // 3), Image.BOX); a = np.asarray(s, float); bg = np.asarray(s.filter(ImageFilter.BoxBlur(12)), float)
    ink = a < bg - 28; h, w = ink.shape; e = int(w * .02); ink[:e] = ink[-e:] = False; ink[:, :e] = ink[:, -e:] = False
    def span(c, n, need):
        c = np.convolve(c, np.ones(9), 'same'); i = np.where(c > need)[0]
        return (0, n) if len(i) == 0 else (i[0], i[-1])
    x0, x1 = span(ink.sum(0), w, h * .05); y0, y1 = span(ink.sum(1), h, w * .05); m = int(w * .025)
    return max(0, x0 - m) * 3, max(0, y0 - m) * 3, min(w, x1 + m) * 3, min(h, y1 + m) * 3

def finish(im):
    im = im.crop(crop_box(im))
    if im.width > 1500: im = im.resize((1500, round(im.height * 1500 / im.width)), Image.LANCZOS)
    a = np.asarray(im, np.float32); white = np.percentile(a[::7, ::7].reshape(-1, 3), 60, axis=0); black = np.percentile(a[::7, ::7].mean(2), 1) * .55
    a = (a - black) / (np.maximum(white * .97, black + 60) - black) * np.array([252, 249, 240])   # paper to a light cream, ink to near black
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def encode(im):
    for q in (60, 45, 32, 22):
        b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=4)
        if b.tell() <= 450_000: break
    return b.getvalue()

def pdf_of(vol, work):
    p = os.path.join(work, vol + '.pdf')
    return p if os.path.exists(p) else fetch(ia_url(VOLS[vol][0], '.pdf'), p)

def build(t, pdf, dry=None):
    m = json.load(open(os.path.join(DATA, t + '.json'))); bid = m['work']; key = f'scans/{bid}.json'; stem = m['file']
    want = {s: v['leaf'] for s, v in m['pages'].items() if v['status'] in ('ocr', 'eye')}
    old = json.loads(r2('GET', key) or b'{}').get('pages', {}); done = {s: old[s][0] for s in want if s in old and old[s][0]['page_url'] == page_url(stem, want[s])}
    todo = [s for s in want if s not in done]; size = [0]; fails = []
    def one(s):
        im = finish(raster(pdf, want[s])); b = encode(im); k = f'img/{bid}/{s}.webp'; r2('PUT', k, b, 'image/webp'); size[0] += len(b)
        return s, {'src': 0, 'img': k, 'w': im.width, 'h': im.height, 'page_url': page_url(stem, want[s])}
    sources = [{'name': f'Vilna Shas, Romm {m["year"]}', 'license': 'Public Domain', 'url': f'https://archive.org/details/{ITEM}/{urllib.parse.quote(stem)}'}]
    x = json.load(open(os.path.join(DATA, 'extra.json'), encoding='utf-8')).get(t)             # pages this scan lacks, from another print (data/scans/extra.json)
    if x:
        sources.append({'name': x['name'], 'license': x['license'], 'url': f'https://archive.org/details/{x["item"]}'}); xurl = lambda s: f'https://archive.org/details/{x["item"]}/page/n{x["pages"][s]}/mode/1up'
        add = [s for s in x['pages'] if s not in want]; done.update({s: old[s][0] for s in add if s in old and old[s][0]['page_url'] == xurl(s)}); addtodo = [s for s in add if s not in done]
    else: addtodo = []
    def two(s):
        q = urllib.request.Request(f'https://archive.org/download/{x["item"]}/page/n{x["pages"][s]}_w2100.jpg', headers={'User-Agent': UA})
        for i in range(6):
            try: im = Image.open(io.BytesIO(urllib.request.urlopen(q, timeout=120).read())).convert('RGB'); break
            except OSError:
                if i == 5: raise
                time.sleep(3 * 2 ** i)
        im = finish(im); b = encode(im); k = f'img/{bid}/{s}.webp'; r2('PUT', k, b, 'image/webp'); size[0] += len(b)
        return s, {'src': 1, 'img': k, 'w': im.width, 'h': im.height, 'page_url': xurl(s)}
    def save():
        doc = {'schema': 1, 'work': bid, 'sources': sources,
               'pages': {s: [done[s]] for s in m['pages'] if s in done}}
        r2('PUT', key, json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode(), 'application/json; charset=utf-8')
    with ThreadPoolExecutor(int(os.environ.get('SCANS_JOBS', '4'))) as ex:
        for i, f in enumerate(as_completed([ex.submit(one, s) for s in todo] + [ex.submit(two, s) for s in addtodo])):
            try: s, v = f.result(); done[s] = v
            except Exception as e: fails.append(repr(e)[:200])
            if i % 60 == 59: save()
    todo += addtodo
    if todo or set(old) - set(done): save()
    print(f'{t}: {len(done)}/{len(m["pages"])} amudim online ({len(todo) - len(fails)} new, {size[0] / 1e6:.1f} MB, {len(fails)} failed) {fails[:2]}', flush=True); return not fails

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--work', required=True); ap.add_argument('--keep-pdf', action='store_true'); ap.add_argument('what', nargs='+'); a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True); w = list(VOLS) if a.what == ['all'] else a.what; ok = True
    for vol, (_, _, ts) in VOLS.items():
        ts = [t for t in ts if (vol in w or t in w) and os.path.exists(os.path.join(DATA, t + '.json'))]
        if not ts: continue
        try:
            pdf = pdf_of(vol, a.work)
            for t in ts: ok &= build(t, pdf)
            if not a.keep_pdf: os.remove(pdf)
        except Exception as e: ok = False; print(vol, 'FAILED', repr(e)[:300], flush=True)
    sys.exit(0 if ok else 1)
