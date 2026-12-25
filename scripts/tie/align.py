#!/usr/bin/env python3
"""Finds, for every comment of a sefer that is numbered by printed page, the daf / siman / perek (and the line) that it explains.

  python3 scripts/tie/align.py --base <dir> --pages <sections dir> --catalog <catalog.json> --out <dir> [--only id,id] [--blind] [--jobs 4]
base:   one file per base sefer: {sec: {"t": [lines], "c": {"Rashi": {line: [comments]}, ...}}}  (scripts/tie/fetch_base.py)
How:    1. words of the comment (its opening counts most) are looked up as 1-3 word runs in the base text, Rashi and Tosafot; rare runs count more
        2. printed marks at the start of a comment (daf 14a, siman 5, perek 2) are strong evidence
        3. a comment rarely jumps: the best PATH through the sefer is chosen (Viterbi), so one chance match cannot move a comment
--blind ignores the printed marks and then measures the result against them: that is the accuracy test."""
import argparse, collections, json, math, os, re, sys
from multiprocessing import Pool
import numpy as np

FIN = str.maketrans('ךםןףץ', 'כמנפצ'); AB = {'ר': ['רבי'], 'אר': ['אמר', 'רבי'], 'תר': ['תנו', 'רבנן'], 'תש': ['תא', 'שמע'], 'גמ': [], 'מתני': [], 'תוס': [], 'רשי': [], 'דה': []}
STOP = {'וכו', 'כו', 'וגו', 'וכולי', 'שמ', 'עיינ', 'עי'}
def words(s):
    """list of word runs; 'etc.' breaks a run"""
    s = re.sub(r'<[^>]*>', ' ', s); s = re.sub(r'[\u0591-\u05c7]', '', s); s = s.replace('־', ' '); out, run = [], []
    for w in s.split():
        w = re.sub(r'[^א-ת]', '', w).translate(FIN)
        if not w: continue
        if w in STOP:
            if run: out.append(run); run = []
        else: run += AB.get(w, [w])
    if run: out.append(run)
    return out
GV = dict(zip('אבגדהוזחטיכלמנסעפצקרשת', [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400]))
def gem(w):
    w = re.sub(r'[^א-ת]', '', w).translate(FIN)
    if not w or len(w) > 4: return None
    v = [GV[c] for c in w]
    if any(v[i] < v[i + 1] for i in range(len(v) - 1)) and w not in ('רעב', 'שדמ', 'רצח', 'ערב', 'רחצ', 'ערה', 'דש'): return None
    return sum(v)
Q = r'["״\'׳”“’]*'; LET = r'([א-ת][א-ת"״\'׳”“’]{0,5})'
M_DAF = re.compile(r'^[^א-ת]*(?:ב?דף|ד[\'׳’])\s+' + LET + r'\s*[,.]?\s*(?:ע' + Q + r'([אב])(?![א-ת])|עמוד\s+([אב])(?![א-ת]))?')
M_AMUD = re.compile(r'^[^א-ת]*(?:(?:שם|דף הנ' + Q + r'ל)\s+)?ע' + Q + r'([אב])(?![א-ת])')
M_SIM = re.compile(r'^[^א-ת]*(?:סי[\'׳’]|סימן|סי)\s+' + LET)
M_PER = re.compile(r'^[^א-ת]*(?:פרק\s+' + LET + r'|פ["״”]([א-ת]{1,2})(?![א-ת]))(?:[^א-ת]*(?:הלכה|משנה|מ|ה)["״”\' ]+([א-ת]{1,2})(?![א-ת]))?')

class Base:
    """units = amud / siman / perek / halakhah of the chosen seforim, with an index of word runs"""
    def __init__(s, d, ids, order, titles={}):
        s.W, s.work, s.sec, s.pos, s.num, s.am, s.lines = [], [], [], [], [], [], []; s.names = []; s.vocab = {}; F, U = [], []; s.byn = {}
        for wi, i in enumerate(ids):
            b = json.load(open(os.path.join(d, i + '.json'), encoding='utf-8')); s.W.append(i); s.names.append(' '.join(w for r in words(re.sub(r'^(משנה תורה, |משנה |תלמוד ירושלמי )(הלכות )?', '', titles.get(i, ''))) for w in r) if len(ids) > 1 and not i.startswith(('halakhah-shulchan', 'tanakh')) else '')
            for p, sec in enumerate(x for x in order[i] if x in b):
                u = len(s.work); s.work.append(wi); s.sec.append(sec); s.pos.append(p); m = re.match(r'(\d+)(?:([ab])|\.(\d+))?$', sec); n = int(m.group(1)) if m else -1
                a = {'a': 1, 'b': 2}.get(m.group(2)) if m and m.group(2) else int(m.group(3)) if m and m.group(3) else 0
                s.num.append(n); s.am.append(a); s.byn.setdefault((wi, n), []).append(u); L = []
                for k, t in enumerate(b[sec]['t'], 1): L.append((k, t))
                for who, seg in b[sec]['c'].items():
                    for k, cs in seg.items(): L += [(int(k), c if isinstance(c, str) else c.get('he', '')) for c in cs]
                fs = set()
                for k, t in L: fs.update(s.feats(words(t), True))
                F.append(np.fromiter(fs, np.int64, len(fs))); U.append(np.full(len(fs), u, np.int32)); s.lines.append(L)
        F, U = np.concatenate(F), np.concatenate(U); o = np.argsort(F, kind='stable'); s.F, s.U = F[o], U[o]; s.N = len(s.work)
        s.work, s.pos, s.num, s.am = map(np.array, (s.work, s.pos, s.num, s.am)); s.last = np.array([s.pos[s.work == w].max() for w in range(len(ids))])
    def feats(s, runs, new=False):
        for r in runs:
            v = [s.vocab.setdefault(w, len(s.vocab) + 1) if new else s.vocab.get(w, 0) for w in r]
            for i, a in enumerate(v):
                if not a: continue
                yield a
                if i + 1 < len(v) and v[i + 1]:
                    yield a << 21 | v[i + 1]
                    if i + 2 < len(v) and v[i + 2]: yield a << 42 | v[i + 1] << 21 | v[i + 2]
    def look(s, runs, w, acc):
        fs = set(s.feats(runs))
        for f in fs:
            i, j = np.searchsorted(s.F, f, 'left'), np.searchsorted(s.F, f, 'right'); df = j - i; big = f >> 21
            if not df or df > (150 if big else 12): continue
            v = w * (math.log(s.N / df) if df < s.N else 0) * (1.0 if f >> 42 else .8 if big else .45)
            for u in s.U[i:j]: acc[u] = acc.get(u, 0) + v
def cut(text):
    """(opening words, following words): the opening is what a mefaresh quotes from the base text"""
    t = text
    for M in (M_DAF, M_AMUD, M_SIM, M_PER):
        m = M.match(t)
        if m: t = t[m.end():]; break
    t = re.sub(r'^[^א-ת]+', '', t); m = re.search(r'ד["״”\']{1,2}ה\s', t[:90])
    if m: t = t[m.end():]
    w = t.split(); return ' '.join(w[:12]), ' '.join(w[12:45])
def mark(B, text, kind):
    """(number, second number or 0) printed at the start of the comment, or None"""
    if kind == 'none': return None
    if kind == 'daf':
        m = M_DAF.match(text)
        if m and gem(m.group(1)) and gem(m.group(1)) <= 176: return gem(m.group(1)), {'א': 1, 'ב': 2}.get(m.group(2) or m.group(3), 0)
        m = M_AMUD.match(text); return (None, {'א': 1, 'ב': 2}[m.group(1)]) if m else None
    if kind == 'siman':
        m = M_SIM.match(text); return (gem(m.group(1)), 0) if m and gem(m.group(1)) else None
    m = M_PER.match(text)
    if m:
        n = gem(m.group(1) or m.group(2)); return (n, gem(m.group(3) or '') or 0) if n and n <= 50 else None

def align(B, segs, kind, blind):
    """segs = [(page, index, text)] -> unit per comment, and how it was found: 2 = own match, 1 = goes with the one before"""
    best = {}; back = []; marks = []
    for q, (pg, ix, t) in enumerate(segs):
        acc = {}; a, b = cut(t); new = ix > 0 or not q or t.lstrip()[:1] == ':' or bool(mark(B, t, kind)); B.look(words(a), 1.0 if new else .5, acc); B.look(words(b), .3, acc)
        top = sorted(acc.items(), key=lambda x: -x[1])[:14]; em = {int(u): min(v, 26) for u, v in top if v > 3}
        mk = mark(B, t, kind) if new else None; marks.append(mk); head = {}
        if len(t) < 75:                                      # a title line: "tractate X", "laws of X"
            z = ' ' + ' '.join(w for r in words(t) for w in r) + ' '
            for wi, name in enumerate(B.names):
                if name and re.search(r' (?:מסכת|מס|הלכות|הל|חידושי) ' + re.escape(name) + ' ', z) and 'סילוק' not in t and 'סליק' not in t and 'הדרנ' not in z: u = int(np.argmax(B.work == wi)); head[u] = 1; em[u] = em.get(u, 0) + 24
        if mk and not blind and new:
            n, am = mk; ws = {int(B.work[u]) for u in best} or range(len(B.W))
            if n:
                for w in ws:
                    for u in B.byn.get((w, n), []):
                        if not am or B.am[u] == am: em[u] = em.get(u, 0) + 13
                        elif kind == 'daf': em[u] = em.get(u, 0) + 5
            else:
                for u in list(best):
                    if B.am[u] != am:
                        for v in (u - 1, u + 1):
                            if 0 <= v < B.N and B.work[v] == B.work[u] and B.num[v] == B.num[u]: em[v] = em.get(v, 0) + 6
        if not best: nb = {u: v for u, v in em.items()}; ptr = {u: None for u in nb}
        else:
            P = np.fromiter(best, np.int64); V = np.fromiter(best.values(), float); mx = V.max(); nb = {}; ptr = {}
            for u, v in best.items():                       # no own evidence: stay where the one before was
                if v > mx - 30: nb[u] = v + 3.5; ptr[u] = (u, 1)
            for u, e in em.items():
                same = B.work[P] == B.work[u]; d = B.pos[P] - B.pos[u]; f = np.log2(1 + np.abs(d)); c = np.where(same, np.where(d <= 0, .8 * f, 1.5 + 1.3 * f), 4 if u in head else 17 + .25 * math.log2(1 + int(B.pos[u])))
                s = V - c; k = int(s.argmax()); v = s[k] + max(e, 3.5) + .1
                if v > nb.get(u, -1e9): nb[u] = v; ptr[u] = (int(P[k]), 2 if e > 6 else 1)
            if len(nb) > 70: keep = sorted(nb, key=nb.get)[-70:]; nb = {u: nb[u] for u in keep}
        best = nb; back.append(ptr)
    if not best: return [], marks
    u = max(best, key=best.get); path = []
    for p in reversed(back):
        x = p.get(u)
        if x is None: path.append((u, 2 if u in p else 0)); path += [(None, 0)] * (len(segs) - len(path)); break
        path.append((u, x[1])); u = x[0]
    return path[::-1], marks

def line(B, u, text):
    """line of the unit that the opening words quote, and how surely (3 per shared run of three words); (0, 0) = no clear line"""
    a = words(cut(text)[0]); q = set(B.feats(a)); sc = collections.Counter()
    for k, t in B.lines[u]:
        c = q & B.cache.setdefault((u, k, id(t)), set(B.feats(words(t))))
        sc[k] = max(sc[k], sum(3 if f >> 42 else 1.5 if f >> 21 else .2 for f in c))
    top = sc.most_common(2); return (top[0][0], round(top[0][1], 1)) if top and top[0][1] >= 3 and (len(top) < 2 or top[0][1] > top[1][1]) else (0, 0)

TR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'names.json'), encoding='utf-8'))
def choose(e, C):
    """which base seforim this sefer can be on: family by catalog group, narrowed by names in its title"""
    i, g, h = e['id'], e['group'], ' ' + re.sub(r'[()\-–,]', ' ', e['he']) + ' '
    fam = TR['family_override'].get(i) or ('rambam' if g == 'Mishneh Torah Commentaries' else 'sa' if g == 'Shulchan Arukh Commentaries' else i.split('-')[0])
    ids = [b['id'] for b in C if fam_of(b) == fam]; pick = [w for n, ws in TR['title'].get(fam, {}).items() if re.search(r'[ בה]' + n + ' ', h) for w in ws]
    return fam, [x for x in ids if x in set(pick)] or ids
def fam_of(b):
    g, i = b['group'], b['id']
    if '-dicta-' in i: return None
    if b['cat'] in ('Talmud', 'Mishnah', 'Yerushalmi') and g.startswith('Seder'): return i.split('-')[0]
    return {'Mishneh Torah': 'rambam', 'Shulchan Arukh': 'sa', 'Torah': 'tanakh', 'Prophets': 'tanakh', 'Writings': 'tanakh'}.get(g)
KIND = {'bavli': 'daf', 'sa': 'siman', 'tanakh': 'none'}   # in Tanakh seforim 'perek' is often the author's own chapter, so marks there say nothing
_B = {}; TITLES = {}
def run(job):
    e, fam, ids, a, order = job; key = tuple(ids)
    if key not in _B: _B.clear(); _B[key] = Base(a.base, ids, order, TITLES); _B[key].cache = {}
    B = _B[key]; d = os.path.join(a.pages, e['id'].split('-')[0], e['id'].split('-', 1)[1]); segs = []
    for s in e['secs']:
        for i, t in enumerate(json.load(open(os.path.join(d, s + '.json'), encoding='utf-8'))['text']['segments']): segs.append((s, i, t))
    kind = KIND.get(fam, 'perek'); short = [i for i, (_, _, t) in enumerate(segs) if len(t.split()) <= 6 and i + 1 < len(segs) and mark(B, t, kind)]; H = set(short)
    for i in reversed(short): segs[i + 1] = (segs[i + 1][0], segs[i + 1][1], re.sub(r'^[^א-ת]+', '', segs[i][2]) + ' ' + re.sub(r'^[^א-ת]+', '', segs[i + 1][2]))
    keep = [i for i in range(len(segs)) if i not in H]; full = segs; segs = [segs[i] for i in keep]
    path, marks = align(B, segs, KIND.get(fam, 'perek'), a.blind); r = {'id': e['id'], 'fam': fam, 'segs': len(segs), 'own': sum(1 for _, k in path if k == 2)}
    T = [(m, p) for m, p in zip(marks, path) if m and m[0] and p[0] is not None]                       # printed marks as the measure
    r['marks'] = len(T); r['ok'] = sum(1 for m, p in T if B.num[p[0]] == m[0]); r['near'] = sum(1 for m, p in T if abs(int(B.num[p[0]]) - m[0]) <= 1)
    A = [(m, p) for m, p in T if m[1]]; r['marks2'] = len(A); r['ok2'] = sum(1 for m, p in A if B.num[p[0]] == m[0] and B.am[p[0]] == m[1])
    r['works'] = collections.Counter(B.W[B.work[p[0]]] for p in path if p[0] is not None).most_common(8)
    if True:
        B.cache.clear(); LN = [line(B, u, t) if k == 2 else (0, 0) for (s, i, t), (u, k) in zip(segs, path)]
        out = [[s, i, None if u is None else B.W[B.work[u]], None if u is None else B.sec[u], l[0], k, l[1], *([m[0], m[1]] if m and m[0] and a.blind else [])] for (s, i, t), (u, k), l, m in zip(segs, path, LN, marks)]
        nxt = {}   # headings take the place of the comment they open
        for i in reversed(sorted(H)): nxt[i] = nxt.get(i + 1, i + 1)
        pos = {q: n for n, q in enumerate(keep)}; out += [[full[i][0], full[i][1], *out[pos[j]][2:5], 1, 0] for i, j in nxt.items() if j in pos]; o2 = {s: n for n, s in enumerate(e['secs'])}; out.sort(key=lambda x: (o2[x[0]], x[1]))
        json.dump(out, open(os.path.join(a.out, e['id'] + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    return r
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--base', required=True); ap.add_argument('--pages', required=True); ap.add_argument('--catalog', required=True); ap.add_argument('--out', required=True); ap.add_argument('--only', default=''); ap.add_argument('--blind', action='store_true'); ap.add_argument('--jobs', type=int, default=4); a = ap.parse_args()
    C = json.load(open(a.catalog))['books']; order = {b['id']: b['secs'] for b in C}; TITLES.update({b['id']: b['he'] for b in C}); os.makedirs(a.out, exist_ok=True); J = []
    for e in C:
        if '-dicta-' in e['id'] and (not a.only or e['id'] in a.only.split(',')): fam, ids = choose(e, C); J.append((e, fam, ids, a, order))
    J.sort(key=lambda j: (j[1], j[2])); G = [list(g) for _, g in __import__('itertools').groupby(J, key=lambda j: (j[1], j[2]))]; R = []
    chunks = []
    for g in G:
        k = max(1, min(a.jobs, len(g) // 6)) ; chunks += [g[i::k] for i in range(k)]
    chunks.sort(key=lambda c: -sum(len(j[0]['secs']) for j in c))
    with Pool(a.jobs, maxtasksperchild=1) as p:
        for rs in p.imap_unordered(many, chunks, chunksize=1):
            R += rs; print(len(R), '/', len(J), rs[0]['id'], flush=True)
    json.dump(R, open(os.path.join(a.out, '_report' + ('_blind' if a.blind else '') + '.json'), 'w'), ensure_ascii=False, indent=0)
def many(c): return [run(j) for j in c]
if __name__ == '__main__': main()
