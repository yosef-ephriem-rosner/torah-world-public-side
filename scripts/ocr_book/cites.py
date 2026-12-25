"""Printed pasuk references, (דברים ג׳ כ״ד) or (שם שם ב׳), checked against the verse itself.
find(text, state) -> [{ws, we, work, sec, idx, words, cite}] : a reference counts only when the words before (or after) it stand in that verse."""
import re
import live
from books import num
B = {}
for names, wid in (('בראשית', 'genesis'), ('שמות', 'exodus'), ('ויקרא', 'leviticus'), ('במדבר במדב', 'numbers'), ('דברים דברי', 'deuteronomy'), ('יהושע', 'joshua'), ('שופטים', 'judges'), ('ש״א שמואל_א', 'i-samuel'), ('ש״ב שמואל_ב', 'ii-samuel'), ('מ״א מלכים_א', 'i-kings'), ('מ״ב מלכים_ב', 'ii-kings'),
                   ('ישעי ישעיה ישעיהו ישעי׳', 'isaiah'), ('ירמי ירמיה ירמיהו ירמי׳', 'jeremiah'), ('יחזקאל יחזק', 'ezekiel'), ('הושע', 'hosea'), ('יואל', 'joel'), ('עמוס', 'amos'), ('עובדיה', 'obadiah'), ('יונה', 'jonah'), ('מיכה', 'micah'), ('נחום', 'nahum'), ('חבקוק', 'habakkuk'), ('צפניה צפני', 'zephaniah'), ('חגי', 'haggai'), ('זכריה זכרי', 'zechariah'), ('מלאכי', 'malachi'),
                   ('תהלים תהילים תהלי', 'psalms'), ('משלי', 'proverbs'), ('איוב', 'job'), ('שה״ש שיר_השירים', 'song-of-songs'), ('רות', 'ruth'), ('איכה', 'lamentations'), ('קהלת', 'ecclesiastes'), ('אסתר', 'esther'), ('דניאל', 'daniel'), ('עזרא', 'ezra'), ('נחמיה נחמי', 'nehemiah'), ('דה״א', 'i-chronicles'), ('דה״ב', 'ii-chronicles')):
    for n in names.split(): B[n.replace('_', ' ')] = 'tanakh-' + wid
CITE = re.compile(r'[(\[]([^()\[\]]{2,40})[)\]]')
FIN = str.maketrans('ךםןףץ', 'כמנפצ')
def bare(w):                      # a word without vowels, vav and yod, so full and short spelling agree; holy names alike
    w = re.sub(r'[^א-ת]', '', live.strip(w)).translate(FIN); w = re.sub('^אלקי', 'אלהי', w); return re.sub('[וי]', '', w) or w
def parse(c, st):
    """-> candidates [(work, chapter, verse)] ; st = last reference"""
    t = re.sub(r'[.,]', ' ', c).split(); book = None
    if not t: return []
    two = ' '.join(t[:2])
    if two in B: book, t = B[two], t[2:]
    elif t[0].rstrip('׳') in B: book, t = B[t[0].rstrip('׳')], t[1:]
    elif t[0] == 'שם': book, t = st[0], t[1:]
    else: return []
    if not book or len(t) > 3 or any(x != 'שם' and not re.fullmatch(r'[א-ת]{1,3}|[א-ת]׳|[א-ת]{1,3}״[א-ת]', x) for x in t): return []
    own = st if st[0] == book else (book,) + st[3].get(book, (None, None))              # (דברים שם) = the last place in that sefer
    st = own
    if not t: return [(book, st[1], st[2])] if st[1] else []
    v = [None if x == 'שם' else num(re.sub('[״׳]', '', x)) for x in t]
    if len(v) >= 2: ch = st[1] if v[0] is None else v[0]; return [(book, ch, st[2] if x is None else x) for x in v[1:]]
    if v[0] is None: return [(book, st[1], st[2])]
    return [(book, st[1], v[0]), (book, v[0], st[2])]
LOOK = {'ב': 'כ', 'כ': 'בנ', 'נ': 'גכ', 'ג': 'נ', 'ה': 'חת', 'ח': 'הת', 'ו': 'זי', 'ז': 'ו', 'ד': 'ר', 'ר': 'ד', 'ט': 'מ', 'מ': 'ט', 'י': 'ו', 'ל': '', 'ע': 'צ', 'צ': 'ע', 'ס': 'ם', 'ת': 'חה'}
def lookalikes(c):
    """the same reference with one letter exchanged for one that looks like it in print"""
    m = re.search(r'\s\S', c); a = m.start() if m else 0
    return [(c[:i] + r + c[i + 1:]) for i in range(a, len(c)) for r in LOOK.get(c[i], '') if 'שם' not in c[max(0, i - 1):i + 2]]
def find(text, st, T):
    """T[(work, chapter)] = list of verses (Hebrew). Returns the good ones and the ones that could not be confirmed."""
    W = [(m.start(), m.end(), m.group()) for m in re.finditer(r'\S+', re.sub(r'<[^>]*>', lambda m: ' ' * len(m.group()), text))]; good, bad = [], []; last = 0; st = st if len(st) == 4 else tuple(st) + ({},)
    keep = lambda c, st: (c[0], c[1], c[2], {**st[3], c[0]: (c[1], c[2])})
    for m in CITE.finditer(text):
        C = [c for c in parse(m[1], st) if c[1] and c[2]]
        if not C: continue
        i1 = next((i for i, w in enumerate(W) if w[1] > m.start()), len(W)); before = [(i, bare(W[i][2])) for i in range(max(last, i1 - 30), i1)]
        def score(c):
            V = T.get((c[0], str(c[1])));
            if not V or c[2] > len(V): return (0, 0, 0)
            vs = {bare(w) for w in live.strip(V[c[2] - 1]).split()} - {''}; best = (0, 0, 0); run = []; miss = 0
            for i, w in reversed(before):
                if w in vs: run.append(i); miss = 0
                elif w: miss += 1
                if miss > (1 if run else 6): break
            return (len(run), min(run), max(run)) if run else best
        R = sorted(((score(c), c) for c in C), key=lambda x: -x[0][0]); (n, a, b), c = R[0]
        if n >= 2: good.append({'ws': a, 'we': b, 'work': c[0], 'sec': str(c[1]), 'idx': c[2], 'words': n, 'cite': m[1]}); st = keep(c, st)
        else:
            alt = sorted(((score(c), c, v) for v in lookalikes(m[1]) for c in parse(v, st) if c[1] and c[2]), key=lambda x: -x[0][0]); fix = alt[0] if alt and alt[0][0][0] >= 3 else None
            if fix: (n, a, b), c, v = fix; good.append({'ws': a, 'we': b, 'work': c[0], 'sec': str(c[1]), 'idx': c[2], 'words': n, 'cite': m[1], 'read_as': v})
            else: c = C[0]
            bad.append((m[1], ' '.join(w for _, _, w in W[max(0, i1 - 8):i1]), fix and fix[2])); st = keep(c, st)
        last = next((i for i, w in enumerate(W) if w[1] >= m.end()), len(W)) + 1
    return good, bad, st
