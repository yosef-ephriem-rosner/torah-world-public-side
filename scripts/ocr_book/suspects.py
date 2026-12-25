#!/usr/bin/env python3
"""Last proof of an OCR'd sefer. Lists words nobody writes that become a common word when one look-alike letter is exchanged, and pasuk references that fit only with one letter changed.
  suspects.py <ocr dir> --lex lex.json [--sheet out.jpg --lines lines.jsonl --img <img dir>]
The list is only a list: most hits are misprints of the print itself, and those stay. Only worn look-alike letters are corrected, in <ocr dir>/fixes.json: {"words": {"read": "right"}}."""
import argparse, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import live
LOOK = {'ב': 'כנ', 'כ': 'בנ', 'נ': 'גכב', 'ג': 'נ', 'ה': 'חת', 'ח': 'הת', 'ת': 'חה', 'ו': 'זין', 'ז': 'ו', 'ן': 'וז', 'י': 'ו', 'ד': 'רך', 'ר': 'ד', 'ך': 'ד', 'ם': 'ס', 'ס': 'ם', 'ט': 'מ', 'מ': 'ט', 'ע': 'צ', 'צ': 'ע'}
def suspects(d, lex):
    out = []
    for p in sorted(glob.glob(os.path.join(d, 'pages', 'n*.txt')), key=lambda p: int(re.findall(r'\d+', os.path.basename(p))[0])):
        k = int(re.findall(r'\d+', os.path.basename(p))[0])
        for i, l in enumerate(x for x in open(p, encoding='utf-8').read().split('\n') if x.strip()):
            for w in live.WORD.findall(l):
                if len(w) < 3 or lex.get(w, 0) > 5 or re.search('[״׳"\']', w): continue
                alt = sorted(((lex.get(v, 0), v) for j in range(len(w)) for r in LOOK.get(w[j], '') for v in [w[:j] + r + w[j + 1:]]), reverse=True)
                if alt and alt[0][0] >= max(25, 150 * lex.get(w, 0)): out.append((k, i, w, alt[0][1], alt[0][0], l))
    return out
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('dir'); ap.add_argument('--lex', required=True); ap.add_argument('--extra', default=''); ap.add_argument('--sheet'); ap.add_argument('--lines'); ap.add_argument('--img'); a = ap.parse_args()
    S = suspects(a.dir, json.load(open(a.lex))); 
    for x in filter(None, a.extra.split(';')):
        k, w = x.split(':'); L = [l for l in open(os.path.join(a.dir, 'pages', f'n{k}.txt'), encoding='utf-8').read().split('\n') if l.strip()]; S += [(int(k), i, w, '?', 0, l) for i, l in enumerate(L) if w in l][:1]
    for n, (k, i, w, v, c, l) in enumerate(S): print(n, f'n{k}', w, '->', v, c, '|', l[max(0, l.find(w) - 18):l.find(w) + len(w) + 18])
    if a.sheet:
        from PIL import Image, ImageDraw
        box = {}
        for l in open(a.lines, encoding='utf-8'): x = json.loads(l); box[(x['page'], x['text'])] = x['box']
        T = []
        for n, (k, i, w, v, c, l) in enumerate(S):
            b = box.get((k, l.strip()))
            if not b: print('no box', n); continue
            im = Image.open(os.path.join(a.img, f'n{k}.jpg')).convert('L'); W = b[2] - b[0]; pos = (l.find(w) + len(w) / 2) / len(l); cx = b[2] - pos * W; T.append((n, im.crop((int(cx - 330), max(0, b[1] - 14), int(cx + 330), b[3] + 14))))
        H = max(t.height for _, t in T) if T else 0; cols = 2; rows = -(-len(T) // cols); hh = 120; sh = Image.new('L', (cols * 760, rows * hh), 255); dr = ImageDraw.Draw(sh)
        for j, (n, t) in enumerate(T): t.thumbnail((680, hh - 6)); x, y = (j % cols) * 760, (j // cols) * hh; sh.paste(t, (x + 60, y)); dr.text((x + 8, y + 30), str(n), fill=0, font_size=26)
        sh.save(a.sheet, quality=88); print(a.sheet, sh.size)
