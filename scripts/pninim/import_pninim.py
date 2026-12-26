#!/usr/bin/env python3
"""Prepare the proofread seforim of Pninim (https://pninim.org) as section files. Writes files only; nothing is uploaded.

  git clone --depth 1 https://gitlab.com/pninim.org/pninim.git
  python3 scripts/pninim/import_pninim.py --src pninim --out out [--set new|overlap|hold]

License: GNU Free Documentation License 1.3 with Invariant Sections. It asks for: the license notice, the cover texts, the two invariant sections, a copy of the
license, and a statement of changes. All of that stands in the last section (`pninim`) of every book; the copy of the license is public/licenses/gfdl-1.3.txt.
Section ids: the daf (`49b`), perek or siman of the base sefer; `at` = verse or se'if of each comment. Other books: running numbers in the order of the book's own index.
The editor's marks are kept in the usual form: words he would take out stand in ( ), words he adds in [ ]."""
import argparse, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'gaps'))
from import_gaps import Out, SITE, TR, G, cut, gem, getj, letters, tidy  # noqa: E402
TR = {**TR, 'ערכין': 'arakhin', 'תמיד': 'tamid'}
LIC, SRC = 'GNU FDL 1.3', 'https://gitlab.com/pninim.org/pninim'
T, B, M = 'תלמוד/בבלי/מפרשים/', 'תנך/נביאים/מפרשים/', 'תנך/תורה/מפרשים/'
# (folder, kind, id, title, Hebrew title, category, group, author, set, section word)
BOOKS = []
def add(*a, set_='new', sw=('חלק', 'Part')): BOOKS.append((*a, set_, sw))
def shas(folder, slug_, en, he, author, set_='new'):
    add(folder, 'shas', 'bavli-' + slug_ + '-on-', en + ' on ', he + ' על ', 'Talmud', 'Commentaries', author, set_=set_, sw=('דף', 'Daf'))
Z = T + 'אסיפת_זקנים/'
shas([T + 'יד_דוד/א', T + 'יד_דוד/ב'], 'yad-david', 'Yad David', 'יד דוד', 'Yosef David Sinzheim')
for w, s, en, he, au in [('ברכת_הזבח', 'birkat-hazevach', 'Birkat HaZevach', 'ברכת הזבח', 'Aharon Shmuel Kaidanover'), ('צאן_קדשים', 'tzon-kodashim', 'Tzon Kodashim', 'צאן קדשים', 'Avraham Chaim Schor'), ('חק_נתן', 'chok-natan', 'Chok Natan', 'חק נתן', 'Natan Neta ben Mendel'), ('פנים_מאירות', 'panim-meirot', 'Panim Meirot', 'פנים מאירות', 'Meir Eisenstadt'), ('מים_קדושים', 'mayim-kedoshim', 'Mayim Kedoshim', 'מים קדושים', None), ('חידושי_הרשבא', 'chidushei-harashba-asifat-zekenim', 'Chidushei HaRashba (Asifat Zekenim)', 'חידושי הרשב"א (אסיפת זקנים)', None)]:
    shas([Z + 'חלק_א_זבחים/' + w + '=זבחים', Z + 'חלק_ב_מנחות/' + w + '=מנחות', Z + 'חלק_ג/' + w], s, en, he, au)
shas([T + 'זכר_יהוסף/' + x for x in 'אבגד'], 'zecher-yehosef', 'Zecher Yehosef', 'זכר יהוסף', 'Yosef Zechariah Stern', 'overlap')
for f, sl, en, he in [('יהושע', 'joshua', 'Joshua', 'יהושע'), ('שופטים', 'judges', 'Judges', 'שופטים'), ('שמואל/א', 'i-samuel', 'I Samuel', 'שמואל א'), ('שמואל/ב', 'ii-samuel', 'II Samuel', 'שמואל ב'), ('מלכים/א', 'i-kings', 'I Kings', 'מלכים א'), ('מלכים/ב', 'ii-kings', 'II Kings', 'מלכים ב')]:
    add(B + 'כלי_יקר/' + f, 'num', 'tanakh-kli-yakar-laniado-on-' + sl, 'Kli Yakar (Laniado) on ' + en, 'כלי יקר (לאנייאדו) על ' + he, 'Tanakh', 'Mefarshim', 'Shmuel Laniado', sw=('פרק', 'Chapter'))
add(B + 'כלי_פז/ישעיה', 'num', 'tanakh-kli-paz-on-isaiah', 'Kli Paz on Isaiah', 'כלי פז על ישעיה', 'Tanakh', 'Mefarshim', 'Shmuel Laniado', sw=('פרק', 'Chapter'))
V = 'הלכה/שולחן_ערוך/מפרשים/'
for f, sl, en, he in [('חלק_א', 'orach-chayim', 'Orach Chayim', 'אורח חיים'), ('חלק_ב', 'yoreh-de-ah', "Yoreh De'ah", 'יורה דעה')]:
    add(V + 'ברכי_יוסף/' + f, 'num', 'halakhah-birkei-yosef-on-shulchan-arukh-' + sl, 'Birkei Yosef on Shulchan Arukh, ' + en, 'ברכי יוסף על שולחן ערוך, ' + he, 'Halakhah', 'Shulchan Arukh Commentaries', 'Chaim Yosef David Azulai (Chida)', sw=('סימן', 'Siman'))
P = lambda d, i, en, he, c, g, au, s='new': add(d, 'plain', i, en, he, c, g, au, set_=s)
P(M + 'צידה_לדרך', 'tanakh-tzeidah-laderech-on-torah', 'Tzeidah LaDerech on Rashi', 'צידה לדרך על רש"י', 'Tanakh', 'Mefarshim', 'Yissachar Ber Eilenburg')
P(M + 'אבן_עזרא/מפרשים/צפנת_פענח', 'tanakh-tzafnat-paneach-on-ibn-ezra', "Tzafnat Pa'neach on Ibn Ezra", 'צפנת פענח על אבן עזרא', 'Tanakh', 'Mefarshim', 'Yosef Tuv Elem HaSefaradi (Bonfils)')
P(M + 'אבן_עזרא/מפרשים/עזרה_להבין', 'tanakh-ezrah-lehavin-on-ibn-ezra', 'Ezrah LeHavin on Ibn Ezra', 'עזרה להבין על אבן עזרא', 'Tanakh', 'Mefarshim', 'Yitzchak ben Moshe Yehudah')
P(V + 'ארצות_החיים', 'halakhah-artzot-hachaim', 'Artzot HaChaim on Shulchan Arukh, Orach Chayim', 'ארצות החיים על שולחן ערוך, אורח חיים', 'Halakhah', 'Shulchan Arukh Commentaries', 'Meir Leibush Weisser (Malbim)')
P('הלכה/מגדל_עוז', 'musar-migdal-oz', 'Migdal Oz', 'מגדל עוז', 'Musar', 'Acharonim', 'Yaakov Emden')
P('הלכה/דרכי_הוראה', 'halakhah-darkhei-horaah', "Darkhei Hora'ah", 'דרכי הוראה', 'Halakhah', 'Halakhah Acharonim', 'Tzvi Hirsch Chajes (Maharatz Chajes)')
P('הלכה/משנה_תורה/מפרשים/עלה_לתרופה', 'halakhah-aleh-litrufah', 'Aleh LiTrufah on Mishneh Torah, Human Dispositions 4', 'עלה לתרופה על משנה תורה, הלכות דעות פרק ד', 'Halakhah', 'Mishneh Torah Commentaries', 'Meir Leibush Weisser (Malbim)')
P('דרשות/ארצות_השלום', 'jewishthought-artzot-hashalom', 'Artzot HaShalom', 'ארצות השלום', 'Jewish Thought', 'Derashot', 'Meir Leibush Weisser (Malbim)')
P('שונות/עטרת_צבי', 'jewishthought-ateret-tzvi', 'Ateret Tzvi', 'עטרת צבי', 'Jewish Thought', 'Acharonim', 'Tzvi Hirsch Chajes (Maharatz Chajes)')
P('שונות/תורת_נביאים', 'jewishthought-torat-neviim', "Torat Nevi'im", 'תורת נביאים', 'Jewish Thought', 'Acharonim', 'Tzvi Hirsch Chajes (Maharatz Chajes)')
P('שונות/מדרש_תלפיות', 'midrash-midrash-talpiyot', 'Midrash Talpiyot', 'מדרש תלפיות', 'Midrash', 'Midrash Aggadah', 'Eliyahu HaKohen HaItamari')
P('שאלות_ותשובות/מוהרץ', 'responsa-maharatz-chajes', 'Teshuvot Maharatz Chajes', 'שו"ת מהר"ץ חיות', 'Responsa', 'Acharonim', 'Tzvi Hirsch Chajes (Maharatz Chajes)')
P('שאלות_ותשובות/משיבת_נפש', 'responsa-meshivat-nefesh', 'Teshuvot Meshivat Nefesh', 'שו"ת משיבת נפש', 'Responsa', 'Acharonim', 'Aryeh Leib Tzintz')
P('סידורים/סידור_אוצר_התפילות', 'liturgy-siddur-otzar-hatefilot', 'Siddur Otzar HaTefilot', 'סידור אוצר התפילות', 'Liturgy', 'Siddur', None)
P('קורות_חיים/מגילת_ספר', 'jewishthought-megilat-sefer', 'Megilat Sefer', 'מגילת ספר', 'Jewish Thought', 'Acharonim', 'Yaakov Emden', 'hold')

G = {**G, 'ך': 20, 'ם': 40, 'ן': 50, 'ף': 80, 'ץ': 90}
FIN = str.maketrans('ךםןףץ', 'כמנפצ')
def num(s):
    """Hebrew number; None for a word that only looks like one (gate, introduction)"""
    s = (s or '').translate(FIN); n = sum(G.get(c, 0) for c in s) if s and all(c in G for c in s) else 0
    return n if n and sorted(gem(n)) == sorted(s) else None
def inline(x):
    x = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', x); x = re.sub(r'`<[^`]*>`(\{=html\})?', '', x)
    x = re.sub(r'\{<([^<>]*)>\}', r'[\1]', x); x = re.sub(r'<(https?://[^>]*|[^<>]*@[^<>]*)>', r'\1', x); x = x.replace('<', '‹').replace('>', '›')
    x = re.sub(r'\[\^(\d+)\]:?', r'(\1)', x)
    x = re.sub(r'~([^~]*)~', r'(\1)', x); x = re.sub(r'\{([^{}]*)\}', r'[\1]', x)
    x = re.sub(r'\*([^*]+)\*', r'<b>\1</b>', x).replace('*', ''); x = re.sub(r'(?<![\w])_([^_]+)_(?![\w])', r'\1', x)
    x = re.sub(r'(?<![\w/:.])/([^/\n]+)/(?![\w/])', r'\1', x)
    x = x.replace('{', '[').replace('}', ']').translate({ord(c): None for c in '\\`~$%\u200f\u200e'})
    if x.count('<b>') != x.count('</b>') or re.search('<b>[^<]*<b>', x): x = re.sub('</?b>', '', x)
    return re.sub(r'\s+', ' ', x).strip()
def parse(path):
    """-> [(level, heading) or (0, paragraph)]"""
    out, cur = [], []
    def flush():
        if cur:
            t = inline(' '.join(cur)); cur.clear()
            if letters(t): out.append((0, t))
    for l in open(path, encoding='utf-8', errors='replace').read().replace('\ufeff', '').split('\n'):
        if l.startswith('version https://git-lfs'): return []
        if re.fullmatch(r'\s*~%+ [^~]*~\s*', l): continue                 # a heading of the print that the editor crossed out
        l = re.sub(r'^\s*\{(%+ [^{}]*)\}\s*$', r'\1', l)
        m = re.match(r'(%+) (.*)', l)
        if m: flush(); out.append((len(m.group(1)), inline(m.group(2))))
        elif not l.strip(): flush()
        elif re.fullmatch(r'[|+\-=: ]+', l): continue
        else:
            if l.startswith('[^') : flush()
            cur.append(l.replace('|', ' '))
    flush(); return out
def notice(root):
    """the book's own rights text, 'Pninim project' and dedications, word for word"""
    keep, on, out = ('זכויות יוצרים', 'פרויקט פנינים', 'הקדשות'), False, []
    for lv, t in parse(os.path.join(root, 'index')):
        if lv: on = any(k in t for k in keep); t = f'<b>{t}</b>'
        if on: out.append(t)
    assert any('GNU' in x for x in out), root
    return ['<b>באדיבות פנינים - הספרייה החופשית pninim.org</b>', *out,
            'Changes made for this site (GNU FDL, section 4): the holy names are written in changed form; the text is divided into sections of the base sefer; words the Pninim editor would take out stand in ( ), words the editor adds in [ ]; pictures are left out. Source: ' + SRC + ' . Copy of the license: /licenses/gfdl-1.3.txt']
def rootof(src, d):
    while not os.path.exists(os.path.join(src, d, 'index')): d = os.path.dirname(d); assert d
    return os.path.join(src, d)
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--src', required=True); ap.add_argument('--out', required=True); ap.add_argument('--set', default='new', choices=['new', 'overlap', 'hold']); a = ap.parse_args()
    o = Out(a.out, 'pninim', {b['id']: b for b in getj(SITE + 'catalog')['books']}); base = dict(version='Pninim, proofread text (GNU FDL 1.3)', license=LIC, source=SRC)
    def book(bid, title, he, cat, group, author, sw, secs, root):
        assert bid not in o.live, bid
        secs.append(dict(id='pninim', label='פנינים · רישיון', segs=notice(root), **base)); o.book(bid, title, he, cat, group, 9450, sw, secs, 'Text of Pninim (https://pninim.org), GNU Free Documentation License 1.3; notice, invariant sections and list of changes in the last section of the book.', author, extra=dict(title=title))
    def put(secs, sid, label, ps):
        ps = [(n, q) for n, t in ps for q in tidy(t)]
        for i, part in enumerate(cut(ps)):
            s = dict(id=sid if not i else f'{sid}-{i + 1}', label=(f'{label or sid} ({i + 1})' if i else label), segs=[x[1] for x in part], **base)
            if any(x[0] for x in part): s['at'] = [x[0] or 0 for x in part]
            secs.append(s)
    for d, kind, bid, title, he, cat, group, author, set_, sw in BOOKS:
        if set_ != a.set: continue
        if kind == 'shas':
            by = {}
            for x in d:
                f, _, only = x.partition('='); p = os.path.join(a.src, f)
                if not os.path.isdir(p): continue
                for m in ([only] if only else sorted(q for q in os.listdir(p) if os.path.isdir(os.path.join(p, q)))): by.setdefault(m.replace('_', ' '), []).append(p if only else os.path.join(p, m))
            for m, ps in by.items():
                secs, seen, more = [], set(), []
                for p in ps:
                    other = [f for f in os.listdir(p) if num(f) is None and '.' not in f]
                    more += [os.path.join(p, f) for f in sorted(other)]            # the author's notes on the Rambam: after the dapim
                    for f in sorted((f for f in os.listdir(p) if num(f)), key=num):
                        side, pages = 'a', {}
                        for lv, t in parse(os.path.join(p, f)):
                            if lv: side = {'א': 'a', 'ב': 'b'}.get(t.strip('[]() .:'), side) if lv >= 3 else side
                            else: pages.setdefault(side, []).append((None, t))
                        for q in 'ab':
                            if q in pages: assert (sid := f'{num(f)}{q}') not in seen, (m, sid); seen.add(sid); put(secs, sid, None, pages[q])
                for i, f in enumerate(more, 1): put(secs, f'x{i}', os.path.basename(f).replace('_', ' '), [(None, f'<b>{t}</b>' if lv else t) for lv, t in parse(f)])
                if secs: book(bid + TR[m], title + TR[m].replace('-', ' ').title(), he + m, cat, group, author, sw, secs, rootof(a.src, os.path.relpath(ps[0], a.src)))
        elif kind == 'num':
            p, secs = os.path.join(a.src, d), []; key = lambda f: num(f.replace('סימן_', '').replace('פרק_', ''))
            bad = [f for f in os.listdir(p) if not key(f) and '.' not in f]
            for f in sorted((f for f in os.listdir(p) if key(f)), key=key):
                at, ps, top = None, [], True
                for lv, t in parse(os.path.join(p, f)):
                    if lv:
                        n = num(re.sub(r'[\[\]() .:׳\'"״]', '', t.replace('סעיף', '')))
                        if n and lv >= 2 and not (lv == 2 and n == key(f) and not ps): at = n
                        elif not n and letters(t) and not (t.startswith('סימן') and not ps): at = None; ps.append((None, f'<b>{t}</b>'))
                    else: ps.append((at, t))
                n, k = str(key(f)), 2
                while n in {s['id'] for s in secs}: n = f'{key(f)}.{k}'; k += 1; print('  same number twice:', d, f)
                if ps: put(secs, n, None if k == 2 else f.replace('_', ' '), ps)
            for i, f in enumerate(sorted(bad), 1): put(secs, f'x{i}', f.replace('_', ' '), [(None, f'<b>{t}</b>' if lv else t) for lv, t in parse(os.path.join(p, f))])      # introductions
            book(bid, title, he, cat, group, author, sw, secs, rootof(a.src, d))
        else:
            root, secs, seen = os.path.join(a.src, d), [], set(); names_ = [m.group(1).strip() for m in re.finditer(r'^\+<([^%>][^>]*)>', open(os.path.join(root, 'index'), encoding='utf-8').read(), re.M)]
            files = {os.path.relpath(os.path.join(r, f), root) for r, _, F in os.walk(root) for f in F if '.' not in f and f != 'index'}; norm = lambda s: re.sub(r'[\u200e\u200f]', '', s); real = {norm(f): f for f in files}; missing = [f for f in names_ if norm(f) not in real]
            if missing or len(set(map(norm, names_))) != len(files): print('  index and files differ:', d, len(names_), len(files), missing[:3], sorted(set(real) - set(map(norm, names_)))[:5])
            for f in names_ + sorted(set(real) - set(map(norm, names_))):
                f = norm(f)
                if f in seen or f not in real: continue
                seen.add(f); at, ps = None, []; verses = '/תורה/מפרשים/צידה' in root.replace(os.sep, '/')
                for lv, t in parse(os.path.join(root, real[f])):
                    n = num(re.sub(r'[\[\]() .:׳\'"״]', '', t)) if lv else None
                    if lv and verses and lv == 3 and n: at = n
                    elif lv: ps.append((None, f'<b>{t}</b>')) if letters(t) else None
                    else: ps.append((at if verses else None, t))
                if sum(len(letters(t)) for _, t in ps) > 8: put(secs, '%04d' % (len(secs) + 1), ' · '.join(x.replace('_', ' ') for x in f.split('/')), ps)
            fix = [s['id'] for s in secs]; assert len(fix) == len(set(fix)); book(bid, title, he, cat, group, author, sw, secs, root)
    o.close()
if __name__ == '__main__': main()
