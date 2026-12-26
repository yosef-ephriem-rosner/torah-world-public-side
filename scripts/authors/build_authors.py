#!/usr/bin/env python3
"""data/authors.json: author, years, century, land and explained sefer of every live book, with the source of each fact. Nothing is guessed: what no source says stays out.

  python3 scripts/authors/build_authors.py --cache DIR [--out data/authors.json]        (DIR keeps the downloads; about 1 minute the first time)

Sources: "index" = Sefaria's index record of the book (public export, schemas/<title>.json); "person" = Sefaria's record of the author (api/topics/<slug>);
"dicta" = Dicta's book list; "catalog" = the author line that our own importer wrote from the title page or source page; "alias" = the same work under another title in Sefaria,
or an author named in the title itself (table ALIAS below); "title" = the title itself names a live book ("... on X", or a masechta in the Hebrew title of a Dicta volume).
Lands are countries of today, from the place names in the records (table LANDS): a place that is not in the table has no land.
Years of writing are Sefaria's estimates. For Tanakh itself, the Midrashim, the Zohar, Sefer Yetzirah and the Bahir they are left out: the academic dates may go against the mesorah.
`century` = the middle of the years of writing, or else the author's year of death (`century_from` says which)."""
import argparse, collections, datetime, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'divine_name'))
import names  # noqa: E402
CATALOG = 'https://torah-world.yosefrosner39.workers.dev/api/catalog'; BOOKS = 'https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/books.json'
DICTA = 'https://raw.githubusercontent.com/Dicta-Israel-Center-for-Text-Analysis/Dicta-Library-Download/main/books.json'
def get(u):
    for i in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'TorahWorldBot/1.0 (nonprofit)'}), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            err = e
        except Exception as e: err = e
        time.sleep(1 + 2 * i)
    raise err
# id pattern of a live book -> title of the same work in Sefaria ("=...") or the record name of the author whom the title names
ALIAS = [('halakhah-tur-(orach|yoreh|even|choshen)', '=Tur'), ('halakhah-sefer-mitzvot-katan$', '=Sefer Mitzvot Katan'), ('tanakh-abarbanel-', 'isaac-abarbanel'), ('halakhah-aruch-hashulchan$', '=Arukh HaShulchan'), ('halakhah-avi-ezer$', '=Avi Ezer'),
         ('responsa-binyan-tzion$', '=Binyan Tziyon'), ('tanakh-haamek-davar-', '=Haamek Davar on Genesis'), ('tanakh-ibn-ezra-', 'ibn-ezra'), ('musar-piyutei-raavad$', 'ibn-ezra'), ('halakhah-issur-veheter-rabbeinu-yerucham$', "=Issur V'Heter L'Rabbeinu Yerucham"),
         ('musar-lekutei-moharan$', '=Likutei Moharan'), ('halakhah-levush-malchut$', 'mordechai-jaffe'), ('musar-likutei-etzot$', '=Likkutei Etzot'), ('musar-moreh-nevuchim-ibn-tibbon$', '=Guide for the Perplexed'),
         ('halakhah-pilpula-charifta$', 'yom-tov-lipmann-heller'), ('tanakh-rabbeinu-bachya-', 'bachya-ben-asher'), ('responsa-radbaz$', '=Teshuvot HaRadbaz Volume 1'), ('halakhah-rambam-', 'rambam'), ('tanakh-ramban-', 'ramban'),
         ('halakhah-ran-on-rif$', 'nissim-of-gerona-(ran)'), ('tanakh-rashbam-', 'rashbam'), ('responsa-rashba-responsa$', 'rashba1'), (r'halakhah-rif-\d$', '=Rif Berakhot'), ('musar-sippurei-maasiyot$', '=Sippurei Maasiyot'), ('midrash-yaffe-toar$', "=Yefeh To'ar on Bereshit Rabbah"),
         ('midrash-chidushei-haradal-on-', 'david-luria')]
# author line of our importers -> record of the same person in Sefaria
PERSON = {'David Luria': 'david-luria', 'Israel Friedman of Ruzhin': 'yisrael-friedman1', 'Teachings of Israel Friedman of Ruzhin and his sons': 'yisrael-friedman1', 'Israel Meir Kagan (Chafetz Chaim)': 'israel-meir-kagan', 'Moshe Alshich': 'moses-alshikh', 'Menachem HaMeiri': 'menachem-meiri',
          'Chaim Palagi': 'hayyim-palache', 'Teachings of Chaim of Volozhin': 'chaim-of-volozhin', 'Vilna Gaon': 'vilna-gaon', 'Aharon Shmuel Kaidanover': 'aaron-samuel-kaidanover', 'Chaim Yosef David Azulai (Chida)': 'hayyim-joseph-david-azulai', 'Yissachar Ber Eilenburg': 'yissachar-eilenburg',
          'Meir Leibush Weisser (Malbim)': 'malbim', 'Yaakov Emden': 'yaakov-emden', 'Tzvi Hirsch Chajes (Maharatz Chajes)': 'zvi-hirsch-chajes', 'Eliyahu HaKohen HaItamari': 'eliyahu-hakohen-haitamri'}
SKIP = {'Midrash; ed. S. Buber', 'R. Meir Ish Shalom (editor)', 'Rashbam, R. Yosef Kara, R. Tuviah b. Eliezer and others'}   # editors, or several authors in one line: shown as they are, not as one author
# Dicta gives an acronym that two people share, or a spelling that differs
DICTA_PERSON = {'רבי אהרן שמואל קוידנובר (מהרש"ק)': 'aaron-samuel-kaidanover', 'רבי דוד בן שלמה אבן זמרא (רדב"ז)': 'david-ben-solomon-ibn-(abi)-zimra', 'רבי אליהו מזרחי (רא"ם)': 'eliyahu-ben-abraham-mizrahi'}
LANDS = {'Israel': "Israel|Judea|Canaan|Jerusalem|Safed|Tiberias|Hebron|Gaza|Acre|Akko|Jaffa|Tel Aviv|Haifa|Palestine|Ein Zaytun|Efrat|Beit El|Har Bra?[ck]ha|Har Berakhah|Alon Shvut|Modiin|Ramat Gan|Ein Shemer|Givat Haim|Rosh Hanikra", 'Iraq': 'Babylon|Baghdad', 'Iran': 'Shushan', 'Syria': 'Damascus|Aleppo', 'Yemen': 'Yemen', 'Egypt': 'Egypt|Fustat|Cairo|Alexandria', 'Ethiopia': 'Ethiopia',
         'Spain': r'Spain|Barcelona|Girona|Gerona|Seville|Toledo|Saragossa|Castille|Zamora|Tudela|Peñafiel|Medinaceli', 'Portugal': 'Portugal|Lisbon|Madeira', 'France': 'France|Provence|Tolosa|Troyes|Vitry|Narbonne|Montpellier|Lunel|Perpignan|Marvejols|Metz|Lozère|Béziers|Corbeil|Mulhouse|Orleans|Bagnols|Chambéry', 'England': 'England|London|Leeds|Brighton',
         'Germany': 'Germany|Worms|Mainz|Speyer|Regensburg|Ratisbon|Frankfurt|Offenbach|Altona|Hamburg|Hanover|Berlin|Bavaria|Karlsruhe|Rhineland|Rastatt|Stühlingen|Oldenburg|Friedberg|Katzenelenbogen', 'Netherlands': 'Amsterdam|Dutch', 'Belgium': 'Antwerp', 'Italy': 'Italy|Rome|Venice|Livorno|Padua|Mantua|Ferrara|Modena|Bologna|Cesena|Bertinoro|Naples|Trieste|Gorizia|Reggio|Monopoli|Sicily|Firenze|Trani',
         'Austria': 'Austria|Vienna|Wiener Neustadt', 'Czech Republic': 'Prague|Moravia|Bohemia|Boskovice|Holleschau|Kolín', 'Slovakia': 'Slovakia|Pressburg|Bratislava', 'Hungary': r'Hungary|Kisvárda|Sátoraljaújhely|Bonyhad|Waitzen', 'Romania': 'Oradea|Klausenburg|Romania', 'Slovenia': 'Slovenia', 'Bosnia': 'Bosnia', 'Serbia': 'Senta', 'Bulgaria': 'Bulgaria|Nikopol',
         'Greece': 'Greece|Salonica|Salonika|Thessaloniki', 'Turkey': 'Turkey|Constantinople|Istanbul|Izmir|Smyrna|Adrianople|Edirne|Bursa', 'Libya': 'Libya', 'Tunisia': 'Tunis|Kairouan', 'Algeria': 'Algeria|Algiers', 'Morocco': 'Morocco|Fes|Sefrou',
         'Poland': r'Poland|Warsaw|Krak|Krac|Cracow|Lublin|Posen|Poznań|Izbica|Radzyń|Piaseczno|Białystok|Lodz|Łódź|Breslau|Gdańsk|Leżajsk|Ropczyce|Chrzanów|Dynow|Józefów|Szczebrzeszyn|Annopol|Suwalki|Międzyrzec|Gąbin|Nowy Żmigród|Ostrowiec|Bedzin|Bykhaw|Jawornik|Tomashov|Aleksandrów',
         'Ukraine': r'Ukraine|Odessa|Polonne|Chernobyl|Brody|Lviv|Lemberg|Zhovkva|Ternopil|Buchach|Uman|Medzhybizh|Międzybóż|Stryi|Stryj|Berezhany|Zolochiv|Chortkiv|Shepetivka|Kiev|Ostroh|Uzhgorod|Ungvar|Kalush|Bibrka|Nemyriv|Nizhyn|Ludmir|Pohrebyshche|Husakov|Vyshhorod|Sataniv|Dunaivtsi', 'Belarus': r'Belarus|Minsk|Liozna|Navahrudak|Radu[nń]|Valozhyn|Mahilyow|Lubavitch|Grodno|Vitebsk|Shklow|Shklov|Homel|Rahachow|Daŭhinava|Zaskevich',
         'Lithuania': 'Lithuania|Vilna|Vilnius|Kaunaus|Žeimelis|Druskininkai|Plungė', 'Latvia': 'Latvia|Dvinsk|Riga|Grīva', 'Russia': 'Russia|Königsberg|Kalingrad', 'United States': r'USA|New York|Boston|Chicago|, NY|California|Missouri|Pennsylvania|New Jersey|, NJ|, PA|Maryland|Illinois|Denver', 'Canada': 'Montreal', 'Argentina': 'Argentina', 'Uruguay': 'Uruguay'}
FIVE = ['tanakh-genesis', 'tanakh-exodus', 'tanakh-leviticus', 'tanakh-numbers', 'tanakh-deuteronomy']; MEG = ['tanakh-song-of-songs', 'tanakh-ruth', 'tanakh-lamentations', 'tanakh-ecclesiastes', 'tanakh-esther']
# last words of a title that are not themselves the title of a live book
TAIL = {'Torah': FIVE, 'the Torah': FIVE, 'the Megillot': MEG, 'Bamidbar': FIVE[3:4], 'Devarim': FIVE[4:], 'Vayikra': FIVE[2:3], 'Yehoshua': ['tanakh-joshua'], 'Yeshayahu': ['tanakh-isaiah'], 'Melachim A': ['tanakh-i-kings'], 'Shmuel B': ['tanakh-ii-samuel'],
        'בבא קמא': ['bavli-bava-kamma'], 'בבא מציעא': ['bavli-bava-metzia'], 'בבא בתרא': ['bavli-bava-batra'], 'Esther Rabbah': ['midrash-esther-rabbah'], 'Kohelet Rabbah': ['midrash-kohelet-rabbah'], 'Shir HaShirim Rabbah': ['midrash-shir-hashirim-rabbah'], 'Sefer Mitzvot Katan': ['halakhah-sefer-mitzvot-katan'],
        'Yerushalmi Berakhot': ['yerushalmi-berakhot'], 'Mishneh Torah, Human Dispositions 4': ['halakhah-mishneh-torah-human-dispositions']}
LUB = re.compile('Lubavitch')
def lands(place):
    """countries named by a place text; Lubavitch lies in Russia"""
    p = place or ''; out = [c for c, rx in LANDS.items() if re.search(r'(?<!\w)(?:' + rx + ')', p)]
    if LUB.search(p): out = ['Russia']
    if 'Alexandria' in p or 'Hellenistic Egypt' in p: out = ['Egypt']
    if re.search('Latin Kingdom of Jerusalem', p): out = ['Israel']
    return out
nz = lambda s: re.sub(r'[^a-z0-9]', '', re.sub(r'\bthe\b', '', (s or '').lower())); hz = lambda s: re.sub(r'[^א-ת ]', '', re.sub(r'[-־]', ' ', s or '')).strip()
def yr(v):
    try: return int(str(v).strip())
    except ValueError: return None
def century(y): return None if not y else (y - 1) // 100 + 1 if y > 0 else -((-y - 1) // 100 + 1)
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--cache', required=True); ap.add_argument('--out', default=os.path.join(ROOT, 'data', 'authors.json')); a = ap.parse_args(); os.makedirs(a.cache, exist_ok=True)
    def keep(name, make):
        p = os.path.join(a.cache, name)
        if os.path.exists(p): return json.load(open(p, encoding='utf-8'))
        d = make(); json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False); return d
    C = get(CATALOG)['books']
    def schemas():
        T = sorted({b['title'] for b in get(BOOKS)['books']})
        def one(t): d = get('https://storage.googleapis.com/sefaria-export/schemas/' + urllib.parse.quote(t.replace(' ', '_')) + '.json'); return t, ({k: v for k, v in d.items() if k not in ('schema', 'alts')} if d else None)
        with ThreadPoolExecutor(20) as ex: return dict(ex.map(one, T))
    S = keep('schemas.json', schemas)
    def people():
        slugs = sorted({x['slug'] for v in S.values() if v for x in v.get('authors') or []})
        def one(s):
            d = get('https://www.sefaria.org/api/topics/' + urllib.parse.quote(s)); p = d.get('properties') or {}; t = d.get('primaryTitle') or {}
            return s, dict(en=t.get('en'), he=t.get('he'), alt=[x['text'] for x in d.get('titles', []) if x.get('lang') == 'he'], **{k: p[k].get('value') for k in ('birthYear', 'deathYear', 'birthPlace', 'deathPlace', 'birthYearIsApprox', 'deathYearIsApprox', 'era') if k in p})
        with ThreadPoolExecutor(4) as ex: return dict(ex.map(one, slugs))
    P = keep('topics.json', people); D = keep('dicta.json', lambda: get(DICTA)); tie = json.load(open(os.path.join(ROOT, 'scripts', 'tie', 'names.json'), encoding='utf-8'))
    N = {nz(t): t for t in S if S[t]}; live = {nz(b['title']): b['id'] for b in C}; ids = {b['id'] for b in C}
    by = collections.defaultdict(set)
    for s, p in P.items():
        for h in p['alt']: by[hz(re.sub(r"^(הרב|רבי|רבינו|רבנו|ר') ", '', h))].add(s)
    dic = {}
    for x in D:
        n = re.sub(r'[^a-z0-9]+', '-', re.sub(r"['’`\"]", '', str(x.get('displayNameEnglish') or x.get('fileName'))).lower()).strip('-')[:80].strip('-'); dic.setdefault(n, x)
    A, out, clash = {}, {}, []
    def person(s):
        if s not in A:
            p = P[s]; e = {'en': p['en'], 'he': (p['he'] or '').replace('\u200e', '').strip() or None, 'born': yr(p.get('birthYear')), 'died': yr(p.get('deathYear')), 'born_place': p.get('birthPlace'), 'died_place': p.get('deathPlace')}
            if (p.get('birthYearIsApprox') or p.get('deathYearIsApprox')) in (True, 'true'): e['approx'] = True
            L = [c for c in dict.fromkeys(lands(p.get('birthPlace')) + lands(p.get('deathPlace')))]
            if L: e['lands'] = L
            A[s] = {k: v for k, v in e.items() if v} | {'from': 'https://www.sefaria.org/topics/' + s}
        return s
    def dicta_author(x):
        n = str(x.get('author') or '')
        if not n or n == 'לא ידוע': return None
        if n in DICTA_PERSON: return person(DICTA_PERSON[n])
        k = by.get(hz(re.sub(r'\([^)]*\)', '', re.sub('^רבי ', '', n)).replace('י-הודה', 'יהודה')), set()); nick = set()
        for q in re.findall(r'\(([^)]*)\)', n):
            for z in re.split('[;,]', q): nick |= by.get(hz(z), set())
        hit = k if len(k) == 1 else nick if len(nick) == 1 else set(); y = yr(x.get('printYear'))
        if len(hit) == 1:                                       # the full Hebrew name, or an acronym that only one person bears; the person must have lived before the print
            s = next(iter(hit)); b = yr(P[s].get('birthYear'))
            if not (b and y and b > y): return person(s)
        key = 'dicta:' + n; A.setdefault(key, {k: v for k, v in {'en': x.get('authorEnglish') or None, 'he': n}.items() if v} | {'from': 'dicta'}); return key
    for b in C:
        i, e = b['id'], {}; al = next((v for rx, v in ALIAS if re.match(rx, i)), None); t = N.get(nz(b['title'])) if 'dicta-' not in i else None; how = 'index'
        if al and (not t or not S[t].get('authors')): t, how = (al[1:], 'alias') if al.startswith('=') else (t, 'index')
        v = S.get(t) or {}
        if v.get('authors'): e['authors'] = [person(x['slug']) for x in v['authors'] if x['slug'] in P]; e['author_from'] = how
        elif al and not al.startswith('='): e['authors'] = [person(al)]; e['author_from'] = 'alias'
        elif 'dicta-' in i:
            x = dic.get(i.split('dicta-', 1)[1]); k = dicta_author(x) if x else None
            if k: e['authors'] = [k]; e['author_from'] = 'dicta'
            elif b.get('author') and b['author'] != 'לא ידוע': k = 'dicta:' + b['author']; A.setdefault(k, {'he': b['author'], 'from': 'dicta'}); e['authors'] = [k]; e['author_from'] = 'catalog'
        elif b.get('author') and b['author'] not in SKIP:
            n = b['author']
            if n in PERSON: e['authors'] = [person(PERSON[n])]
            else: k = 'line:' + n; A.setdefault(k, {'en': n, 'from': 'catalog'}); e['authors'] = [k]
            e['author_from'] = 'catalog'
        if not e.get('authors'): e.pop('authors', None); e.pop('author_from', None)
        if how == 'index' and v:
            c = [yr(q) for q in v.get('compDate') or []]; c = [q for q in c if q]
            pa = [P[x['slug']] for x in v.get('authors') or [] if x['slug'] in P]
            if c and len(pa) == 1 and ((yr(pa[0].get('deathYear')) and c[0] > yr(pa[0]['deathYear']) + 5) or (yr(pa[0].get('birthYear')) and c[-1] < yr(pa[0]['birthYear']))): clash.append([i, c]); c = []   # does not fit the author's years: left out
            quiet = b['group'] in ('Torah', 'Prophets', 'Writings', 'Zohar', 'Sefer Yetzirah') or i in ('kabbalah-sefer-habahir', 'kabbalah-sefer-hakanah') or (b['cat'] == 'Midrash' and not v.get('authors'))      # Sefaria gives academic estimates here, which may go against the mesorah
            if c and not quiet: e['written'] = c; e['written_from'] = 'index'
            if v.get('compPlace') and not quiet:
                e['place'] = v['compPlace'].strip(); L = lands(v['compPlace'])
                if L: e['lands'] = L; e['lands_from'] = 'index'
        w = e.get('written')
        if w: e['century'] = century(round((w[0] + w[-1]) / 2) or 1); e['century_from'] = 'written'
        elif len(e.get('authors') or []) == 1:
            d = A[e['authors'][0]]; y = d.get('died')
            if y: e['century'] = century(y); e['century_from'] = 'author died'
        x = [live[nz(q['en'])] for q in v.get('base_text_titles') or [] if nz(q['en']) in live] if how == 'index' else []
        if x: e['explains'], e['explains_from'] = x, 'index'
        else:
            q = b['title'].rsplit(' on ', 1)[-1] if ' on ' in b['title'] else ''; q = re.sub(r' \([^)]*edition\)$', '', q)
            m = [k for k in ((['Mishnah ' + q] if b['cat'] == 'Mishnah' else []) + [t_.split(' on ', n)[-1] for t_ in [re.sub(r' \([^)]*edition\)$', '', b['title'])] for n in range(1, t_.count(' on ') + 1)]) if nz(k) in live and live[nz(k)] != i]
            if m: e['explains'], e['explains_from'] = [live[nz(m[0])]], 'title'
            elif q in TAIL and all(z in ids for z in TAIL[q]): e['explains'], e['explains_from'] = TAIL[q], 'title'
            elif i.startswith('halakhah-rif-') and len(tie['title']['bavli'].get(re.sub('^רי"ף ', '', b['he']), [])) == 1: e['explains'], e['explains_from'] = tie['title']['bavli'][re.sub('^רי"ף ', '', b['he'])], 'title'
            elif 'dicta-' in i:                                # the Hebrew title names a masechta, a part of the Shulchan Aruch and so on (scripts/tie/names.json, as in scripts/tie/align.py)
                h, g = ' ' + re.sub(r'[()\-–,]', ' ', b['he']) + ' ', b['group']; fam = tie['family_override'].get(i) or ('rambam' if g == 'Mishneh Torah Commentaries' else 'sa' if g == 'Shulchan Arukh Commentaries' else i.split('-')[0] if b['cat'] in ('Talmud', 'Mishnah', 'Yerushalmi', 'Tanakh') else None)
                q = [w for n, ws in tie['title'].get(fam, {}).items() if re.search(r'[ בה]' + n + ' ', h) for w in ws if w in ids]
                if q: e['explains'], e['explains_from'] = list(dict.fromkeys(q)), 'title'
        if not e.get('explains'): e.pop('explains', None); e.pop('explains_from', None)
        out[i] = e
    A = {k: A[k] for k in sorted(A)}
    for p in A.values():
        for k in ('he', 'en'):
            if p.get(k): p[k] = names.rewrite(re.sub(r'\s+', ' ', re.sub('[\u200e\u200f]', '', p[k])).strip())[0]
    n = lambda k: sum(1 for e in out.values() if k in e); stat = {'books': len(out), 'with author': n('authors'), 'with century': n('century'), 'with land of writing': n('lands'), 'with explained sefer': n('explains'), 'authors': len(A), 'authors with year of death': sum(1 for p in A.values() if p.get('died'))}
    doc = {'schema': 1, 'generated': datetime.date.today().isoformat(), 'note': 'Built by scripts/authors/build_authors.py; the sources are explained there. A missing field means: no source says it.', 'counts': stat, 'authors': A, 'books': out}
    c = names.NEW(); names.walk(doc, c); assert not sum(c.values()), 'holy names left'
    json.dump(doc, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, separators=(',', ':')); print(json.dumps(stat), os.path.getsize(a.out))
    print('years of writing left out because they do not fit the years of the author:', clash)
    un = [p for p in {x for q in P.values() for x in (q.get('birthPlace'), q.get('deathPlace')) if x} | {v.get('compPlace') for v in S.values() if v and v.get('compPlace')} if not lands(p)]; print('places without a land:', len(un), sorted(un)[:70])
if __name__ == '__main__': main()
