#!/usr/bin/env python3
"""Builds the training set for our own OCR model from data/ocr_train/*.pages.jsonl and *.lines.jsonl.

  python3 scripts/ocr/build_dataset.py --out ds [--slug a,b] [--min-quality .93] [--images <dir with <slug>/img/n<k>.jpg>]
ds/lines/{train,val,test}/<id>.png + <id>.gt.txt      one printed line and its text (the format of Kraken and Tesseract training)
ds/pages/{train,val,test}.jsonl                        whole pages as question + answer with the picture (the format for tuning an open vision-language model)
ds/report.json                                         what went in, what was left out and why
Left out: lines with a word that may stand for a holy name (our text changes it, the print does not), unreadable or doubtful words, boxes that are not sure.
The split is by page and never changes, so a model is always tested on pages it has not seen. Pictures are fetched from archive.org, never stored in git."""
import argparse, collections, glob, io, json, os, time, urllib.request
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); T = os.path.join(ROOT, 'data', 'ocr_train'); UA = {'User-Agent': 'TorahWorldBot/1.0 (nonprofit)'}
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--slug', default=''); ap.add_argument('--min-quality', type=float, default=.93); ap.add_argument('--images', default=os.path.join(ROOT, 'ocr', 'cache')); a = ap.parse_args(); C = collections.Counter()
ASK = 'Transcribe this scanned page of an old Hebrew book exactly: one printed line per line, in reading order. Unreadable word: [?].'
def picture(slug, r):
    p = os.path.join(a.images, slug, 'img', f"n{r['page']}.jpg")
    if os.path.exists(p): return Image.open(p).convert('RGB')
    for i in range(5):
        try: im = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(r['image_url'], headers=UA), timeout=120).read())).convert('RGB'); time.sleep(1); break
        except OSError: time.sleep(3 * 2 ** i)
    else: raise SystemExit('cannot fetch ' + r['image_url'])
    if im.width < 2000: im = im.resize((3360, im.height * 3360 // im.width))       # the same enlargement as ocr/run.py prep: the boxes refer to it
    return im
for f in sorted(glob.glob(os.path.join(T, '*.pages.jsonl'))):
    slug = os.path.basename(f)[:-12]
    if a.slug and slug not in a.slug.split(','): continue
    L = collections.defaultdict(list)
    for x in map(json.loads, open(os.path.join(T, slug + '.lines.jsonl'), encoding='utf-8')): L[x['page']].append(x)
    for r in map(json.loads, open(f, encoding='utf-8')):
        if (r['quality'] or 0) < a.min_quality: C['page left out: quality'] += 1; continue
        im = picture(slug, r); d = os.path.join(a.out, 'lines', r['split']); os.makedirs(d, exist_ok=True); os.makedirs(os.path.join(a.out, 'pages', 'img'), exist_ok=True); masked = 0
        for x in L[r['page']]:
            why = 'holy name' if x['mask_words'] else 'unreadable' if '[?]' in x['text'] else 'doubtful word' if x.get('doubtful') else 'box not sure' if not x['box_confident'] or not x['box'] else 'no letters' if not any('א' <= c <= 'ת' for c in x['text']) else None
            masked += bool(x['mask_words'])
            if why: C['line left out: ' + why] += 1; continue
            n = f"{slug}-n{x['page']}-{x['line']:03d}"; im.crop(x['box']).convert('L').save(os.path.join(d, n + '.png')); open(os.path.join(d, n + '.gt.txt'), 'w', encoding='utf-8').write(x['text'] + '\n'); C['lines ' + r['split']] += 1
        if masked: C['page kept for lines only (holy name on the page)'] += 1; continue
        ip = os.path.join('img', f"{slug}-n{r['page']}.jpg"); im.save(os.path.join(a.out, 'pages', ip), quality=90)
        with open(os.path.join(a.out, 'pages', r['split'] + '.jsonl'), 'a', encoding='utf-8') as o: o.write(json.dumps({'id': r['id'], 'image': ip, 'messages': [{'role': 'user', 'content': [{'type': 'image', 'image': ip}, {'type': 'text', 'text': ASK}]}, {'role': 'assistant', 'content': r['text']}]}, ensure_ascii=False) + '\n')
        C['pages ' + r['split']] += 1
json.dump(C, open(os.path.join(a.out, 'report.json'), 'w'), ensure_ascii=False, indent=1); print(dict(C))
