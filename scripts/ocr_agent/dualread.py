# dualread.py - double-keying helper (see docs/OCR_AGENT.md, "Workflow").
#   merge A.txt B.txt OUT.txt        -> OUT.txt = reading A, line by line, with each disagreement written as ⟦A‖B⟧;
#                                        prints the number of disputes. The checker resolves every ⟦..⟧ on a zoomed crop
#                                        and saves the result as the final page (no ⟦ left).
#   log <archive_id> <page> A.txt B.txt FINAL.txt OUT.jsonl
#                                     -> appends one JSON line per dispute {archive_id,page,a,b,final} (evaluation data).
import sys, re, json, difflib

def norm_text(t):
    t = t.replace('"', '״').replace("'", '׳').replace('׳׳', '״')
    return re.sub(r'[ \t]+', ' ', t)

def lines(p):
    return [norm_text(l).strip() for l in open(p, encoding='utf-8') if l.strip()]

def words_with_line(L):
    out = []
    for i, l in enumerate(L):
        for w in l.split(): out.append((w, i))
    return out

def merge(a, b, out):
    A, B = lines(a), lines(b)
    wa, wb = words_with_line(A), words_with_line(B)
    sm = difflib.SequenceMatcher(None, [w for w, _ in wa], [w for w, _ in wb], autojunk=False)
    res = [[] for _ in A]; n = 0
    for t, i1, i2, j1, j2 in sm.get_opcodes():
        if t == 'equal':
            for w, li in wa[i1:i2]: res[li].append(w)
        else:
            n += 1
            sa = ' '.join(w for w, _ in wa[i1:i2]); sb = ' '.join(w for w, _ in wb[j1:j2])
            li = wa[i1][1] if i1 < len(wa) else (wa[-1][1] if wa else 0)
            res[li].append(f'⟦{sa}‖{sb}⟧')
    open(out, 'w', encoding='utf-8').write('\n'.join(' '.join(r) for r in res) + '\n')
    print(f'{n} disputes, {len(wa)} words in A, {len(wb)} in B, lines A {len(A)} / B {len(B)}')

def log(aid, page, a, b, final, out):
    wa = [w for l in lines(a) for w in l.split()]; wb = [w for l in lines(b) for w in l.split()]
    wf = [w for l in lines(final) for w in l.split() if w != '|SPLIT|']
    sm = difflib.SequenceMatcher(None, wa, wb, autojunk=False)
    fa = difflib.SequenceMatcher(None, wa, wf, autojunk=False)
    amap = {}
    for t, i1, i2, j1, j2 in fa.get_opcodes():
        if t == 'equal':
            for k in range(i2 - i1): amap[i1 + k] = j1 + k
    recs = []
    for t, i1, i2, j1, j2 in sm.get_opcodes():
        if t == 'equal': continue
        lo = amap.get(i1 - 1, -1) + 1 if i1 > 0 else 0
        hi = amap.get(i2, len(wf))
        recs.append({'archive_id': aid, 'page': int(page), 'a': ' '.join(wa[i1:i2]), 'b': ' '.join(wb[j1:j2]), 'final': ' '.join(wf[lo:hi])})
    with open(out, 'a', encoding='utf-8') as f:
        for r in recs: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(len(recs), 'disputes logged')

if __name__ == '__main__':
    if sys.argv[1] == 'merge': merge(*sys.argv[2:5])
    elif sys.argv[1] == 'log': log(*sys.argv[2:8])
    else: sys.exit(__doc__ if __doc__ else 'usage: merge|log')
