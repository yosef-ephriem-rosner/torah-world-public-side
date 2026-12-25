"""How each OCR'd sefer is divided. parse(ocr_dir, lines_file) -> ([{id, label, segs, notes {segment number: [text]}, pages}], [things to look at])."""
import json, os, re
VAL = dict(zip('אבגדהוזחטיכלמנסעפצקרשת', [*range(1, 10), *range(10, 100, 10), 100, 200, 300, 400])); VAL.update({'ך': 20, 'ם': 40, 'ן': 50, 'ף': 80, 'ץ': 90})
num = lambda s: sum(VAL.get(c, 0) for c in s)
def heb(n):
    s = ''
    for v, c in ((400, 'ת'), (300, 'ש'), (200, 'ר'), (100, 'ק')):
        while n >= v: s += c; n -= v
    if n in (15, 16): return s + 'ט' + 'הוזחט'[n - 15] if n == 99 else s + ('טו' if n == 15 else 'טז')
    for v, c in zip(range(90, 0, -10), 'צפעסנמלכי'):
        if n >= v: s += c; n -= v
    return s + ('' if not n else 'אבגדהוזחט'[n - 1])
def ger(n): s = heb(n); return s + '׳' if len(s) == 1 else s[:-1] + '״' + s[-1]
def page(d, k):
    """the lines of one page; worn look-alike letters corrected from <ocr dir>/fixes.json (whole words, checked on the photos)"""
    f = os.path.join(d, 'fixes.json'); fx = json.load(open(f, encoding='utf-8'))['words'] if os.path.exists(f) else {}
    t = re.sub(r'[א-ת]+(?![״׳א-ת])', lambda m: fx.get(m.group(), m.group()), open(os.path.join(d, 'pages', f'n{k}.txt'), encoding='utf-8').read())
    return [l.strip() for l in t.split('\n') if l.strip() and l.strip() not in ('[?]', '|SPLIT|')]

def paragraphs(L, full):
    """printed lines -> paragraphs: a clearly short line ends one; a new exposition (ד״א / דבר אחר after a stop) starts one"""
    out, cur = [], []
    for l in L:
        cur.append(l)
        if len(l) < full: out.append(' '.join(cur)); cur = []
    if cur: out.append(' '.join(cur))
    P = [p.strip() for o in out for p in re.split(r'(?<=[:.])\s+(?=(?:\(\S{1,3}\) )?(?:ד״א|דבר אחר)[ :,])', o) if p.strip()]
    return [q for p in P for q in shorten(p)]

STOPS = (r'(?<=[:.])\s+', r'(?<=,)\s+(?=(?:\(\S{1,3}\) )?(?:משל ל|למה״ד|מהו |א״ר |אמר ר׳|ר׳ \S+ (?:אומר|אמר)|דבר אחר|ד״א|כיצד|הה״ד|זש״ה|וכן הוא אומר))')
def shorten(p, top=900, want=450):
    """a very long piece is shown in parts, cut only where the print has a stop, or before a new saying"""
    if len(p) <= top: return [p]
    for rx in STOPS:
        best = min((m.start() for m in re.finditer(rx, p) if m.start() > want * .5 and len(p) - m.end() > 150 and p[:m.start()].count('(') == p[:m.start()].count(')')), key=lambda i: abs(i - want), default=None)
        if best and best <= top: return [p[:best].strip()] + shorten(p[best:].strip(), top, want)
    return [p]

def has(d, k): return os.path.exists(os.path.join(d, 'pages', f'n{k}.txt'))
def preface(d, pages, label, cont={}):
    """a plain preface: running text, notes (א) at the foot of the page"""
    main, notes, warn = [], [], []; NUM = r'— ?[\dא-ת]+ ?—|\*?\d{1,2}|[IVX]+'
    for k in pages:
        L = [l for l in page(d, k) if not re.fullmatch(NUM, l)]; i = next((i for i, l in enumerate(L) if i > 3 and (l.startswith(cont.get(k, '¤')) or re.match(r'\([א-ת\d]{1,2}\) ', l))), len(L)); main += L[:i]
        for l in L[i:]:
            m = re.match(r'\(([א-ת\d]{1,2})\) (.*)', l)
            if m: notes.append([m[1], m[2]])
            else: notes[-1][1] += ' ' + l
    P = [main[0]] + paragraphs(main[1:], 45); S = {'id': '0.1', 'label': label, 'segs': P, 'notes': {}, 'pages': list(pages)}
    for mark, t in notes:
        i = next((i + 1 for i, p in enumerate(P) if f'({mark})' in p), None)
        if i is None: warn.append(f'preface: note ({mark}) has no mark'); i = len(P)
        S['notes'].setdefault(i, []).append(f'<b>({mark})</b> {t}')
    return S, warn

def likkutim(d, lines):
    """Four parts (א ב ג ד), each with lettered pieces; notes with letters at the foot of the page; then a list and an afterword."""
    CONT = {18: 'הילקוט, ובטעות', 32: 'וארוך מכל מגדל'}      # pages whose notes begin with the rest of a note of the page before
    S, notes, warn, part, n, head, cur = [], [], [], 0, 0, [], None
    for k in range(8, 40):
        L = page(d, k); L = [l for l in L if not re.fullmatch(r'— ?\d+ ?—|\*?\d{1,2}', l)]
        i = next((i for i, l in enumerate(L) if re.match(r'[א-ת]{1,3}\) ', l) and i > 5 and not l.startswith('א) (במדרש')), len(L))
        if k in CONT:
            i = next(j for j, l in enumerate(L) if l.startswith(CONT[k])); 
        for l in L[i:]:
            m = re.match(r'([א-ת]{1,3})\) (.*)', l)
            if m: notes.append([k, m[1], m[2]])
            elif notes: notes[-1][2] += ' ' + l
        for l in L[:i]:
            if re.fullmatch(r'[אבגד]\.', l): part += 1; n = 0; cur = None; head = []; warn += [] if num(l[:-1]) == part else [f'n{k}: part {l}']; continue
            m = re.match(r'([א-ת]{1,2})[.)] (?=\S)', l)
            if m and part and num(m[1]) == n + 1:
                n += 1; cur = {'part': part, 'n': n, 'lines': [(k, l[m.end():])], 'head': ' '.join(head) if n == 1 else ''}; S.append(cur); continue
            if m and part and cur and num(m[1]) in range(n + 2, n + 5): warn.append(f'n{k}: letter {m[1]} after {n}: {l[:40]}')
            (cur['lines'].append((k, l)) if cur else head.append(l))
    out = []
    for s in S:
        text = [l for _, l in s['lines']]; full = 48; P = paragraphs(text, full); pg = sorted({k for k, _ in s['lines']})
        if s['head']: P[0:0] = [f"<b>{s['head']}</b>"]
        out.append({'id': f"{s['part']}.{s['n']}", 'label': f"חלק {ger(s['part'])} אות {ger(s['n'])}", 'segs': P, 'notes': {}, 'pages': pg, '_l': s['lines']})
    for k, mark, t in notes:                                    # the mark (א) stands in the text of the same page (or the last lines of the page before)
        t = re.sub(r'\s+', ' ', t).strip(); hit = None
        for s in out:
            if k not in s['pages']: continue
            mine = [j for j, (q, l) in enumerate(s['_l']) if q == k and f'({mark})' in l]
            if mine: hit = s; break
        if hit is None: warn.append(f'n{k}: note {mark}) has no mark in the text: {t[:50]}'); hit = next(s for s in reversed(out) if k in s['pages']); idx = len(hit['segs'])
        else: idx = next((i + 1 for i, p in enumerate(hit['segs']) if f'({mark})' in p), len(hit['segs']))
        hit['notes'].setdefault(idx, []).append(f'<b>{mark})</b> {t}')
    rows = [l for k in (40, 41) if os.path.exists(os.path.join(d, "pages", f"n{k}.txt")) for l in page(d, k) if not re.fullmatch(r'— ?\d+ ?—|\*?\d{1,2}', l)]; T, rest = [], []
    for l in rows: (T if '|' in l else rest).append(l)
    out.append({'id': '5.1', 'label': 'רשימת המאמרים בילקוט', 'segs': [l.replace(' | ', ' · ') for l in T] + ([' '.join(rest)] if rest else []), 'notes': {}, 'pages': [40, 41]})
    L = [l for l in page(d, 42) if not re.fullmatch(r'— ?\d+ ?—|\*?\d{1,2}', l)]; out.append({'id': '6.1', 'label': 'סוף דבר', 'segs': [L[0]] + paragraphs(L[1:], 40), 'notes': {}, 'pages': [42]})
    if has(d, 2): S0, w = preface(d, [k for k in range(2, 8) if has(d, k)], 'פתח דבר', {4: 'פ׳ נצבים אך חסר'}); out.insert(0, S0); warn += w
    return out, warn

def split_page(L, cut):
    """[note lines] [text lines] [note lines] of one page: text is set larger, so its lines hold fewer letters than cut. Short lines stay with the block before them, a chapter heading opens the text."""
    def cost(l, kind):
        if re.match(r'פרק [א-ת]{1,2}[׳״]', l) and len(l) < 14: return 0 if kind == 't' else 40
        n = len(l); lemma = 12 if 'וכו׳' in l[:70] else 0         # „the words, וכו׳." opens a piece of the commentary
        if kind == 't': return max(0, n - cut) + lemma
        return 0 if n >= cut or l.endswith(':') or n < cut * .5 else (cut - n)
    n = len(L); best = None; T = [0]; N = [0]
    for l in L: T.append(T[-1] + cost(l, 't')); N.append(N[-1] + cost(l, 'n'))
    for a in range(n + 1):
        for b in range(a, n + 1):
            c = N[a] + T[b] - T[a] + N[n] - N[b] + (2 if a else 0) + (2 if b < n else 0) + (20 if b - a == 1 and n > 5 and not L[a].endswith(':') else 0)
            if best is None or (c, -a, -b) < best: best = (c, -a, -b)
    a, b = -best[1], -best[2]; return L[:a], L[a:b], L[b:]

WD = lambda s: [w for w in re.sub(r'[^א-ת ]', '', re.sub(r'<[^>]*>', '', s)).split()]
def baraita(d, lines):
    """Text above, the editor's commentary below in smaller letters; chapters פרק א׳ …; a piece of the commentary opens with the words it explains."""
    ks = sorted(int(re.findall(r'\d+', f)[0]) for f in os.listdir(os.path.join(d, 'pages')) if re.fullmatch(r'n\d+\.txt', f)); warn, S, C = [], [], []; cur = {'title': 'פתיחה', 'lines': []}; S.append(cur); ch = 0
    for k in [k for k in ks if k >= 16]:
        L = [l for l in page(d, k) if not re.match(r'(\d+ )?ברייתא דמלאכת המשכן', l) and not re.fullmatch(r'\*?\d{1,3}\*?', l)]; a, tx, b = split_page(L, 73)
        at = len(S) - 1; C += [(k, at, l) for l in a]
        for l in tx:
            m = re.match(r'פרק ([א-ת]{1,2})[׳״]?([א-ת]?)[׳]?\.?$', l)
            if m:
                ch += 1; cur = {'title': l.rstrip('.'), 'lines': []}; S.append(cur)
                if num(m[1] + (m[2] or '')) != ch: warn.append(f'n{k}: {l} after chapter {ch - 1}')
            else: cur['lines'].append((k, l))
        C += [(k, len(S) - 1, l) for l in b]
    out = []
    for i, s in enumerate(S):
        P, pages, cur = [], [], []
        for k, l in s['lines']:
            cur.append((k, l))
            if l.endswith(':') or (l.endswith('.') and len(l) < 48): P.append(cur); cur = []
        if cur: P.append(cur)
        s['P'] = P; out.append({'id': str(i + 1), 'label': s['title'], 'segs': [' '.join(l for _, l in p) for p in P], 'notes': {}, 'pages': sorted({k for k, _ in s['lines']}), '_k': [{k for k, _ in p} for p in P]})
    piece, pieces = None, []
    for j, (k, at, l) in enumerate(C):                              # a printed paragraph of the commentary; inside it a new piece starts after a colon
        for q in re.split(r'(?<=:) ', l):
            if piece is None or piece[2].endswith(':'): piece = [k, at, q]; pieces.append(piece)
            else: piece[2] += ' ' + q
    last = (0, 0); lost = 0
    for k, at, t in pieces:
        lem = WD(re.split(r'\.|וכו׳', t)[0])[:8]; best = None
        if 1 < len(lem) or (lem and len(lem[0]) > 4 and '.' in t[:30]):
            for i in {last[0], at, max(0, at - 1)}:
                for g, sg in enumerate(out[i]['segs']):
                    w = set(WD(sg)); n = sum(x in w for x in lem) / len(lem); near = any(0 <= k - q <= 6 for q in out[i]['_k'][g])     # the commentary runs behind the text, never ahead
                    v = (round(n, 2), (i, g) >= last, -abs((i - last[0]) * 20 + g - last[1]))
                    if n >= .75 and near and (best is None or v > best[0]): best = (v, i, g)
        if best: last = (best[1], best[2])
        else: lost += 1
        i, g = last; out[i]['notes'].setdefault(g + 1, []).append(t)
        if k not in out[i]['pages']: out[i]['pages'] = sorted({*out[i]['pages'], k})
    warn.append(f'{len(pieces)} pieces of the commentary, {lost} without own words found in the text (placed with the piece before)')
    return out, warn

BOOKS = {
    'baraita-melekhet-hamishkan': {'id': 'midrash-baraita-melekhet-hamishkan', 'parse': baraita, 'secWord': ('פרק', 'Chapter'), 'notes_who': 'Commentary of R. Meir Ish Shalom', 'notes_title': 'פירוש ר׳ מאיר איש שלום'},
    'likkutim-devarim-zuta': {'id': 'midrash-likkutim-devarim-zuta', 'parse': likkutim, 'secWord': ('אות', 'Section'), 'notes_who': 'Notes of R. S. Buber', 'notes_title': 'הערות ר׳ שלמה באבער'},
}
