"""Hebrew tokenising helpers for the AI-links candidate generators (no nikud, no tags, light prefix stripping)."""
import re, os, sys, json, math, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'links'))
from common import norm, strip_tags, text_words   # reuse the pipeline's normaliser

PRE = 'ובהלמשכד'
def stem(w):
    """crude: drop one conjunction/preposition prefix letter (twice at most) when >=4 letters remain; unify divine names"""
    w = w.replace('יהוה', 'ה')            # tetragrammaton (written ה׳ in Gemara) also inside ל/ב/מ-prefixed forms
    if w == 'ה': return 'ה'
    for _ in range(2):
        if len(w) >= 4 and w[0] in PRE: w = w[1:]
        else: break
    return w
def toks(text):
    """-> (stems, pos) where pos[i] = index of the whitespace word the stem came from (matches the contract's word indexes)"""
    out, pos = [], []
    for wi, w in enumerate(text_words(text)):
        n = norm(w)
        for t in n.split(): out.append(stem(t)); pos.append(wi)
    return out, pos
def load_corpus(d, prefix=None):
    """corpus/<work>__<sec>.json -> {work: {sec: [(idx, text)]}}"""
    c = collections.defaultdict(dict)
    for fn in os.listdir(d):
        if not fn.endswith('.json') or (prefix and not fn.startswith(tuple(prefix.split(',')))): continue
        try: j = json.load(open(os.path.join(d, fn), encoding='utf-8'))
        except ValueError: continue
        c[j['work']][j['sec']] = j['segs']
    return c
