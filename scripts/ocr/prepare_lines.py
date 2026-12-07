#!/usr/bin/env python3
"""Cut corrected pages into (line image, line text) training pairs for OCR fine-tuning (Tesseract/Kraken style: NNNN.png + NNNN.gt.txt).
Input : data/ocr_train/*.jsonl  (one JSON per page: image_url, text, quality, passes, print)
Output: ocr_data/{train,eval}/<book>-<page>-<line>.png / .gt.txt  + ocr_data/report.json
Method: grayscale -> Otsu-like threshold -> horizontal projection profile -> text-line bands. A page is used only if the number of detected bands equals the number of corrected text lines
(or differs by <=1 after merging tiny bands); otherwise it is skipped and counted (so wrong alignments never become training data). Pages with text containing [?] or quality < --minq are skipped.
Usage: prepare_lines.py [--minq 0.93] [--eval-frac 0.05] [--out ocr_data] [files...]"""
import argparse, glob, hashlib, io, json, os, sys, urllib.request
import numpy as np
from PIL import Image
def bands(img, min_h=14):
    g = np.asarray(img.convert('L'), dtype=np.uint8); t = g.mean() - 0.5 * g.std() if g.std() > 5 else 128
    ink = (g < t).astype(np.uint8); H, W = ink.shape
    ink[:, :int(W * .03)] = 0; ink[:, int(W * .97):] = 0                      # margins
    prof = np.convolve(ink.sum(axis=1), np.ones(5) / 5, mode='same'); thr = max(prof.max() * 0.06, 3)
    on = prof > thr; out = []; s = None
    for y, v in enumerate(on):
        if v and s is None: s = y
        if not v and s is not None:
            if y - s >= min_h: out.append([s, y])
            s = None
    if s is not None and H - s >= min_h: out.append([s, H])
    # merge bands separated by tiny gaps (diacritics / split letters)
    m = []
    for b in out:
        if m and b[0] - m[-1][1] < 6: m[-1][1] = b[1]
        else: m.append(b)
    return m, ink
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('files', nargs='*'); ap.add_argument('--minq', type=float, default=0.93); ap.add_argument('--eval-frac', type=float, default=0.05); ap.add_argument('--out', default='ocr_data')
    a = ap.parse_args(); files = a.files or sorted(glob.glob('data/ocr_train/*.jsonl')); rep = dict(pages=0, used=0, skipped_quality=0, skipped_align=0, skipped_image=0, lines=0)
    for fn in files:
        book = os.path.basename(fn)[:-6]
        for ln in open(fn, encoding='utf-8'):
            if not ln.strip(): continue
            r = json.loads(ln); rep['pages'] += 1
            lines = [l.strip() for l in r['text'].split('\n') if l.strip()]
            if r.get('quality', 1) < a.minq or '[?]' in r['text']: rep['skipped_quality'] += 1; continue
            try: img = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(r['image_url'], headers={'user-agent': 'TorahWorldBot/1.0'}), timeout=90).read()))
            except Exception: rep['skipped_image'] += 1; continue
            bs, _ = bands(img)
            if abs(len(bs) - len(lines)) > 0: rep['skipped_align'] += 1; continue
            split = 'eval' if int(hashlib.md5((book + str(r['page'])).encode()).hexdigest(), 16) % 1000 < a.eval_frac * 1000 else 'train'
            d = os.path.join(a.out, split); os.makedirs(d, exist_ok=True)
            for i, ((y0, y1), t) in enumerate(zip(bs, lines)):
                pad = 4; img.crop((0, max(0, y0 - pad), img.width, min(img.height, y1 + pad))).save(f'{d}/{book}-{r["page"]}-{i:03d}.png')
                open(f'{d}/{book}-{r["page"]}-{i:03d}.gt.txt', 'w', encoding='utf-8').write(t + '\n'); rep['lines'] += 1
            rep['used'] += 1
    os.makedirs(a.out, exist_ok=True); json.dump(rep, open(os.path.join(a.out, 'report.json'), 'w'), indent=1); print(rep)
if __name__ == '__main__': main()
