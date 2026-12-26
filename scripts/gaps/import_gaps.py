#!/usr/bin/env python3
"""Prepare seforim that the site lacks, or holds only in part, from texts with a clear free license. Writes files only; nothing is uploaded.

  python3 scripts/gaps/import_gaps.py tur       --out out   Tur and its mefarshim: all four parts (Sefaria export, Public Domain, Vilna 1923)
  python3 scripts/gaps/import_gaps.py reference --out out   Sefer HeArukh, Machberet Menachem, Shem HaGedolim, Devash LeFi (Sefaria export, Public Domain)
  python3 scripts/gaps/import_gaps.py reference2 --out out  seven more reference works (Sefaria export, Public Domain)
  python3 scripts/gaps/import_gaps.py toratemet --out out   mefarshim of the Rambam from Torat Emet (CC BY-NC-SA 2.5)
  python3 scripts/gaps/import_gaps.py guraryeh  --out hold  Gur Aryeh: marked Public Domain, but typed from a 1989-95 edition, so keep it apart until the owner decides
  python3 scripts/gaps/import_gaps.py hameshiv  --out hold --src <checkout of github.com/Otzaria/otzaria-library, folder hameshivToOtzaria>   (license of each book to be settled first: docs/gaps/REPORT.md)
  python3 scripts/gaps/import_gaps.py wikisource --out out --src <hewikisource-latest-pages-articles.xml.bz2>
  python3 scripts/gaps/import_gaps.py wikisource2 --out out --src <the same dump>     Da'at Tevunot, Tikkun Middot HaNefesh
  python3 scripts/gaps/import_gaps.py wikisource3 --out out --src <the same dump>     15 complete works: Chaim Palagi, Yad Ramah on Bava Batra and others
  python3 scripts/gaps/import_gaps.py unknown --set new --out out     works whose license Sefaria does not state (docs/gaps/unknown_license.json); sets: new, overlap (work is on the site by printed page), hold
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
            if s.get('at'): doc['at'] = s['at']                          # line of the base sefer each segment belongs to (public/companions.js)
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
def reference(o, a, step=25, table=None):
    """one section = up to 25 entries of one letter; the label shows the letter and the entry numbers"""
    S = Sefaria()
    for t, (short, author) in (table or REF).items():
        v = max(S.versions(t), key=lambda v: len(json.dumps(v['text']))); secs = []
        for path, arr in leaves(v['text']):
            ent = [bare(seg(x)) for x in arr]; ent = [x for x in ent if letters(x)]
            for i in range(0, len(ent), step):
                part = ent[i:i + step]; lab = heb(path) + (f' {i + 1}-{i + len(part)}' if len(ent) > step else '')
                secs.append(dict(id='%04d' % (len(secs) + 1), label=lab, segs=part, version=v['version'], license=v['license'], source=v['source']))
        o.book('reference-' + slug(short), t, v['he'] or t, 'Reference', 'Dictionaries' if short in ('Sefer HeArukh', 'Machberet Menachem') else 'Encyclopedic Works', 100 + len(o.books), ('חלק', 'Part'), secs, 'Text from Sefaria (https://www.sefaria.org), Public Domain.', author)
REF2 = {"Hafla'ah ShebaArakhin on Sefer HeArukh": ("Hafla'ah ShebaArakhin", 'Isaiah Berlin (Pick)'), 'Midbar Kedemot': ('Midbar Kedemot', 'Chaim Yosef David Azulai'), 'Ayin Zokher': ('Ayin Zokher', 'Chaim Yosef David Azulai'), 'Sefat Yeter': ('Sefat Yeter', 'Abraham ibn Ezra'),
        'Hagahot Menachem Tzion': ('Hagahot Menachem Tzion', None), "Hagahot She'erit Tzion": ("Hagahot She'erit Tzion", None), 'Kuntres Peleitat Sefarim': ('Kuntres Peleitat Sefarim', None)}
def reference2(o, a): reference(o, a, table=REF2)
TE = {'halakhah-mishneh-torah-': ["Hasagot HaRa'avad", 'Kessef Mishneh', 'Lechem Mishneh', 'Maggid Mishneh', 'Peirush']}
TE_NOTE = "כל הזכויות שמורות לתורת אמת, בכפוף לתנאי רשיון CC BY-NC-SA 2.5 - אסור בשימוש מסחרי. http://creativecommons.org/licenses/by-nc-sa/2.5/ Text of Torat Emet (http://www.toratemetfreeware.com), through Sefaria's export. Free, non-commercial use only; adapted copies must keep this license."
def toratemet(o, a):
    """Mefarshim of the Rambam whose Sefaria copy names Torat Emet as its source but leaves the license field 'unknown'. Torat Emet's own page
    (https://www.toratemetfreeware.com/contents/copyrights2.html) puts every book that is not marked Wikisource under CC BY-NC-SA 2.5; the notice must stand at the head of the book.
    Section = perek. <out>/attach/<id>.json ties every comment to its perek and halakhah: [sec, halakhah, index of the segment]."""
    S = Sefaria(); os.makedirs(os.path.join(a.out, 'attach'), exist_ok=True)
    for t in sorted(S.by):
        m = re.match(r'(.+?) on Mishneh Torah, (.+)', t)
        if not m or m.group(1) not in TE['halakhah-mishneh-torah-']: continue
        bs = [b for b in S.by[t] if 'emet' in b['versionTitle'].lower()]
        if not bs or len(bs) != len(S.by[t]): continue                 # another, licensed, version exists: it is on the site already
        d = getj(bs[0]['json_url'])
        if norm_license(d.get('license'))[0] or 'toratemet' not in (d.get('versionSource') or ''): continue
        text = d['text'] if isinstance(d['text'], list) else max(d['text'].values(), key=lambda x: len(json.dumps(x))); secs, att = [], []
        for n, ch in enumerate(text, 1):
            segs = []
            for h, hal in enumerate(ch if isinstance(ch, list) else [ch], 1):
                for c in flat(hal if isinstance(hal, list) else [hal]):
                    c = bare(clean(c))
                    if letters(c) and not re.fullmatch(r'\([א-ת, -]{1,9}\)', c): att.append([str(n), h, len(segs)]); segs.append(c)
            if segs: secs.append(dict(id=str(n), label=None, segs=segs, at=[x[1] for x in att if x[0] == str(n)], version='Torat Emet', license='CC-BY-NC-SA', source='http://www.toratemetfreeware.com/'))
        base = 'halakhah-mishneh-torah-' + slug(m.group(2)); bid = 'halakhah-' + slug(m.group(1)) + '-on-mishneh-torah-' + slug(m.group(2)); assert base in o.live, base
        json.dump({'book': bid, 'base': base, 'who': m.group(1), 'at': att}, open(os.path.join(a.out, 'attach', bid + '.json'), 'w'), separators=(',', ':'))
        extra = [s for s in secs if s['id'] not in o.live[base]['secs']]
        o.book(bid, t, d.get('heTitle') or t, 'Halakhah', 'Mishneh Torah Commentaries', 9100, ('פרק', 'Chapter'), secs, TE_NOTE, extra=dict(comments=len(att), chapters_not_in_rambam=len(extra)))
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
M = 'מאירי על הש"ס/'
# id: (title, Hebrew title, category, group, author, regex of the page titles (group 1 = label), section word)
WS = {'midrash-mishlei-buber': ('Midrash Mishlei', 'מדרש משלי', 'Midrash', 'Midrash Aggadah', None, r'מדרש משלי \(בובר\) ([א-ת]{1,2})$', ('פרק', 'Chapter')),
      'jewishthought-derashot-haran': ('Derashot HaRan', 'דרשות הר"ן', 'Jewish Thought', 'Rishonim', 'Nissim ben Reuven Gerondi (Ran)', r'דרשות הר"ן ([א-ת]{1,2})$', ('דרוש', 'Derush')),
      'kabbalah-avodat-hakodesh-ibn-gabbai': ('Avodat HaKodesh (Ibn Gabbai)', 'עבודת הקודש (אבן גבאי)', 'Kabbalah', 'Other Kabbalah Works', 'Meir ibn Gabbai', r'עבודת הקדש \(אבן גבאי\)/((?:הקדמה|חלק .+/.+))$', ('פרק', 'Chapter'))}
for he, en, cat in [('ברכות', 'Berakhot', 'Talmud'), ('עירובין', 'Eruvin', 'Talmud'), ('שבועות', 'Shevuot', 'Talmud'), ('מכות', 'Makkot', 'Talmud'), ('אבות', 'Avot', 'Mishnah'), ('משנה מקוואות', 'Mikvaot', 'Mishnah'), ('משנה שקלים', 'Shekalim', 'Mishnah'), ('משנה חלה', 'Challah', 'Mishnah'), ('משנה מידות', 'Middot', 'Mishnah')]:
    WS[('bavli' if cat == 'Talmud' else 'mishnah') + '-meiri-beit-habechirah-' + slug(en)] = ('Meiri (Beit HaBechirah) on ' + en, 'מאירי (בית הבחירה) על ' + he.replace('משנה ', ''), cat, 'Rishonim' if cat == 'Talmud' else 'Mefarshim', 'Menachem HaMeiri', re.escape(M + he) + '/(.+)$', ('פרק', 'Chapter'))
WS2 = {'jewishthought-daat-tevunot': ("Da'at Tevunot", 'דעת תבונות', 'Jewish Thought', 'Acharonim', 'Moshe Chaim Luzzatto (Ramchal)', r'דעת תבונות ((?!שלם)[א-ת]{1,3})$', ('סימן', 'Siman')),
       'musar-tikkun-middot-hanefesh': ('Tikkun Middot HaNefesh', 'תיקון מידות הנפש', 'Musar', 'Rishonim', 'Shlomo ibn Gabirol, translated by Yehudah ibn Tibbon', r'תיקון מידות הנפש/(הקדמה|חלק (?:ראשון|שני|שלישי|רביעי|חמישי))$', ('חלק', 'Part'))}
WS2_ORDER = ['ראשון', 'שני', 'שלישי', 'רביעי', 'חמישי']
def unwrap(w, pages, depth=0):
    """wiki templates: keep the text and the source references, drop navigation; a {{:page}} is replaced by that page"""
    def one(m):
        a = [x.strip() for x in m.group(1).split('|')]; n = a[0]; v = [x for x in a[1:] if not re.match(r'[^ ]{0,8}=', x)]
        if n.startswith(':'): return '\n' + (unwrap(pages.get(n[1:].replace('_', ' '), ''), pages, depth + 1) if depth < 3 else '') + '\n'
        if n in ('ממ', 'מצ', 'הפניה-גמ', 'ממ משנה', 'שם'): v = v[1:] if n == 'מצ' and len(v) > 4 else v; return ' (' + ('שם ' if n == 'שם' and not v else '') + ' '.join(x for x in v[:3] if x) + ') '
        if n == 'עיצוב גופן': return v[-1] if v else ''
        if n == 'מקור': return f' ({v[0]}) ' if v else ''
        if n in ('צ', 'צפ', 'קטן', 'כו', 'דה מפרש', 'צמ', 'צמד', 'פסוק'): return (v[0] if v else '') + (f" ({' '.join(v[1:2] if n != 'פסוק' else v[1:4])})" if len(v) > 1 and n in ('צמ', 'צמד', 'פסוק') else '')
        if n == 'כצמד' and len(v) > 1: return f'{v[1]} ({v[0]})'
        return ' '
    w = re.sub(r'<!--.*?-->', '', w, flags=re.S)
    for _ in range(8): w = re.sub(r'\{\{([^{}]*)\}\}', one, w)
    return w
def dump_pages(src, cache, pre=('מדרש משלי (בובר)', 'דרשות הר"ן', 'עבודת הקדש (אבן גבאי)', 'מאירי על הש"ס')):
    """all pages of the works in WS (and their subpages); one pass over the dump, kept in a small cache file"""
    if os.path.exists(cache): return json.load(open(cache, encoding='utf-8'))
    import html; out, t, ns, buf = {}, '', '', None
    with bz2.open(src, 'rt', encoding='utf-8') as fh:
        for l in fh:
            if '<title>' in l: t = html.unescape(l.strip()[7:-8]); buf = None
            elif '<ns>' in l: ns = l.strip()[4:-5]
            elif '<text' in l and ns == '0' and t.startswith(pre): buf = [l[l.index('>', l.index('<text')) + 1:]]
            elif buf is not None: buf.append(l)
            if buf is not None and '</text>' in l: out[t] = html.unescape(''.join(buf).split('</text>')[0]); buf = None
    json.dump(out, open(cache, 'w', encoding='utf-8'), ensure_ascii=False); return out
def tidy(x, top=3000, want=1200):
    """left-over wiki marks out ([[target|shown]], [[shown]], __WORD__); a very long paragraph is cut at full stops only"""
    x = re.sub(r'\[\[(?:[^\[\]|]*\|)?([^\[\]|]*)\]\]', r'\1', re.sub(r'__[^_\s]+__', '', x)).strip()
    if not letters(x): return []
    if len(x) <= top or '<' in x and x.count('<') != x.count('>'): return [x]
    out, cur = [], ''
    for s in re.split(r'(?<=[.:]) +', x):
        if cur and len(cur) + len(s) > want: out.append(cur); cur = s
        else: cur = (cur + ' ' + s).strip()
    out = out + [cur] if cur else out
    return out if all(len(re.findall(r'<(?!/)', q)) == q.count('</') for q in out) else [x]
def wikisource2(o, a): wikisource(o, a, WS2, ('דעת תבונות ', 'תיקון מידות הנפש'), 1)
def wikisource(o, a, table=None, pre=None, least=60):
    from import_ws import clean as wclean, natkey
    P = dump_pages(a.src, a.cache or os.path.join(a.out, 'wikisource-pages.json'), *([pre] if pre else []))
    first = lambda t: (0 if re.search('הקדמה|פתיחה', t) else 1, next((i for i, x in enumerate(WS2_ORDER) if t.endswith('חלק ' + x)), 0), natkey(t))
    for bid, (en, he, cat, group, author, rx, sw) in (table or WS).items():
        secs, gaps = [], []; hit = sorted((t for t in P if re.match(rx, t) and not re.match(r'\s*#', P[t])), key=first)
        for t in hit:
            if '{{להשלים' in P[t]: gaps.append(t)
            segs = [bare(clean(x)) for x in wclean(unwrap(P[t], P))]; segs = [q for x in segs for q in tidy(re.sub(r' +([,.:;])', r'\1', x))]
            if sum(len(letters(x)) for x in segs) < least: continue
            lab = re.match(rx, t).group(1).replace('/', ' · ')
            for i, part in enumerate(chunks(segs, 200, 6000)): secs.append(dict(id='%04d' % (len(secs) + 1), label=re.sub('^פרק ', '', lab) + (f' ({i + 1})' if i else ''), segs=part, version=f'Hebrew Wikisource contributors ({t})', license='CC-BY-SA', source='https://he.wikisource.org/wiki/' + urllib.parse.quote(t.replace(' ', '_'))))
        assert bid not in o.live, bid
        if secs: o.book(bid, en, he, cat, group, 9300, sw, secs, 'Text from Hebrew Wikisource (https://he.wikisource.org), CC BY-SA 4.0. Adapted copies must keep this license.', author, extra=dict(marked_unfinished=gaps, labels=[s['label'] for s in secs][:60]))

# ---------- Sefaria versions without a stated license ----------
UNK_NOTE = "license unknown at the source; Sefaria's written answer of 16 December 2026: treat as CC-BY-NC. Text from Sefaria (https://www.sefaria.org); print: "
def place(cat):
    """Sefaria category -> (category, group) of the site"""
    c = cat + ['', '']
    if c[0] == 'Tanakh': return 'Tanakh', 'Mefarshim'
    if c[0] == 'Mishnah': return 'Mishnah', 'Mefarshim'
    if c[0] == 'Talmud': return ('Yerushalmi', 'Mefarshim') if c[1] == 'Yerushalmi' else ('Talmud', 'Rishonim' if 'Rishonim' in c[2] else 'Commentaries')
    if c[0] == 'Midrash': return 'Midrash', 'Midrash commentary'
    if c[0] == 'Halakhah': return 'Halakhah', {'Shulchan Arukh': 'Shulchan Arukh Commentaries', 'Sifrei Mitzvot': 'Sifrei Mitzvot', 'Acharonim': 'Halakhah Acharonim', 'Commentary': 'Halakhah Commentaries'}.get(c[1], 'Halakhah Rishonim')
    return c[0], ' / '.join(x for x in cat[1:3] if x) or 'Other'
def gem(n):
    out = ''
    for v, l in [(400, 'ת'), (300, 'ש'), (200, 'ר'), (100, 'ק'), (90, 'צ'), (80, 'פ'), (70, 'ע'), (60, 'ס'), (50, 'נ'), (40, 'מ'), (30, 'ל'), (20, 'כ'), (10, 'י'), (9, 'ט'), (8, 'ח'), (7, 'ז'), (6, 'ו'), (5, 'ה'), (4, 'ד'), (3, 'ג'), (2, 'ב'), (1, 'א')]:
        if n == 15: return out + 'טו'
        if n == 16: return out + 'טז'
        while n >= v: out += l; n -= v
    return out
SW = {'Daf': ('דף', 'Daf'), 'Siman': ('סימן', 'Siman'), 'Teshuva': ('סימן', 'Siman'), 'Seif': ('סימן', 'Siman')}
def depth(x): return 1 + max((depth(y) for y in x), default=0) if isinstance(x, list) else 0
def pairs(x):
    """[(line of the base sefer or None, text)] of one section; the line is known only when the section holds verses / lines and comments under them"""
    if isinstance(x, str): x = [x]
    deep = depth(x) >= 2; out = []
    for i, y in enumerate(x, 1):
        for c in flat(y if isinstance(y, list) else [y]):
            c = bare(clean(c))
            if letters(c): out.append((i if deep else None, c))
    return out
def cut(ps, words=6000):
    out, n = [[]], 0
    for p in ps:
        w = len(p[1].split())
        if out[-1] and n + w > words: out.append([]); n = 0
        out[-1].append(p); n += w
    return out
def unknown(o, a):
    """Works of docs/gaps/unknown_license.json, one set at a time (--set new | overlap | hold): the print, author and year of death of each stand there.
    A simple book keeps its own numbers as section ids (perek, daf, siman; Yerushalmi perek.halakhah), so it can be tied to the page of its base sefer; `at` = verse, line or se'if of each comment."""
    S = Sefaria(); L = [e for e in json.load(open(os.path.join(ROOT, '..', 'docs', 'gaps', 'unknown_license.json'), encoding='utf-8')) if e['set'] == a.set]
    def rd(e):
        ds = [getj(b['json_url']) for b in S.by[e['title']] if b['versionTitle'] in e['versions']]
        return e, max(ds, key=lambda d: len(json.dumps(d['text'], ensure_ascii=False)))
    with ThreadPoolExecutor(6) as ex: D = list(ex.map(rd, L))
    for e, d in D:
        if norm_license(d.get('license'))[0]: print('has a license now:', e['title'])
        names_ = d.get('sectionNames') or []; text = d['text']; secs = []; he = d.get('heTitle') or e['title']; tops = [0, 0]
        base = dict(version=d['versionTitle'], license=e.get('license', 'CC-BY-NC'), source=d.get('versionSource'))
        def add(sid, label, ps):
            for i, part in enumerate(cut(ps)):
                s = dict(id=sid if not i else f'{sid}-{i + 1}', label=(label or sid) + f' ({i + 1})' if i else label, segs=[x[1] for x in part], **base)
                if part[0][0] is not None: s['at'] = [x[0] for x in part]
                secs.append(s)
        if isinstance(text, dict) and list(text) == ['']: text = text['']
        simple = isinstance(text, list) and depth(text) >= 2; sw = ('חלק', 'Part')
        if simple:
            dp = names_[0] if names_ else 'Chapter'; sw = SW.get(dp, ('פרק', 'Chapter')); tops[0] = len(text)
            if e['category'][0] == 'Midrash': sw = ('פרשה', 'Parasha')
            for i, x in enumerate(text):
                if dp != 'Daf' and depth(x) >= 3:                       # perek, halakhah, segment, comment
                    sw = ('הלכה', 'Halakhah')
                    for j, y in enumerate(x):
                        ps = pairs(y); tops[1] += bool(ps)
                        if ps: add(f'{i + 1}.{j + 1}', f'פרק {gem(i + 1)} הלכה {gem(j + 1)}', ps)
                else:
                    ps = pairs(x); tops[1] += bool(ps)
                    if ps: add(f"{i // 2 + 1}{'a' if i % 2 == 0 else 'b'}" if dp == 'Daf' else str(i + 1), None, ps)
        else:
            def walk(x, node, path):
                if isinstance(x, dict):
                    ch = {c.get('enTitle', ''): c for c in (node or {}).get('nodes', [])}
                    for k, v in x.items(): c = ch.get(k); walk(v, c, path + [((c or {}).get('heTitle') or '').strip() or (k if k and not re.search('[א-ת]', k) else '')])
                    return
                p = ' · '.join(q for q in path if q)
                def put(label, ps):
                    if ps: add('%04d' % (len(secs) + 1), label or he, ps)
                tops[0] += len(x) if isinstance(x, list) else 1
                if depth(x) >= 2:
                    P = [(i, pairs(y)) for i, y in enumerate(x, 1)]; tops[1] += sum(bool(q) for _, q in P); P = [q for q in P if q[1]]
                    lab = lambda i, j: ' '.join(q for q in (p, gem(i) + (f'-{gem(j)}' if j != i else '')) if q)
                    if P and sum(len(c.split()) for _, q in P for _, c in q) / len(P) < 150:  # short items: up to 25 items or about 800 words to a section
                        g, n = [], 0
                        for q in P + [None]:
                            w = sum(len(c.split()) for _, c in q[1]) if q else 0
                            if g and (q is None or len(g) == 25 or n + w > 800): put(lab(g[0][0], g[-1][0]), [(None, c) for _, z in g for _, c in z]); g, n = [], 0
                            if q: g.append(q); n += w
                    else:
                        for i, q in P: put(lab(i, i), q)
                else: ps = pairs(x); tops[1] += len(ps); put(p, ps)
            walk(text, d.get('schema'), [])
        cat, group = place(e['category']); bid = {'Jewish Thought': 'jewishthought', 'Talmud': 'bavli'}.get(cat, cat.lower()) + '-' + slug(e['title'])
        if not secs or bid in o.live: print('SKIPPED', e['title'], 'no text' if not secs else 'id is live'); continue
        note = {'CC-BY-NC-SA': TE_NOTE, 'CC-BY-SA': 'Text from Hebrew Wikisource (https://he.wikisource.org), CC BY-SA 4.0, through Sefaria. Adapted copies must keep this license.'}.get(base['license'], UNK_NOTE + d['versionTitle'])
        o.book(bid, e['title'], he, cat, group, 9400, sw, secs, note, e['author'], extra=dict(title=e['title'], author_died=e['died'], print=d['versionTitle'], units_with_text=f'{tops[1]} of {tops[0]}'))

# id: (root page, title, Hebrew title, category, group, author, kind, pages to leave out); kinds: list = in the order of the links on the root page, daf = split at the daf headings, verse = one page a verse
WS3 = {'bavli-yad-ramah-on-bava-batra': ('יד רמ"ה על הש"ס', 'Yad Ramah on Bava Batra', 'יד רמ"ה על בבא בתרא', 'Talmud', 'Rishonim', 'Meir HaLevi Abulafia', 'daf', 'סנהדרין'),
       'tanakh-nachmias-on-proverbs': ('נחמיאש על משלי', 'Ibn Nachmias on Proverbs', 'אבן נחמיאש על משלי', 'Tanakh', 'Mefarshim', 'Yosef ibn Nachmias', 'verse', None),
       'bavli-kava-dekushaita': ('קבא דקשייתא', 'Kava DeKushaita', 'קבא דקשייתא', 'Talmud', 'Commentaries', 'Yoav Yehoshua Weingarten', 'list', None),
       'tanakh-toldot-yosef-on-the-megillot': ('תולדות יוסף', 'Toldot Yosef on the Megillot', 'תולדות יוסף על המגילות', 'Tanakh', 'Mefarshim', 'Yosef of Lyskovo', 'list', None),
       'tanakh-uvacharta-bachaim': ('ובחרת בחיים', 'UVacharta BaChaim on Rashi', 'ובחרת בחיים על רש"י', 'Tanakh', 'Mefarshim', 'Chaim Palagi', 'list', None),
       'musar-tochachat-chaim': ('תוכחת חיים', 'Tochachat Chaim', 'תוכחת חיים', 'Musar', 'Acharonim', 'Chaim Palagi', 'list', None),
       'musar-kaf-hachaim-palagi': ("כף החיים (פאלאג'י)", 'Kaf HaChaim (Palagi)', "כף החיים (פאלאג'י)", 'Musar', 'Acharonim', 'Chaim Palagi', 'list', 'מפתח'),
       'halakhah-moed-lekol-chai': ('מועד לכל חי', 'Moed LeKol Chai', 'מועד לכל חי', 'Halakhah', 'Halakhah Acharonim', 'Chaim Palagi', 'list', 'מפתחות'),
       'responsa-chaim-beyad': ('חיים ביד', 'Teshuvot Chaim BeYad', 'שו"ת חיים ביד', 'Responsa', 'Acharonim', 'Chaim Palagi', 'list', None),
       'musar-saba-eliyahu': ('סבא אליהו', 'Saba Eliyahu', 'סבא אליהו', 'Musar', 'Acharonim', 'Eliyahu HaLevi of Alessandria (Italy)', 'list', None),
       'musar-keter-rosh': ('ארחות חיים (כתר ראש)', 'Keter Rosh (Orchot Chaim)', 'כתר ראש (ארחות חיים)', 'Musar', 'Acharonim', 'Teachings of Chaim of Volozhin', 'list', None),
       'musar-mishmeret-hakodesh': ('משמרת הקודש', 'Mishmeret HaKodesh', 'משמרת הקודש', 'Musar', 'Acharonim', 'Moshe ben Yaakov of Satanov', 'list', None),
       'jewishthought-beit-moed': ('בית מועד', 'Beit Moed', 'בית מועד', 'Jewish Thought', 'Derashot', 'Menachem Rava', 'list', None),
       'kabbalah-emunat-chachamim': ('אמונת חכמים', 'Emunat Chachamim', 'אמונת חכמים', 'Kabbalah', 'Other Kabbalah Works', 'Aviad Sar Shalom Basilea', 'list', '(כ"י)'),
       'kabbalah-shushan-sodot': ('שושן סודות (שלם)', 'Shushan Sodot', 'שושן סודות', 'Kabbalah', 'Other Kabbalah Works', 'Moshe ben Yaakov of Kiev', 'list', None)}
def wikisource3(o, a):
    """complete works, sections in the order of the root page. The cache file must hold their pages (it is made from the dump when it does not exist)."""
    from import_ws import clean as wclean, natkey
    P = dump_pages(a.src, a.cache or os.path.join(a.out, 'wikisource3-pages.json'), tuple(x[0] for x in WS3.values()))
    def segs(t): return [q for x in (bare(clean(re.sub(r'https?://\S+|\*', '', x)).replace('{', '[').replace('}', ']')) for x in wclean(unwrap(re.sub(r'<nowiki ?/>|</?noinclude>|< ?(?:קטע|דף)[^>]*>', '', re.sub(r'<((?!קטע|דף)[א-ת][^<>]*)>', r'(\1)', t)), P))) for q in tidy(re.sub(r' +([,.:;])', r'\1', x))]
    for bid, (root, en, he, cat, group, author, kind, skip) in WS3.items():
        pages = [t for t in P if t.startswith(root) and t != root and t[len(root)] in '/ ' and not re.match(r'\s*#', P[t]) and not (skip and skip in t)]; secs = []; missing = []
        def add(sid, label, ps, t, at=None):
            for i, part in enumerate(cut(ps)): secs.append(dict(id=sid if not i else f'{sid}-{i + 1}', label=(f'{label or sid} ({i + 1})' if i else label), segs=[x[1] for x in part], version=f'Hebrew Wikisource contributors ({t})', license='CC-BY-SA', source='https://he.wikisource.org/wiki/' + urllib.parse.quote(t.replace(' ', '_')), **({'at': [x[0] for x in part]} if at else {})))
        if kind == 'daf':
            by = {}
            for t in sorted(pages, key=natkey):
                cur = None; body = re.split(r'\n=+ *(?:\[\[[^|\]]*\|)?דף ([א-ת]+) עמוד ([אב])(?:\]\])? *=+', '\n' + P[t])
                for i in range(1, len(body), 3): by.setdefault((sum(G.get(c, 0) for c in body[i]), 'ab'['אב'.index(body[i + 1])]), [t]).extend(segs(body[i + 2]))
            for (n, side), (t, *x) in sorted(by.items()):
                if x: add(f'{n}{side}', None, [(None, y) for y in x], t)
        elif kind == 'verse':
            by = {}
            for t in pages:
                m = re.fullmatch(re.escape(root) + r' ([א-ת]{1,2}) ([א-ת]{1,2})', t)
                if m:
                    c, v = (sum(G.get(q, 0) for q in m.group(i)) for i in (1, 2)); x = [y for y in segs(P[t]) if len(letters(y)) > 3]
                    if x: by.setdefault(c, []).append((v, x))
            for c, L in sorted(by.items()): add(str(c), None, [(v, y) for v, x in sorted(L) for y in x], root, at=True)
        else:
            link = [(root + x.rstrip('/') if x.startswith('/') else x.replace('_', ' ')).strip() for x in re.findall(r'\[\[([^\]|#]+)', P.get(root, ''))]; rank = {x: i for i, x in reversed(list(enumerate(link)))}; norm = {t.strip(): t for t in pages}
            missing = sorted({x for x in link if (x.startswith(root + '/') or x.startswith(root + ' ')) and x not in norm and not (skip and skip in x)}, key=lambda x: rank[x])
            for t in sorted(pages, key=lambda t: (rank.get(t.strip(), 10 ** 6), natkey(t))) or [root]:
                x = segs(P[t])
                if sum(len(letters(y)) for y in x) > 30: add('%04d' % (len(secs) + 1), t[len(root):].strip('/ ').replace('/', ' · ') or he, [(None, y) for y in x], t)
        assert bid not in o.live, bid
        o.book(bid, en, he, cat, group, 9300, ('דף', 'Daf') if kind == 'daf' else ('פרק', 'Chapter') if kind == 'verse' else ('חלק', 'Part'), secs, 'Text from Hebrew Wikisource (https://he.wikisource.org), CC BY-SA 4.0. Adapted copies must keep this license.', author, extra=dict(title=en, pages_missing_at_the_source=missing))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('mode', choices=['tur', 'reference', 'reference2', 'toratemet', 'guraryeh', 'hameshiv', 'wikisource', 'wikisource2', 'wikisource3', 'unknown']); ap.add_argument('--out', required=True); ap.add_argument('--src'); ap.add_argument('--cache'); ap.add_argument('--set', default='new', choices=['new', 'overlap', 'hold'])
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); o = Out(a.out, a.mode, {b['id']: b for b in getj(SITE + 'catalog')['books']})
    globals()[a.mode](o, a); o.close()
if __name__ == '__main__': main()
