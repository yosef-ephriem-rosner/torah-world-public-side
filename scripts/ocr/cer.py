#!/usr/bin/env python3
"""Character error rate of a model on the eval split: cer.py <eval_dir> <predictions_dir>  (prediction files NAME.txt next to NAME.gt.txt names). Lower is better; compare Tesseract-stock vs fine-tuned vs Claude."""
import glob, os, sys
def lev(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        c = [i]
        for j, y in enumerate(b, 1): c.append(min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (x != y)))
        p = c
    return p[-1]
ev, pr = sys.argv[1], sys.argv[2]; e = n = 0
for g in glob.glob(ev + '/*.gt.txt'):
    k = os.path.basename(g)[:-7]; f = os.path.join(pr, k + '.txt')
    if not os.path.exists(f): continue
    t = open(g, encoding='utf-8').read().strip(); h = open(f, encoding='utf-8').read().strip(); e += lev(t, h); n += len(t)
print(f'CER {e / max(n, 1):.4f} over {n} chars')
