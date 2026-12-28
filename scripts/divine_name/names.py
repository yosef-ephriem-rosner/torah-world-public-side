"""Letter-level rewriting of holy names (all letters written as code points, so no holy name appears literally in this file).
Rules (see convert_move.py for how files are moved first):
  four-letter name  -> DALET + trope + geresh          (any vowels; prefix letters kept)
  God-name family   -> HE becomes KUF                   (word starts, after up to 3 prefix letters, with ALEF LAMED HE YOD ... or ALEF LAMED VAV HE ...)
  short God-name    -> ALEF becomes KUF                 (pointed text only: ALEF with tsere, then LAMED; not after a bare HE prefix: ambiguous)
  hosts-name        -> ALEF becomes KUF                 (only after another holy name; elsewhere it is the ordinary word)
  two-letter name   -> YOD becomes KUF                  (pointed text only: YOD with qamats, HE with mappiq, a word by itself or after a prefix)
  Almighty-name     -> DALET becomes KUF                (pointed text: SHIN with shin-dot, DALET, YOD;
                       without vowels only right after the short name or after "name" / "the name", and not before a place ("fields of ..."):
                       elsewhere the same letters are ordinary words; the short name before it is changed as well)
  Adnus             -> the word "adnut" (owner, 25.12.2026; vowels go, trope and prefix stay). Pointed text: only with qamats under the NUN
                       (hiriq, patah: "my master(s)", ordinary). Without vowels: only right before the four-letter name or right after
                       "name" / "the name"; elsewhere it can be "my master" or "sockets of" and stays for a person.
Everything else (every other letter, vowel, trope, tag) is kept. Tags inside words are skipped when matching."""
import re
L = lambda *c: ''.join(chr(x) for x in c)
ALEF, LAMED, HE, YOD, VAV, DALET, KUF, SHIN = 0x5d0, 0x5dc, 0x5d4, 0x5d9, 0x5d5, 0x5d3, 0x5e7, 0x5e9
MARKS = '\u0591-\u05bd\u05bf-\u05c7'            # points and trope, not maqaf
M = '[' + MARKS + ']*'
FOUR = re.compile(L(YOD) + M + L(HE) + M + L(VAV) + M + L(HE) + M)
TROPE = re.compile('[\u0591-\u05af]')
TAG = re.compile(r'<[^>]*>')
TOK = re.compile('[\u05d0-\u05ea' + MARKS + ']+')
PRE = set(L(0x5d5, 0x5d1, 0x5d4, 0x5db, 0x5dc, 0x5de, 0x5e9))
HOLAM, PATACH = '\u05b9', '\u05b7'
TSERE, SHIN_DOT, SEGOL_LIKE = '\u05b5', '\u05c1', '\u05b6'
ALLOWED = {(chr(HE), chr(KUF)), (chr(ALEF), chr(KUF)), (chr(DALET), chr(KUF)), (chr(YOD), chr(KUF))}
HOSTS = L(0x5e6, 0x5d1, ALEF, VAV, 0x5ea)
BEFORE = re.compile('(?:^|[^\u05d0-\u05ea])(?:[' + L(0x5d5, 0x5d1, 0x5db, 0x5dc, 0x5de, 0x5e9) + ']{0,2}(?:[' + L(DALET, HE, KUF) + '][\'\u05f3\u2019]|' + L(YOD) + '["\u05f4\']{0,2}' + L(YOD) + '|' + L(HE, SHIN, 0x5de) + ')|[' + L(HE, 0x5d5, 0x5d1, 0x5db, 0x5dc, 0x5de, 0x5e9) + ']{0,2}' + L(ALEF, LAMED) + L(VAV) + '?' + L(KUF, YOD) + '(?:' + L(0x5dd) + '|' + L(0x5e0, VAV) + ')?)[\\s\u05be,]*$')

ALMIGHTY = L(SHIN, DALET, YOD)
SHEM = {p + L(SHIN, 0x5dd) for p in ('', chr(HE), chr(0x5d1))}
SHORT = {p + a + chr(LAMED) for p in ('', chr(VAV), chr(0x5d1), chr(0x5db), chr(0x5de), chr(0x5dc), chr(SHIN), chr(HE), L(VAV, 0x5d1), chr(DALET)) for a in (chr(ALEF), chr(KUF))}
FIELDS = {L(0x5de, 0x5d5, 0x5d0, 0x5d1), L(0x5d0, 0x5e8, 0x5dd), L(0x5d9, 0x5e2, 0x5e8), L(0x5d0, 0x5d7, 0x5e8), L(0x5d0, 0x5d7, 0x5e8, 0x5d9, 0x5dd), L(0x5e6, 0x5d5, 0x5e4, 0x5d9, 0x5dd)}   # Moab, Aram, forest, another, others, Tzofim
VOWEL = re.compile('[\u05b0-\u05bb\u05c1\u05c2\u05c7]')
BARE = lambda w: re.sub('[' + MARKS + ']', '', w)

ASKS = re.compile(L(SHIN) + M + r'\(' + L(VAV) + M + r'\)$')

NUN, TAV = 0x5e0, 0x5ea
ADN = L(ALEF, DALET, NUN, YOD); ADNUT = L(ALEF, DALET, NUN, VAV, TAV)
_T = '(?:<[^>]*>)*'
ADNUS = re.compile('(?<![\u05d0-\u05ea])((?:[' + ''.join(sorted(PRE | {chr(DALET)})) + ']' + M + '){0,3})' + chr(ALEF) + '(' + M + ')' + chr(DALET) + '(' + M + ')(' + chr(VAV) + M + ')?' + chr(NUN) + '(' + M + ')' + chr(YOD) + '(' + M + ')(?![\u05d0-\u05ea]|[\'\u05f3"\u05f4][\u05d0-\u05ea])')
def adnus(s):
    n = [0]
    def f(m):
        nun = m.group(5); pts = ''.join(g or '' for g in m.groups()[1:])
        if m.group(4) and not VOWEL.search(nun): return m.group(0)
        if VOWEL.search(pts) or '\u05b9' in pts:
            if not re.search('[\u05b8\u05c7]', nun): return m.group(0)
        else:
            after = TAG.sub('', s[m.end():m.end() + 60]); before = re.sub('[' + MARKS + ']', '', TAG.sub('', s[max(0, m.start() - 60):m.start()]))
            if not (re.match('[ \u05be]' + chr(DALET) + "[\u0591-\u05af]*'", after) or re.match('[ \u05be]' + FOUR.pattern, after) or re.search('(?:^|[^\u05d0-\u05ea])[' + L(HE, 0x5d1) + ']?' + L(SHIN, 0x5dd) + ' $', before)): return m.group(0)
        n[0] += 1
        return m.group(1) + ADNUT + ''.join(TROPE.findall(pts))
    return ADNUS.sub(f, s), n[0]

ASKS = re.compile(L(SHIN) + M + r'\(' + L(VAV) + M + r'\)$')

def four(s): return FOUR.sub(lambda m: chr(DALET) + ''.join(TROPE.findall(m.group(0))) + "'", s)

def rewrite(s):
    """-> (new string, {'four':n,'god':n,'short':n,'almighty':n})"""
    cnt = {'four': len(FOUR.findall(s)), 'god': 0, 'short': 0, 'almighty': 0, 'hosts': 0, 'yah': 0, 'adnus': 0}
    s = four(s); s, cnt['adnus'] = adnus(s)
    plain, pos = [], []
    i = 0
    for m in re.finditer(r'<[^>]*>|.', s, re.S):
        if m.group(0)[0] == '<' and len(m.group(0)) > 1: continue
        plain.append(m.group(0)); pos.append(m.start())
    plain = ''.join(plain); out = list(s)
    toks = list(TOK.finditer(plain))
    for i, t in enumerate(toks):   # the Almighty-name in text without vowels
        if t.group(0) != ALMIGHTY or not i: continue
        w = toks[i - 1]; gap = plain[w.end():t.start()]; b = BARE(w.group(0)); nx = BARE(toks[i + 1].group(0)) if i + 1 < len(toks) else ''
        if len(gap) > 3 or re.search(r'[.,:;()\[\]]', gap) or nx in FIELDS or not (b in SHORT or b in SHEM): continue
        out[pos[t.start() + 1]] = chr(KUF); cnt['almighty'] += 1
        if b in SHORT and b[-2] == chr(ALEF) and not VOWEL.search(w.group(0)): out[pos[w.start() + w.group(0).rindex(chr(ALEF))]] = chr(KUF); cnt['short'] += 1
    for t in toks:
        tok = t.group(0); letters = []   # (letter, marks, index in plain)
        for k, ch in enumerate(tok):
            if '\u05d0' <= ch <= '\u05ea': letters.append([ch, '', t.start() + k])
            elif letters: letters[-1][1] += ch
        sk = ''.join(x[0] for x in letters)
        if sk == HOSTS and BEFORE.search(re.sub('[\u0591-\u05bd\u05bf-\u05c7]', '', ''.join(out[q] for q in pos[max(0, t.start() - 40):t.start()]))):
            out[pos[letters[2][2]]] = chr(KUF); cnt['hosts'] += 1; continue
        if ASKS.search(plain[max(0, t.start() - 12):t.start()]): continue   # "asks" with its vav in brackets
        for p in range(0, min(4, len(sk) + 1)):
            if p and sk[p - 1] not in PRE: break
            core = sk[p:]
            if core[:4] == L(ALEF, LAMED, HE, YOD) and len(core) >= 4: out[pos[letters[p + 2][2]]] = chr(KUF); cnt['god'] += 1; break
            if core[:4] == L(ALEF, LAMED, VAV, HE): out[pos[letters[p + 3][2]]] = chr(KUF); cnt['god'] += 1; break
            if p > 1 and sk[p - 1] == chr(VAV) and re.search('[' + HOLAM + '\u05bc]', letters[p - 1][1] + letters[p - 2][1].replace('\u05bc', '')): continue   # a vav with holam belongs to the word ("asks"), it is no prefix
            if p > 1 and sk[p - 1] == chr(VAV) and core == L(ALEF, LAMED) and not VOWEL.search(letters[p - 1][1]): continue   # a vav without a vowel after another letter is part of the word too (Shmuel, Lemuel, Shevuel printed without the dot in the vav)
            if core == L(YOD, HE) and re.search('[\u05b8\u05c7]', letters[p][1]) and '\u05bc' in letters[p + 1][1]: out[pos[letters[p][2]]] = chr(KUF); cnt['yah'] += 1; break
            if core == L(ALEF, LAMED) and TSERE in letters[p][1] and not re.search('[\u05b0-\u05bb\u05c7]', letters[p + 1][1]) and L(HE) not in sk[:p]:
                out[pos[letters[p][2]]] = chr(KUF); cnt['short'] += 1; break
            if core == L(SHIN, DALET, YOD) and SHIN_DOT in letters[p][1] and PATACH in letters[p][1] and re.search('[\u05b7\u05b8]', letters[p + 1][1]):   # other vowels: ordinary words ("throws")
                out[pos[letters[p + 1][2]]] = chr(KUF); cnt['almighty'] += 1; break
    return ''.join(out), cnt

def walk(x, c):
    if isinstance(x, str):
        y, k = rewrite(x)
        for n in c: c[n] += k[n]
        return y
    if isinstance(x, list): return [walk(i, c) for i in x]
    if isinstance(x, dict): return {k: walk(v, c) for k, v in x.items()}
    return x
NEW = lambda: {'four': 0, 'god': 0, 'short': 0, 'almighty': 0, 'hosts': 0, 'yah': 0, 'adnus': 0}

def verify(old, new):
    """same whitespace tokens; differing tokens differ only by allowed letter swaps or by the four-letter rewrite"""
    a, b = re.findall(r'\S+', old), re.findall(r'\S+', new)
    if len(a) != len(b): return False
    for x, y in zip(a, b):
        if x == y: continue
        if FOUR.search(x): continue
        if ADNUT in y and ADNUT not in x: x, y = BARE(ADNUS.sub(lambda m: m.group(1) + ADNUT, x)), BARE(y)
        if len(x) != len(y) or any(p != q and (p, q) not in ALLOWED for p, q in zip(x, y)): return False
    return True
