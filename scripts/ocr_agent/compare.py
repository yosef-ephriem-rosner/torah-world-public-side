#!/usr/bin/env python3
"""Word difference rate of a reading against a checked page: compare.py <reading.txt> <checked.txt> (points, quotes, brackets and spacing ignored)."""
import re, sys, difflib
def words(p):
    t = open(p, encoding='utf-8').read(); t = re.sub(r'\|SPLIT\|', ' ', t); t = re.sub(r'[\u0591-\u05c7]', '', t)
    return [w for w in (re.sub(r'[^\u05d0-\u05ea0-9?]', '', x) for x in t.split()) if w]
def rate(a, b):
    A, B = words(a), words(b); bad = 0; ex = []
    for op, i, j, k, l in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if op != 'equal': bad += max(j - i, l - k); ex.append((' '.join(A[i:j]), ' '.join(B[k:l])))
    return bad, len(B), ex
if __name__ == '__main__':
    n, t, ex = rate(*sys.argv[1:3]); print(f'{n}/{t} = {100 * n / max(1, t):.2f}%'); [print('  ', x, '|', y) for x, y in ex[:40]]
