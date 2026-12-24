#!/usr/bin/env python3
"""Compare the seforim checklist with the live site and look for a legal copy of what is missing.
  check.py build                    data/checklist/seforim.txt -> data/checklist/seforim.json   (edit the .txt, one work per line: priority|Hebrew|English|author|death|first print|aliases)
  check.py run --cache DIR [--stage match|sefaria|wikisource|archive|report] [--p1]   (default: all, resumable: every answer is cached in DIR; --p1 = priority 1 only)
Priority 1 = base seforim and commentaries on them (Tanakh, Mishnah, Bavli, Yerushalmi, Tosefta, midrashim and other works of the Tannaim/Amoraim, Rif, Rambam, Tur, Shulchan Arukh); all else 2-3.
Writes docs/checklist/missing.json and docs/checklist/REPORT.md. Every link comes from an API answer kept in the cache."""
import argparse, collections, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); sys.path[:0] = [os.path.join(ROOT, 'scripts', 'divine_name')]
import names
ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['build', 'run']); ap.add_argument('--cache', default='/tmp/checklist'); ap.add_argument('--stage', default='all'); ap.add_argument('--p1', action='store_true'); a = ap.parse_args()
D = os.path.join(ROOT, 'data', 'checklist'); OUT = os.path.join(ROOT, 'docs', 'checklist'); C = a.cache; os.makedirs(C, exist_ok=True)
UA = {'User-Agent': 'TorahWorldBot/1.0 (nonprofit)'}; SITE = 'https://torah-world.yosefrosner39.workers.dev'
OPEN = {'public domain': 'Public Domain', 'pd': 'Public Domain', 'cc0': 'CC0', 'cc-by': 'CC-BY', 'cc-by-sa': 'CC-BY-SA', 'cc-by-nc': 'CC-BY-NC', 'cc-by-nc-sa': 'CC-BY-NC-SA'}
CATS = {'tanakh': 'Tanakh commentaries', 'mishnah': 'Mishnah', 'gemara': 'Gemara, Yerushalmi, Tosefta', 'halakhah': 'Halakhah', 'responsa': 'Responsa', 'midrash': 'Midrash', 'musar': 'Musar', 'machshavah': 'Machshavah', 'chasidut': 'Chasidut', 'kabbalah': 'Kabbalah', 'siddur': 'Siddur and prayer', 'language': 'Language and dictionaries'}
# which base sefer a halakhah work is written ON (these are priority 1)
ON = {'Shulchan Arukh': 'Rema (HaMapah);Magen Avraham;Turei Zahav (Taz);Siftei Kohen (Shach);Sefer Meirat Einayim (Sma);Beit Shmuel;Chelkat Mechokek;Biur HaGra on Shulchan Arukh;Pri Megadim;Machatzit HaShekel;Pri Chadash;Baer Hetev;Shaarei Teshuvah (Orach Chaim);Pitchei Teshuva;Mishnah Berurah;Biur Halakhah;Shaar HaTziyun;Dagul MeRevavah;Eliyah Rabbah;Eliyah Zuta;Kereti UFeleti;Urim VeTumim;Chavat Daat;Mekor Chaim (Lorberbaum);Yad Ephraim;Birkei Yosef;Machzik Berachah;Shiyurei Berachah;Mor UKetziah;Sidrei Taharah;Chok Yaakov;Beit Lechem Yehudah;Beer HaGolah (Rivkes);Magen Gibborim;Beit Meir;Tosefet Shabbat;Olat Tamid;Yad Shaul;Eshel Avraham (Butchatch);Daat Kedoshim;Darkei Teshuvah;Shulchan Arukh;Ketzot HaChoshen;Netivot HaMishpat;Avnei Miluim;Kaf HaChaim (Sofer)',
      'Tur': 'Arbaah Turim;Beit Yosef;Darkhei Moshe;Bayit Chadash (Bach);Perishah and Derishah;Knesset HaGedolah;Shiyarei Knesset HaGedolah',
      'Rambam (Mishneh Torah)': 'Mishneh Torah;Sefer HaMitzvot;Hasagot HaRamban on Sefer HaMitzvot;Hagahot Maimoniyot;Maggid Mishneh;Raavad on Mishneh Torah;Migdal Oz;Kesef Mishneh;Lechem Mishneh;Mishneh LaMelech;Shaar HaMelech;Merkevet HaMishneh;Maaseh Rokeach;Machaneh Ephraim;Mahari Kurkus;Radbaz on Mishneh Torah;Bnei Ahuvah;Arba\'ah Turei Even;Chiddushei Rabbeinu Chaim HaLevi;Or Sameach;Tzafnat Paneach',
      'Rif': 'Rif (Hilkhot HaRif);Ran on the Rif;HaMaor (Baal HaMaor);Milchemet Hashem;Raavad on the Rif;Shiltei HaGiborim;Nimukei Yosef;Talmidei Rabbeinu Yonah on Berakhot;R. Yehonatan of Lunel on the Rif'}
ONW = {n: k for k, v in ON.items() for n in v.split(';')}
NOT_BASE = set("Shev Shmateta;Yaarot Devash;Atvan DeOraita;Lekach Tov (Engel);Beit HaOtzar;Yad Malachi;Shaarei Yosher;Beit HaLevi (Responsa and Novellae);Sefer Yuchasin;Seder HaDorot;Iggeret Rav Sherira Gaon;Sefer HaKabbalah;Shem HaGedolim;Halakhot Gedolot;Otzar HaGeonim;Kehillat Yaakov (Lorberbaum);Amudei Or;Torat Gittin;Sefer HaYashar (Midrash);Josippon;Devash LeFi;Asifat Zekenim;Mevo HaYerushalmi;Michlal Yofi;Meam Loez;Tze'enah URe'enah".split(';'))
def base_of(en, cat, era):
    if en in ONW: return ONW[en]
    if en in NOT_BASE: return None
    if cat in ('tanakh', 'mishnah', 'midrash'): return {'tanakh': 'Tanakh', 'mishnah': 'Mishnah', 'midrash': 'Midrash'}[cat]
    if cat == 'gemara': return 'Yerushalmi' if re.search('Yerushal|Korban HaEdah|Sheyarei|Mareh HaPanim', en) else 'Tosefta' if 'Tosefta' in en else 'Bavli'
    return None
def get(u, tries=5, raw=False, hdr={}):
    for t in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={**UA, **hdr}), timeout=60).read(); return b if raw else json.loads(b)
        except urllib.error.HTTPError as e:
            err = e
            if e.code not in (429, 500, 502, 503, 504): break
            time.sleep(min(60, float(e.headers.get('Retry-After') or 0) or 4 * 2 ** t))
        except Exception as e: err = e; time.sleep(2 * 2 ** t)
    raise RuntimeError(str(err))
def cached(name, f):
    p = os.path.join(C, name)
    if os.path.exists(p): return json.load(open(p))
    v = f(); json.dump(v, open(p, 'w'), ensure_ascii=False); return v
def save(name, v): json.dump(v, open(os.path.join(C, name), 'w'), ensure_ascii=False)
def load(name): p = os.path.join(C, name); return json.load(open(p)) if os.path.exists(p) else {}

if a.cmd == 'build':
    out, cat, era = [], None, None
    for l in open(os.path.join(D, 'seforim.txt'), encoding='utf-8'):
        l = l.rstrip('\n')
        if not l.strip(): continue
        if l[0] == '#': cat, era = (l[1:].split() + [None])[:2]; continue
        p = [x.strip() for x in l.split('|')]; al = p[6:]; p = (p + [''] * 6)[:6]; al = [y for x in al for y in x.split(';') if y]; on = base_of(p[2], cat, era)
        slug = re.sub('[^a-z0-9]+', '-', p[2].lower()).strip('-')
        out.append({'id': cat + ':' + slug, 'he': names.rewrite(p[1])[0], 'en': p[2], 'author': p[3] or None, 'author_died': int(p[4]) if p[4].isdigit() else None, 'first_print': p[5] or None, 'subject': cat, 'era': era, 'on': on, 'priority': 1 if on else max(2, int(p[0])), 'aliases': [names.rewrite(x)[0] for x in al]})
    dup = [k for k, n in collections.Counter(x['id'] for x in out).items() if n > 1]; print(len(out), 'works; repeated ids:', dup); print(collections.Counter(x['priority'] for x in out)); print('unused ON names', set(ONW) - {x['en'] for x in out})
    json.dump({'schema': 1, 'note': 'Compiled by AI (Claude) from general knowledge. Death years and first prints are given only where the compiler was confident and were NOT checked against a catalogue: verify before relying on them. null = not known / not confident. on = the base sefer it is written on (or belongs to).', 'works': out}, open(os.path.join(D, 'seforim.json'), 'w'), ensure_ascii=False, indent=1); sys.exit()

W = json.load(open(os.path.join(D, 'seforim.json')))['works']
heb = lambda s: re.sub(r'[^א-ת]', '', s.translate({0x5da: 'כ', 0x5dd: 'מ', 0x5df: 'נ', 0x5e3: 'פ', 0x5e5: 'צ'}))
lat = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
def skel(s):          # rough transliteration-independent key; equal keys = only a probable match
    s = re.sub(r"[^a-z ]", '', __import__('unicodedata').normalize('NFKD', s).lower()); s = re.sub(r'\b(sefer|the|of|on|al|shut|responsa|teshuvot|sheelot|uteshuvot)\b', ' ', s)
    for x, y in (('tch', 'h'), ('sch', 's'), ('kh', 'h'), ('ch', 'h'), ('ck', 'k'), ('tz', 'z'), ('ts', 'z'), ('sh', 's'), ('th', 't'), ('ph', 'f'), ('w', 'v'), ('q', 'k'), ('c', 'k')): s = s.replace(x, y)
    return re.sub(r'(.)\1+', r'\1', re.sub(r'[aeiouy ]', '', re.sub(r'h\b', '', s)))
base = lambda t: re.split(r' on | \(|, ', t)[0]
strip_he = lambda h: re.sub(r'^(ספר|שות|תשובות|פירוש|חידושי|ביאור)', '', h)
latin = lambda w: [w['en']] + [x for x in w['aliases'] if not re.search('[א-ת]', x)]
hebr = lambda w: [w['he']] + [x for x in w['aliases'] if re.search('[א-ת]', x)]

def match():
    cat = cached('catalog.json', lambda: get(SITE + '/api/catalog'))['books']
    def mans():
        def f(b):
            try: return b['id'], get(SITE + '/api/manifest?work=' + urllib.parse.quote(b['id']))
            except Exception as e: return b['id'], {'error': str(e)}
        with ThreadPoolExecutor(6) as ex: return dict(ex.map(f, cat))
    man = cached('manifests.json', mans); L, H, B, S = {}, {}, {}, {}
    def add(name, he, where):
        if name:
            n = re.sub(r' \((OCR|Wikisource[^)]*)\)$', '', name); L.setdefault(lat(n), where); B.setdefault(lat(base(n)), where); k = skel(base(n))
            if len(k) >= 4: S.setdefault(k, where)
        if he: H.setdefault(strip_he(heb(he)), where)
    for b in cat: add(b['title'], b.get('he'), {'book': b['id'], 'as': b['title']})
    for i, m in man.items():
        for c in m.get('commentaries') or []:
            for n in {c.get('who'), c.get('title')}: add(n, c.get('he_title'), {'book': i, 'as': c.get('title') or c.get('who'), 'inside': True})
    res = {}
    for w in W:
        r = None
        for n in latin(w):
            r = L.get(lat(n)) or B.get(lat(n))
            if r: r = {'state': 'have', **r}; break
        if not r:
            for n in hebr(w):
                h = strip_he(heb(n))
                if len(h) >= 4 and h in H: r = {'state': 'have' if len(h) >= 5 else 'uncertain', **H[h]}; break
        if not r:
            for n in latin(w):
                k = skel(base(n))
                if len(k) >= 4 and k in S: r = {'state': 'uncertain', **S[k]}; break
        res[w['id']] = r or {'state': 'missing'}
    save('match.json', res); print('match', collections.Counter(x['state'] for x in res.values()), 'priority 1', collections.Counter(res[w['id']]['state'] for w in W if w['priority'] == 1)); return res
def sefaria(todo):
    bk = cached('sefaria_books.json', lambda: [x for x in get('https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/books.json')['books'] if x['language'] == 'Hebrew' and x['versionTitle'] != 'merged'])
    T, S = collections.defaultdict(list), collections.defaultdict(list); out = load('sefaria.json')
    for x in bk: T[lat(x['title'])].append(x); T[lat(base(x['title']))].append(x); S[skel(base(x['title']))].append(x)
    for w in todo:
        if w['id'] in out: continue
        nm = latin(w); hit, sure = next((T[lat(n)] for n in nm if lat(n) in T), None), True
        if not hit: hit, sure = next((S[skel(base(n))] for n in nm if len(skel(base(n))) >= 4 and skel(base(n)) in S), None), False
        vs = []
        for x in list({y['json_url']: y for y in hit or []}.values())[:4]:
            try: head = get(x['json_url'], raw=True, hdr={'Range': 'bytes=0-2999'}).decode('utf-8', 'ignore')
            except Exception as e: vs.append({'title': x['title'], 'license': None, 'allowed': False, 'url': x['json_url'], 'sure': sure, 'error': str(e)}); continue
            m = re.search(r'"license":\s*"([^"]*)"', head.split('"text"')[0]); lic = m.group(1) if m else None
            vs.append({'title': x['title'], 'version': x['versionTitle'], 'license': lic, 'allowed': (lic or '').lower() in OPEN, 'url': x['json_url'], 'sure': sure})
        out[w['id']] = vs
    save('sefaria.json', out); print('sefaria hits', sum(bool(v) for v in out.values())); return out
def wikisource(todo):
    out = load('wikisource.json') or {'hits': {}, 'done': [], 'log': []}; API = 'https://he.wikisource.org/w/api.php?format=json&formatversion=2&maxlag=5&'; q = {}
    for w in todo:
        if w['id'] in out['done']: continue
        for n in hebr(w):
            n = n.replace('״', '"').replace('׳', "'")
            for v in {n, 'ספר ' + n, re.sub(r'^ספר ', '', n)}: q[v] = w['id']
    ks = list(q)
    for i in range(0, len(ks), 50):
        part = ks[i:i + 50]
        try: r = get(API + urllib.parse.urlencode({'action': 'query', 'titles': '|'.join(part), 'prop': 'info', 'inprop': 'url', 'redirects': 1}), tries=3)
        except Exception as e: out['log'].append(f'batch {i}: {e}'); print('wikisource', e); break
        back = {x['to']: x['from'] for x in r['query'].get('redirects', [])}
        for g in r['query'].get('pages', []):
            wid = None if g.get('missing') or g.get('invalid') else q.get(g['title']) or q.get(back.get(g['title']))
            if wid: out['hits'].setdefault(wid, []).append({'title': g['title'], 'url': g['canonicalurl'], 'bytes': g['length']})
        out['done'] += [q[x] for x in part]; save('wikisource.json', out); time.sleep(1.5)
    for l in out['hits'].values():
        for h in l:
            if 'subpages' in h: continue
            try: h['subpages'] = len(get(API + urllib.parse.urlencode({'action': 'query', 'list': 'allpages', 'apprefix': h['title'] + '/', 'aplimit': 500, 'apfilterredir': 'nonredirects'}), tries=3)['query']['allpages'])
            except Exception as e: out['log'].append(f'{h["title"]}: {e}'); break
            time.sleep(1)
    save('wikisource.json', out); print('wikisource hits', len(out['hits']), 'log', out['log'][-3:]); return out
def bulk():
    """all Hebrew-script texts on archive.org dated up to 1930 or marked not in copyright (about 16,000 records, 4 requests), matched locally: catches spellings that the title search misses"""
    q = 'mediatype:texts AND language:(heb OR Hebrew OR yid OR arc) AND (date:[1400-01-01 TO 1930-12-31] OR possible-copyright-status:NOT_IN_COPYRIGHT)'; out, cur = [], None
    while True:
        p = {'q': q, 'fields': 'identifier,title,creator,date,possible-copyright-status,imagecount,licenseurl,publisher,language', 'count': 5000, **({'cursor': cur} if cur else {})}
        r = get('https://archive.org/services/search/v1/scrape?' + urllib.parse.urlencode(p)); out += r['items']; cur = r.get('cursor')
        if not cur: return out
def archive(todo):
    out = load('archive.json'); cached('ia_bulk.json', bulk)
    def one(w):
        cl = lambda s: re.sub(r"[^A-Za-z ]", '', re.sub(r'\b(Responsa( of( the)?)?|Commentary of)\b|\([^)]*\)', '', base(s))).strip()
        t = [x for x in dict.fromkeys(map(cl, latin(w))) if len(x) > 4][:3]; he = re.sub(r'[״׳"\']', '', re.sub(r'^שו״ת ', '', w['he'])).strip(); var = set(t)
        for x in t:
            y = x.lower(); var |= {y.replace('ch', 'h'), y.replace('ch', 'kh'), y.replace('tz', 'ts'), y.replace('tz', 'z'), y.replace('ch', 'kh').replace('tz', 'ts'), re.sub(r'\bha(?=[a-z]{4})', 'ha-', y), re.sub(r'\bha(?=[a-z]{4})', 'ha-', y.replace('ch', 'h').replace('tz', 'ts'))}
        q = '(' + ' OR '.join(f'title:"{x}"' for x in sorted(var)) + (' OR ' if var else '') + f'title:"{he}") AND mediatype:texts'
        try: r = get('https://archive.org/advancedsearch.php?' + urllib.parse.urlencode({'q': q, 'fl[]': ['identifier', 'title', 'creator', 'date', 'language', 'licenseurl', 'possible-copyright-status', 'imagecount', 'publisher'], 'rows': 60, 'output': 'json'}, doseq=True), tries=4)['response']
        except Exception as e: return w['id'], {'error': str(e)}
        return w['id'], {'q': q, 'found': r['numFound'], 'docs': r['docs']}
    todo = [w for w in todo if 'docs' not in out.get(w['id'], {})]; n = 0
    with ThreadPoolExecutor(3) as ex:
        for i, r in ex.map(one, todo):
            out[i] = r; n += 1
            if n % 25 == 0: save('archive.json', out)
    save('archive.json', out); print('archive queried', len(out), 'errors', sum('error' in x for x in out.values())); return out
BULK = None; FIRST = None
S1 = lambda x: x if isinstance(x, str) else ' / '.join(map(str, x or [])) if isinstance(x, list) else str(x or '')
def scans(w, r):
    """public-domain scans of this work, best first. sure = title AND author agree in the catalogue data, and printed before 1900 or marked not in copyright"""
    global BULK, FIRST
    if FIRST is None: FIRST = {skel(x) for x in 'Moses Abraham Avraham Isaac Jacob Yaakov Joseph Yosef Judah Yehudah Samuel Solomon David Meir Chaim Israel Yisrael Menachem Mendel Benjamin Eliezer Eleazar Elijah Aaron Simeon Nathan Naftali Ephraim Hirsch Leib Aryeh Rabbi with Shalom Mordechai'.split()}
    if BULK is None: BULK = [(skel(S1(d.get('title'))), heb(S1(d.get('title'))), d) for d in load('ia_bulk.json') or []]
    ks0 = [k for k in (skel(base(n)) for n in latin(w)) if len(k) >= 4 and k not in skel(w['author'] or '') and not n.startswith('Commentar')]; hk0 = strip_he(heb(w['he'])); docs = {d['identifier']: d for d in r.get('docs', [])}
    docs.update({d['identifier']: d for s, h, d in BULK if any(k in s for k in ks0) or (len(hk0) >= 5 and hk0 in h)}); res = []
    for d in docs.values():
        t, cr = S1(d.get('title')), S1(d.get('creator')); y = re.search(r'1[4-9]\d\d', S1(d.get('date'))); y = int(y.group()) if y else None; lang = S1(d.get('language')).lower(); st = S1(d.get('possible-copyright-status')); lic = S1(d.get('licenseurl'))
        ev = f'printed {y}' if y and y < 1900 else f'printed {y}, author died {w["author_died"]} (check any editor)' if y and y <= 1930 and w['author_died'] and w['author_died'] < 1955 else 'NOT_IN_COPYRIGHT (archive.org status)' if 'NOT_IN' in st else f'public-domain mark by uploader' if 'publicdomain' in lic else None
        if not ev or not (lang == '' or re.search('heb|yid|ara|mul', lang)): continue
        ts, th = skel(t), heb(t); ks = ks0; hk = hk0
        tm = any(ts.startswith(k) for k in ks) or (len(hk) >= 5 and strip_he(th).startswith(hk)); ti = any(k in ts for k in ks) or (len(hk) >= 5 and hk in th)
        if not ti: continue
        aw = [skel(x) for x in re.findall(r'[A-Za-z]{4,}', re.sub(r'\b(Rabbi|the|HaKohen|HaLevi|Gaon|Moses|Abraham|Isaac|Jacob|Joseph|Judah|Samuel|Solomon|David|Meir|Chaim|Israel|Menachem|Rabbeinu)\b', '', w['author'] or ''))]; aw = [k for k in aw if k not in FIRST] or aw; am = bool({k for k in aw if len(k) >= 3} & {skel(x) for x in re.findall(r'\w+', cr)})
        if w['author'] and cr and not am and not re.search('[א-ת]', cr): continue      # another author: another book
        res.append({'id': d['identifier'], 'title': names.rewrite(t)[0][:140], 'creator': names.rewrite(cr)[0][:90], 'date': S1(d.get('date'))[:10], 'pages': d.get('imagecount'), 'evidence': ev, 'url': 'https://archive.org/details/' + d['identifier'], 'sure': bool(tm and am and not ev.startswith('public-domain mark')), 'author_match': am})
    res = [x for x in res if x['author_match'] or tm_ok(w, x)]; res.sort(key=lambda x: (not x['sure'], not x['author_match'], x['evidence'].startswith('public-domain mark'), -int(x['pages'] or 0))); return res[:5]
def tm_ok(w, x):   # without an author match keep only titles that begin with the whole name
    ks = [k for k in (skel(base(n)) for n in latin(w)) if len(k) >= 5]; h = strip_he(heb(w['he'])); return any(skel(x['title']).startswith(k) for k in ks) or (len(h) >= 6 and strip_he(heb(x['title'])).startswith(h))
def report():
    M, Sf, Wk, A = (load(f) for f in ('match.json', 'sefaria.json', 'wikisource.json', 'archive.json')); p = os.path.join(D, 'manual.json')
    manual = json.load(open(p)) if os.path.exists(p) else {}      # judged by hand: {"<work id>": {"state": "have|missing|uncertain", "note": "...", "not_scans": [ids]}}
    rows, cls = [], collections.Counter(); qf = os.path.join(D, 'ocr_queue.json'); queue = collections.defaultdict(list)
    for q in json.load(open(qf))['queue'] if os.path.exists(qf) else []:
        for i in q.get('checklist_ids', []): queue[i].append(q)
    for w in W:
        m = {**M[w['id']], **manual.get(w['id'], {})}; x = {k: w[k] for k in ('id', 'he', 'en', 'author', 'author_died', 'subject', 'era', 'on', 'priority')}
        if m.get('note'): x['note'] = m['note']
        if m['state'] == 'have': cls['have'] += 1; x['class'] = 'have'; rows.append(x); continue
        if m['state'] == 'uncertain': x['possible_on_site'] = {k: m[k] for k in ('book', 'as') if k in m}
        sf = [v for v in Sf.get(w['id'], []) if v['allowed']]; wk = [h for h in Wk.get('hits', {}).get(w['id'], []) if h.get('subpages', 0) >= 5 or h['bytes'] > 30000]; ia = [i for i in scans(w, A.get(w['id'], {})) if i['id'] not in m.get('not_scans', [])]
        ia = [{'id': q['archive_id'], 'title': q['en'], 'creator': q['author'], 'date': str(q['year']), 'pages': q['pages'], 'evidence': q['evidence'], 'url': q['url'], 'sure': True, 'author_match': True, 'scan_opened': True} for q in queue[w['id']]] + ia
        if sf: x['sefaria'] = sf
        if wk: x['wikisource'] = [{**h, 'license': 'CC-BY-SA (site licence)', 'uncertain': 'completeness, and that the page is this work, were not checked'} for h in wk]
        if ia: x['archive_org'] = ia
        x['class'] = 'uncertain-on-site' if m['state'] == 'uncertain' else 'missing-legal-text' if any(v['sure'] for v in sf) or wk else 'missing-scan-only' if any(i['sure'] for i in ia) else 'missing-scan-uncertain' if ia else 'missing-no-source-found'
        if 'docs' not in A.get(w['id'], {}): x['search_incomplete'] = 'archive.org not answered'
        if w['id'] not in Wk.get('done', []): x['wikisource_checked'] = False
        cls[x['class']] += 1; rows.append(x)
    os.makedirs(OUT, exist_ok=True); json.dump({'schema': 1, 'checked': time.strftime('%Y-%m-%d'), 'counts': dict(cls), 'works': [r for r in rows if r['class'] != 'have']}, open(os.path.join(OUT, 'missing.json'), 'w'), ensure_ascii=False, indent=1)
    order = [('missing-legal-text', 'Missing, a legal digital text seems to exist'), ('missing-scan-only', 'Missing, public-domain scan only (needs image-to-text): title and author agree'), ('missing-scan-uncertain', 'Missing, possible public-domain scan (UNCERTAIN: check title page before use)'), ('uncertain-on-site', 'Perhaps already on the site (similar name only: check)'), ('missing-no-source-found', 'Missing, no legal source found')]
    P = lambda k: sum(r['class'] == k and r['priority'] == 1 for r in rows)
    o = ['# Seforim checklist: what the library has and what is missing', '', f'{len(W)} works in `data/checklist/seforim.json`, compared on {time.strftime("%Y-%m-%d")} with the live catalog and with the commentaries inside its books. Made by `scripts/checklist/check.py`. Priority 1 = base seforim and the mefarshim on them.', '', '**How far to trust this.** The list was compiled by AI from general knowledge; death years and first prints were not checked. "Have" means that a book or commentary with that name is on the site, not that it is complete. Scan matches rest on titles, authors and dates given by archive.org; except for the entries in `data/checklist/ocr_queue.json`, no title page was opened. "No source found" means that these searches found none, not that none exists (HebrewBooks and the National Library were not searched).', '', '| Class | Works | Priority 1 |', '|---|---|---|', f'| Have | {cls["have"]} | {P("have")} |'] + [f'| {t} | {cls[k]} | {P(k)} |' for k, t in order]
    o += ['', '| Subject | Works | Have | Not found, or uncertain |', '|---|---|---|---|'] + [f'| {t} | {len(z)} | {sum(r["class"] == "have" for r in z)} | {sum(r["class"] != "have" for r in z)} |' for k, t in CATS.items() for z in [[r for r in rows if r['subject'] == k]]]
    for k, t in order:
        o += ['', f'## {t}', '', '| P | Work | Hebrew | Author | Source |', '|---|---|---|---|---|']
        for r in sorted((r for r in rows if r['class'] == k), key=lambda r: (r['priority'], r['subject'])):
            s = [f'[Sefaria export: {v["title"]}, {v["license"]}]({v["url"]})' for v in r.get('sefaria', [])[:1]] + [f'[Wikisource]({h["url"]}) ({h.get("subpages", "?")} subpages)' for h in r.get('wikisource', [])[:1]] + [f'[archive.org {i["id"]}]({i["url"]}): {i["evidence"]}' for i in r.get('archive_org', [])[:1]]
            if 'possible_on_site' in r: s.insert(0, f'site: {r["possible_on_site"].get("as")} (`{r["possible_on_site"].get("book")}`)')
            if r.get('note'): s.append(r['note'])
            if r.get('search_incomplete'): s.append(r['search_incomplete'])
            o.append(f'| {r["priority"]} | {r["en"]} | {r["he"]} | {r["author"] or ""} | {"; ".join(s).replace("|", "/")} |')
    open(os.path.join(OUT, 'REPORT.md'), 'w').write('\n'.join(o) + '\n'); print(dict(cls), 'P1', {k: P(k) for k in ['have'] + [k for k, _ in order]})
if __name__ == '__main__':
    run = lambda s: a.stage in ('all', s)
    if run('match'): match()
    M = load('match.json'); todo = [w for w in W if M[w['id']]['state'] != 'have' and (w['priority'] == 1 or not a.p1)]; todo.sort(key=lambda w: w['priority'])
    if run('sefaria'): sefaria(todo)
    if run('archive'): archive(todo)
    if run('wikisource'): wikisource(todo)
    if run('report'): report()
