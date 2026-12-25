#!/usr/bin/env python3
"""Prepare seforim that the site lacks, or holds only in part, from texts with a clear free license. Writes files only; nothing is uploaded.

  python3 scripts/gaps/import_gaps.py tur       --out out   Tur and its mefarshim: all four parts (Sefaria export, Public Domain, Vilna 1923)
  python3 scripts/gaps/import_gaps.py reference --out out   Sefer HeArukh, Machberet Menachem, Shem HaGedolim, Devash LeFi (Sefaria export, Public Domain)
  python3 scripts/gaps/import_gaps.py guraryeh  --out hold  Gur Aryeh: marked Public Domain, but typed from a 1989-95 edition, so keep it apart until the owner decides
  python3 scripts/gaps/import_gaps.py hameshiv  --out hold --src <checkout of github.com/Otzaria/otzaria-library, folder hameshivToOtzaria>   (license of each book to be settled first: docs/gaps/REPORT.md)
  python3 scripts/gaps/import_gaps.py wikisource --out out --src <hewikisource-latest-pages-articles.xml.bz2>
Book files hold the WHOLE book (old + new sections), because upload_pack.py replaces a book's index. Section ids already on the site never change.
Each run writes <out>/report-<mode>.json: sections added, license, source, holy names left (must be 0), and live sections compared."""
import argparse, bz2, collections, datetime, json, os, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (ROOT, os.path.join(ROOT, 'divine_name'), os.path.join(ROOT, 'wikisource')): sys.path.insert(0, p)
import names  # noqa: E402
from import_export import BOOKS_URL, clean, flat, norm_license, slug  # noqa: E402
SITE = 'https://torah-world.yosefrosner39.workers.dev/api/'
def getj(u):
    for i in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'TorahWorldBot/1.0 (nonprofit)'}), timeout=180))
        except Exception:
            if i == 3: raise
def bare(s): return re.sub(r'\s+', ' ', re.sub(r'<(i|b|small|big|strong|em)>\s*</\1>', '', s)).strip()
def seg(x): return clean(' '.join(flat(x))) if isinstance(x, list) else clean(x or '')
letters = lambda s: re.sub(r'[^א-ת]', '', re.sub(r'<[^>]*>', '', s))

class Out:
    def __init__(self, out, mode, catalog): self.out, self.mode, self.live, self.books, self.rep = out, mode, catalog, [], []
    def book(self, bid, title, he, cat, group, order, sw, secs, note, author=None, extra=None):
        """secs: [{id,label,segs,version,license,source,new}]"""
        work = bid.replace('-', '/', 1); od = os.path.join(self.out, 'sections', work); os.makedirs(od, exist_ok=True); assert len({s['id'] for s in secs}) == len(secs), bid
        for s in secs:
            assert re.fullmatch(r'[0-9A-Za-z.:_-]{1,30}', s['id']), s['id']
            doc = {'schema': 1, 'work': work, 'sec': s['id'], 'book': title, 'kind': 'mishnah', 'text': {'version': s['version'], 'license': s['license'], 'source': s['source'], 'segments': [names.rewrite(x)[0] for x in s['segs']]}, 'commentary': []}
            json.dump(doc, open(os.path.join(od, s['id'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
        lic = collections.Counter(s['license'] for s in secs).most_common(1)[0][0]
        e = {'id': bid, 'title': title, 'he': names.rewrite(he)[0], 'cat': cat, 'group': group, 'order': order, 'type': 'mishnah', 'secs': [s['id'] for s in secs], 'secWord': sw[0], 'secWordEn': sw[1], 'commentaries': 0, 'base_license': lic, 'generated': now}
        lab = {s['id']: names.rewrite(s['label'])[0] for s in secs if s.get('label')}
        if lab: e['secLabels'] = lab
        if author: e['author'] = author
        os.makedirs(os.path.join(self.out, 'manifest'), exist_ok=True)
        json.dump({'id': bid, 'work': work, 'family': 'gaps-' + self.mode, 'book': title, 'catalog_entry': e, 'sections': len(secs), 'base': {k: secs[-1][k] for k in ('version', 'license', 'source')}, 'commentaries': [], 'skipped': [], 'generated': now, 'note': note}, open(os.path.join(self.out, 'manifest', bid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        self.books.append(e); new = sum(1 for s in secs if s.get('new', True))
        self.rep.append(dict(id=bid, he=he, sections=len(secs), added=new, on_site=len(self.live.get(bid, {}).get('secs', [])), words=sum(len(re.sub(r'<[^>]*>', ' ', x).split()) for s in secs for x in s['segs']), licenses=dict(collections.Counter(s['license'] for s in secs)), source=sorted({s['source'] or '' for s in secs})[:3], **(extra or {})))
        print(f"{bid}: {len(secs)} sections, {new} new", flush=True)
    def close(self):
        os.makedirs(os.path.join(self.out, 'catalog'), exist_ok=True)
        json.dump({'schema': 1, 'books': self.books}, open(os.path.join(self.out, 'catalog', f'gaps-{self.mode}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        left = names.NEW(); n = 0
        for b in self.books:
            d = os.path.join(self.out, 'sections', b['id'].replace('-', '/', 1))
            files = [os.path.join(d, s + '.json') for s in b['secs']] + [os.path.join(self.out, 'manifest', b['id'] + '.json')]
            for f in files: names.walk(json.load(open(f, encoding='utf-8')), left); n += 1
        left = sum(left.values()); json.dump({'mode': self.mode, 'files_checked': n, 'holy_names_left': left, 'books': self.rep}, open(os.path.join(self.out, f'report-{self.mode}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(len(self.books), 'books,', sum(r['added'] for r in self.rep), 'new sections, holy names left:', left); sys.exit(1 if left else 0)

# ---------- Sefaria export ----------
class Sefaria:
    def __init__(self):
        self.by = collections.defaultdict(list)
        for b in getj(BOOKS_URL)['books']:
            if b['language'] == 'Hebrew' and b['versionTitle'] != 'merged': self.by[b['title']].append(b)
    def versions(self, title):
        """allowed versions only, each with its license read from the version file itself"""
        with ThreadPoolExecutor(4) as ex: D = list(ex.map(lambda b: getj(b['json_url']), self.by[title]))
        out = []
        for d in D:
            lic = norm_license(d.get('license'))[0]
            if lic: out.append(dict(version=d['versionTitle'], license=lic, source=d.get('versionSource'), text=d['text'], he=d.get('heTitle')))
        return out

PARTS = [('oc', 'Orach Chayim', 'אורח חיים'), ('yd', "Yoreh De'ah", 'יורה דעה'), ('eh', 'Even HaEzer', 'אבן העזר'), ('cm', 'Choshen Mishpat', 'חושן משפט')]
TUR = {'Tur, Orach Chayim': 0, "Tur, Yoreh De'ah": 1, 'Tur, Even HaEzer': 2, 'Tur, Choshen Mishpat': 3}
def key_of(label, single):
    """catalog label -> (part code or None, siman number, 0 = introduction)"""
    l = label.strip(); part = single
    for c, en, he in PARTS:
        for n in (en, he):
            if l.startswith(n): part, l = c, l[len(n):].strip()
    return (part, int(l)) if l.isdigit() else (part, 0) if re.search('intro|הקדמה', l, re.I) else None
def tur(o, a):
    S = Sefaria()
    def node(v, en, intro=False):
        t = v['text']; x = t.get(en) if isinstance(t, dict) else None
        if isinstance(x, dict): return x.get('Introduction' if intro else '') or []
        return [] if intro else (x or [])
    def build(bid, vs, codes, single):
        # 'OnYourWay' is left out: its own site shows no license, although Sefaria marks it Public Domain
        vs = sorted((v for v in vs if re.search('1923|1861', v['version'])), key=lambda v: '1923' not in v['version'])
        old = o.live[bid]; ids = {}
        for s in old['secs']:
            k = key_of(str((old.get('secLabels') or {}).get(s, s)), single); assert k and k not in ids, (bid, s); ids[k] = s
        secs, tested, same, bad = [], 0, 0, []; pick = {}
        for c, en, he in [p for p in PARTS if p[0] in codes]:
            for n in range(0, 698):
                got = None
                for v in vs:                                           # versions in order: Vilna 1923, then Warsaw 1861; the next one only when the siman is missing
                    if n == 0: raw = node(v, en, True)
                    else: arr = node(v, en); raw = arr[n - 1] if n <= len(arr) else []
                    segs = [seg(x) for x in (raw if isinstance(raw, list) else [raw])]
                    if got is None and sum(len(letters(x)) for x in segs) >= 2: got = (v, segs)
                k = (c, n)
                if got: pick[k] = got
        # sections that are on the site keep their id and their own text; only missing ones are added
        live = {}
        def rd(k):
            d = getj(SITE + 'section?work=' + bid + '&sec=' + urllib.parse.quote(ids[k])); return k, [s['he'] for s in d['segments']], d['sources']['text']
        with ThreadPoolExecutor(4) as ex:
            for k, t, src in ex.map(rd, ids): live[k] = (t, src)
        keys = sorted(set(ids) | set(pick), key=lambda k: (-1 if k[0] is None else [p[0] for p in PARTS].index(k[0]), k[1]))
        for k in keys:
            c, n = k; p = next((p for p in PARTS if p[0] == c), None); lab = (p[1] + ' ' if p and not single else '') + (str(n) if n else 'Introduction')
            if k in live:
                t, src = live[k]; secs.append(dict(id=ids[k], label=(old.get('secLabels') or {}).get(ids[k]) or lab, segs=t, version=src['version'], license=src['license'], source=src['source'], new=False))
            else:
                v, segs = pick[k]; segs = [bare(x) for x in segs]
                secs.append(dict(id=f'{c}{n}', label=lab, segs=[x for x in segs if letters(x)], version=v['version'], license=v['license'], source=v['source'], new=True))
        have = collections.Counter(k[0] for k in keys if k[1]); added = collections.Counter(k[0] for k in keys if k[1] and k not in live)
        o.book(bid, old['title'], old['he'], old['cat'], old['group'], old['order'], ('סימן', 'Siman'), secs, 'Texts come from Sefaria (https://www.sefaria.org), Vilna 1923 print, Public Domain.', extra=dict(simanim_now=dict(have), simanim_added=dict(added)))
    T = S.versions('Tur')
    for title, i in TUR.items(): build('halakhah-tur-' + slug(PARTS[i][1]), T, [PARTS[i][0]], PARTS[i][0])
    for t in ('Beit Yosef', 'Bach', 'Darkhei Moshe', 'Drisha', 'Prisha'): build('halakhah-' + slug(t), S.versions(t), ['oc', 'yd', 'eh', 'cm'], None)

REF = {'Sefer HeArukh': ('Sefer HeArukh', 'Nathan ben Yechiel of Rome'), 'Machberet Menachem': ('Machberet Menachem', 'Menachem ben Saruk'), 'Shem HaGedolim, Maarekhet Sefarim': ('Shem HaGedolim', 'Chaim Yosef David Azulai'), 'Devash LeFi': ('Devash LeFi', 'Chaim Yosef David Azulai')}
LET = dict(zip('Alef Bet Gimel Dalet Daled He Heh Hey Vav Zayin Chet Tet Yod Yud Kaf Khaf Lamed Mem Nun Samekh Samech Ayin Pe Peh Pei Tsadi Tzadi Tsade Tzade Kof Kuf Qof Resh Reish Shin Tav Taf'.split(), 'א ב ג ד ד ה ה ה ו ז ח ט י י כ כ ל מ נ ס ס ע פ פ פ צ צ צ צ ק ק ק ר ר ש ת ת'.split()))
WORDS = {'Introduction': 'הקדמה', 'Kuntres Acharon': 'קונטרס אחרון'}
def heb(path):
    out = []
    for p in path:
        m = re.fullmatch(r'Letter (\w+)', p); out.append('אות ' + LET[m.group(1)] if m and m.group(1) in LET else WORDS.get(p, p))
    return ' · '.join(x for x in out if x)
def leaves(x, path=()):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, path + ((k,) if k else ()))
    else: yield path, x
def reference(o, a, step=25):
    """one section = up to 25 entries of one letter; the label shows the letter and the entry numbers"""
    S = Sefaria()
    for t, (short, author) in REF.items():
        v = max(S.versions(t), key=lambda v: len(json.dumps(v['text']))); secs = []
        for path, arr in leaves(v['text']):
            ent = [bare(seg(x)) for x in arr]; ent = [x for x in ent if letters(x)]
            for i in range(0, len(ent), step):
                part = ent[i:i + step]; lab = heb(path) + (f' {i + 1}-{i + len(part)}' if len(ent) > step else '')
                secs.append(dict(id='%04d' % (len(secs) + 1), label=lab, segs=part, version=v['version'], license=v['license'], source=v['source']))
        o.book('reference-' + slug(short), t, v['he'] or t, 'Reference', 'Dictionaries' if short in ('Sefer HeArukh', 'Machberet Menachem') else 'Encyclopedic Works', 100 + len(o.books), ('חלק', 'Part'), secs, 'Text from Sefaria (https://www.sefaria.org), Public Domain.', author)
def guraryeh(o, a):
    S = Sefaria()
    for i, b in enumerate(('Bereishit', 'Shemot', 'Vayikra', 'Bamidbar', 'Devarim')):
        t = 'Gur Aryeh on ' + b; v = S.versions(t)[0]; secs = []
        for n, ch in enumerate(v['text'], 1):
            segs = [bare(clean(x)) for x in flat(ch)]; segs = [x for x in segs if letters(x)]
            if segs: secs.append(dict(id=str(n), label=None, segs=segs, version=v['version'], license=v['license'], source=v['source']))
        o.book('tanakh-' + slug(t), t, v['he'] or t, 'Tanakh', 'Mefarshim', 300 + i, ('פרק', 'Chapter'), secs, "Text from Sefaria (https://www.sefaria.org), marked Public Domain there; typed from Machon Yerushalayim 1989-1995. The editor's notes are not included.", 'Judah Loew (Maharal)')

# ---------- HaMeshiv ----------
G = {c: i + 1 for i, c in enumerate('אבגדהוזחט')}; G.update({c: 10 * (i + 1) for i, c in enumerate('יכלמנסעפצ')}); G.update({c: 100 * (i + 1) for i, c in enumerate('קרשת')})
TR = {'ברכות': 'berakhot', 'שבת': 'shabbat', 'עירובין': 'eruvin', 'פסחים': 'pesachim', 'יומא': 'yoma', 'סוכה': 'sukkah', 'ביצה': 'beitzah', 'ראש השנה': 'rosh-hashanah', 'תענית': 'taanit', 'מגילה': 'megillah', 'מועד קטן': 'moed-katan', 'חגיגה': 'chagigah', 'יבמות': 'yevamot', 'כתובות': 'ketubot', 'נדרים': 'nedarim', 'נזיר': 'nazir', 'סוטה': 'sotah', 'גיטין': 'gittin', 'קידושין': 'kiddushin', 'בבא קמא': 'bava-kamma', 'בבא מציעא': 'bava-metzia', 'בבא בתרא': 'bava-batra', 'סנהדרין': 'sanhedrin', 'מכות': 'makkot', 'שבועות': 'shevuot', 'עבודה זרה': 'avodah-zarah', 'הוריות': 'horayot', 'זבחים': 'zevachim', 'מנחות': 'menachot', 'חולין': 'chullin', 'בכורות': 'bekhorot', 'תמורה': 'temurah', 'כריתות': 'keritot', 'מעילה': 'meilah', 'נדה': 'niddah',
      'אהלות': 'oholot', 'נגעים': 'negaim', 'פרה': 'parah', 'מקואות': 'mikvaot', 'עדיות': 'eduyot', 'כלים': 'kelim', 'טהרות': 'tahorot', 'מכשירין': 'makhshirin', 'טבול יום': 'tevul-yom', 'עוקצין': 'uktzin', 'זבים': 'zavim', 'ידים': 'yadayim'}
FIX = {'ים של שלמה על בבא קמא': ('bavli-hameshiv-yam-shel-shlomo-bava-kamma', 'Yam Shel Shlomo on Bava Kamma', 'Talmud', 'Commentaries'), 'תוספות רבנו פרץ על בבא קמא': ('bavli-hameshiv-tosafot-rabbeinu-peretz-bava-kamma', 'Tosafot Rabbeinu Peretz on Bava Kamma', 'Talmud', 'Rishonim'), 'תוספות הראש על סוכה': ('bavli-hameshiv-tosafot-harosh-sukkah', 'Tosafot HaRosh on Sukkah', 'Talmud', 'Rishonim'),
       'לבוש התכלת אורח חיים': ('halakhah-hameshiv-levush-hatekhelet', 'Levush HaTekhelet (Orach Chayim 1)', 'Halakhah', 'Halakhah Acharonim'), 'לבוש החור אורח חיים': ('halakhah-hameshiv-levush-hachur', 'Levush HaChur (Orach Chayim 2)', 'Halakhah', 'Halakhah Acharonim'), 'לבוש עטרת זהב יורה דעה': ('halakhah-hameshiv-levush-ateret-zahav', "Levush Ateret Zahav (Yoreh De'ah)", 'Halakhah', 'Halakhah Acharonim'), 'לבוש הבוץ וארגמן אבן העזר': ('halakhah-hameshiv-levush-habutz-vehaargaman', 'Levush HaButz VeHaArgaman (Even HaEzer)', 'Halakhah', 'Halakhah Acharonim'),
       'שות הרשבא חלק א': ('responsa-hameshiv-teshuvot-harashba-1', 'Teshuvot HaRashba, Part 1', 'Responsa', 'Rishonim / Rashba'), 'שות הרשבא חלק ב': ('responsa-hameshiv-teshuvot-harashba-2', 'Teshuvot HaRashba, Part 2', 'Responsa', 'Rishonim / Rashba'), 'שות הרשבא חלק ג': ('responsa-hameshiv-teshuvot-harashba-3', 'Teshuvot HaRashba, Part 3', 'Responsa', 'Rishonim / Rashba')}
HM = 'https://github.com/Otzaria/otzaria-library/tree/main/hameshivToOtzaria'
def daf(h):
    m = re.match(r'דף ([א-ת]{1,4})([.:])', h.strip()); return f"{sum(G.get(c, 0) for c in m.group(1))}{'a' if m.group(2) == '.' else 'b'}" if m else None
def chunks(segs, most, words):
    out, n = [[]], 0
    for x in segs:
        w = len(x.split())
        if out[-1] and (len(out[-1]) >= most or n + w > words): out.append([]); n = 0
        out[-1].append(x); n += w
    return out
def hameshiv(o, a, most=80, limit=3000):
    """section = lowest heading of the file; a daf heading gives the site's daf id. R. Shimon Shkop's posthumous notebooks are left out."""
    for r, _, fs in sorted(os.walk(a.src)):
        for f in sorted(fs):
            n = f[:-4]
            if not f.endswith('.txt') or 'רבי שמעון' in n: continue
            m = re.match(r'(מרדכי|מרומי שדה) על (?:מסכת )?(.+)', n); mish = '/משנה/' in r.replace(os.sep, '/')
            if m:
                en = 'Mordechai' if m.group(1) == 'מרדכי' else 'Meromei Sadeh'; tr = TR[m.group(2)]
                bid = f"{'mishnah' if mish else 'bavli'}-hameshiv-{slug(en)}-{tr}"; title = f"{en} on {tr.replace('-', ' ').title()}"; cat, group = ('Mishnah', 'Mefarshim') if mish else ('Talmud', 'Rishonim' if en == 'Mordechai' else 'Commentaries')
            else: bid, title, cat, group = FIX[n]
            L = open(os.path.join(r, f), encoding='utf-8').read().replace('\ufeff', '').split('\n'); author = clean(L[1]) if len(L) > 1 else None
            H, cur, blocks = {}, [], []
            for l in L[2:]:
                h = re.match(r'<h([2-6])>(.*?)</h\1>', l)
                if h: k = int(h.group(1)); H = {x: y for x, y in H.items() if x < k}; H[k] = clean(re.sub(r'<[^>]*>', '', h.group(2))); cur = []; blocks.append((dict(H), cur))
                elif letters(l):
                    if not blocks: blocks.append(({}, cur))
                    cur.append(bare(clean(l)))
            secs, used, dafs = [], set(), 0
            for H_, segs in blocks:
                ws = bool(segs) and segs[0] == '<small>(מוויקיטקסט)</small>'; segs = segs[1:] if ws else segs
                if not segs: continue
                lab = ' · '.join(H_[k] for k in sorted(H_) if len(H_) == 1 or H_[k] != 'מרדכי') or 'הקדמה'; d = daf(H_[max(H_)]) if H_ else None; dafs += bool(d)
                parts = chunks(segs, most, limit)
                for i, part in enumerate(parts):
                    sid = d or '%04d' % (len(secs) + 1); q = sid; k = 2
                    while q in used: q = f'{sid}-{k}'; k += 1
                    used.add(q); more = f' ({i + 1})' if len(parts) > 1 else ''
                    secs.append(dict(id=q, label=lab + more, segs=part, version='Hebrew Wikisource contributors, through HaMeshiv' if ws else 'HaMeshiv (hameshiv.com), machine-read from an old print; may contain errors', license='CC-BY-SA' if ws else 'Public Domain', source='https://he.wikisource.org/' if ws else HM))
            sw = ('דף', 'Daf') if dafs > len(secs) / 2 else ('סימן', 'Siman') if re.search('לבוש|שות', n) else ('חלק', 'Part')
            words = [w for s in secs for x in s['segs'] for w in re.sub(r'<[^>]*>', ' ', x).split()]
            o.book(bid, title, clean(re.sub(r'<[^>]*>', '', L[0])), cat, group, 9300, sw, secs, 'Text made by HaMeshiv (https://hameshiv.com) from an old print and given to the Otzaria library without conditions; credit asked. Changes: holy names written in changed form, split into sections.', author, extra=dict(odd_words_percent=round(100 * sum(1 for w in words if len(letters(w)) == 1 and w.strip('.,:;()[]') == letters(w) or re.search(r'[^\u0590-\u05ff\s.,:;()\[\]"\'\-–?!״׳*0-9]', w)) / max(1, len(words)), 1)))

# ---------- Hebrew Wikisource dump ----------
WS = {'קרבן אהרן': ('midrash-korban-aharon', 'Korban Aharon on the Sifra', 'Midrash', 'Midrash Halakhah', 'Aaron ibn Chaim')}
def wikisource(o, a):
    from import_ws import clean as wclean, natkey
    P = collections.defaultdict(dict); allt = collections.Counter(); title = ns = None; buf = None; red = False
    with bz2.open(a.src, 'rt', encoding='utf-8') as fh:
        for l in fh:
            s = l.strip()
            if s.startswith('<title>'): title = s[7:-8].replace('&quot;', '"').replace('&amp;', '&'); red = False
            elif s.startswith('<ns>'): ns = s[4:-5]; hit = next((w for w in WS if ns in ('0', '104', '106', '112', '116', '118') and w in title), None)
            elif s.startswith('<redirect'): red = True
            elif '<text' in l and ns is not None and hit and not red: buf = [l[l.index('>', l.index('<text')) + 1:]]
            elif buf is not None: buf.append(l)
            if buf is not None and '</text>' in l:
                import html
                P[hit][title] = html.unescape(''.join(buf).split('</text>')[0]); buf = None
    json.dump({w: {t: len(x) for t, x in v.items()} for w, v in P.items()}, open(os.path.join(a.out, 'wikisource-pages.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for w, (bid, en, cat, group, author) in WS.items():
        secs = []
        for t in sorted((t for t in P[w] if t.startswith(w)), key=natkey):
            segs = [bare(clean(x)) for x in wclean(P[w][t])]; segs = [x for x in segs if letters(x)]
            if sum(len(letters(x)) for x in segs) < 25: continue
            secs.append(dict(id='%04d' % (len(secs) + 1), label=t[len(w):].strip(' /') or t, segs=segs, version=f'Hebrew Wikisource contributors ({t})', license='CC-BY-SA', source='https://he.wikisource.org/wiki/' + urllib.parse.quote(t.replace(' ', '_'))))
        if secs: o.book(bid, en, w, cat, group, 9300, ('חלק', 'Part'), secs, 'Text from Hebrew Wikisource (https://he.wikisource.org), CC BY-SA 4.0. Adapted copies must keep this license.', author)
        else: print('no text on Wikisource:', w, len(P[w]), 'pages mention it')

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('mode', choices=['tur', 'reference', 'guraryeh', 'hameshiv', 'wikisource']); ap.add_argument('--out', required=True); ap.add_argument('--src')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); o = Out(a.out, a.mode, {b['id']: b for b in getj(SITE + 'catalog')['books']})
    globals()[a.mode](o, a); o.close()
if __name__ == '__main__': main()
