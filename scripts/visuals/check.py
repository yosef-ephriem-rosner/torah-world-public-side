#!/usr/bin/env python3
"""Checking pass, machine part. Opens every source again on the live site (not from the cache) and compares every quotation word by word.
python3 scripts/visuals/check.py <work> [id]            one line for each visual
python3 scripts/visuals/check.py <work> <id> --read     the visual's text, then its sources in full, for the reading by eye"""
import sys, json, os
from concurrent.futures import ThreadPoolExecutor
from vlib import OUT, found, texts, section
work = sys.argv[1]; want = [a for a in sys.argv[2:] if not a.startswith('--')]; data = json.load(open(os.path.join(OUT, work + '.json'), encoding='utf-8'))
vis = [v for L in data.values() for v in L if 'views' in v and (not want or v['id'] in want)]
def quotes(o):
    if isinstance(o, dict):
        if o.get('q'): yield o
        for x in o.values(): yield from quotes(x)
    elif isinstance(o, list):
        for x in o: yield from quotes(x)
def window(ref, qs, n=260):
    """the source in full when short, else what stands before and after each quotation"""
    out = []
    from vlib import norm
    for t in texts(ref):
        if len(t) < 700: out.append(t); continue
        for q in qs:
            a, b = norm(q.split('…')[0]), norm(q.split('…')[-1]); i = t.find(a)
            if i >= 0: out.append('…' + t[max(0, i - n):i] + '⟦' + t[i:t.find(b, i) + len(b)] + '⟧' + t[t.find(b, i) + len(b):][:n] + '…')
    return '\n '.join(out)
Q = {v['id']: list(quotes(v)) for v in vis}
with ThreadPoolExecutor(8) as ex: list(ex.map(lambda r: section(*r, fresh=True), {tuple(q['ref'].split('/')[:2]) for L in Q.values() for q in L}))
bad = 0
for v in vis:
    miss = [q for q in Q[v['id']] if not found(q['q'], q['ref'])]; bad += len(miss)
    print(f"{v['id']}: {len(Q[v['id']])} quotations, {len(miss)} not found, checked={v['checked']}"); [print('   NOT FOUND', q['ref'], q['q'][:80]) for q in miss]
    if '--read' in sys.argv:
        def show(o, d=0):
            if isinstance(o, dict) and 'he' in o and 'en' in o: print('  ' * d + o['he'] + ' | ' + o['en'] + (f"  [{o['src']['he']}]" if isinstance(o.get('src'), dict) else ''))
            elif isinstance(o, dict): [show(x, d) for k, x in o.items() if k not in ('q', 'ref', 'src', 'credit')]
            elif isinstance(o, list): [show(x, d + 1) for x in o]
        show(v); [print('\nSOURCE', r, '\n', window(r, [q['q'] for q in Q[v['id']] if q['ref'] == r])) for r in dict.fromkeys(q['ref'] for q in Q[v['id']])]
sys.exit(1 if bad else 0)
