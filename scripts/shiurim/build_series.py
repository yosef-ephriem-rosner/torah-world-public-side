"""Build public/series-index.json and public/series/<work>.json: Hebrew shiurim of Rav Boaz Shalom (taamu.co.il), tied to the perek on our site. Links only, files unchanged.
Permission, read on the live page 25.12.2026: https://taamu.co.il/?p=146923 (free spreading in any media, unchanged, no payment, source named, direct link).
Source list: the cached pages of taamu_crawl.py. Usage: python3 build_series.py CACHE_DIR catalog.json
index {work: [name, number, first section]}; file {dirs, all: [[title, file, section | [from, to] | 0, folder number], ...]} under https://upload.taamu.co.il/ . Not taken: the series on Michtav MeEliyahu (family), other speakers."""
import re, os, sys, html, json, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../divine_name')); import names as N
C, cat = sys.argv[1], {b['id']: b for b in json.load(open(sys.argv[2]))['books']}
B = 'https://upload.taamu.co.il/'; D = {}; ALL = {}
for f in sorted(os.listdir(C)):
    t = open(os.path.join(C, f), errors='ignore').read()
    for a, b in re.findall(r'data-videoTitle="([^"]*)"(?:(?!data-videoTitle).){0,900}?data-source="([^"]+\.mp3)"', t, re.S | re.I): ALL.setdefault(html.unescape(b), []).append(html.unescape(a))
# the same file sometimes stands on two pages with different titles
T = {'yehoshuaa': 'joshua', 'shoftim': 'judges', 'shmuel_a': 'i-samuel', 'shmuel_b': 'ii-samuel', 'melachim_a': 'i-kings', 'melachim_b': 'ii-kings', 'yshaia': 'isaiah', 'yrmiaa': 'jeremiah', 'yehezkel': 'ezekiel', 'yona': 'jonah',
     'tehilim': 'psalms', 'mishley': 'proverbs', 'ayov': 'job', 'shir_hashirim_rashi': 'song-of-songs', 'megilat_rut': 'ruth', 'kohelet': 'ecclesiastes', 'megilat_ester': 'esther', 'daniel': 'daniel', 'ezra': 'ezra', 'nehemyya': 'nehemiah',
     'divrei_hayyamim_a': 'i-chronicles', 'divrei_hayyamim_b': 'ii-chronicles', 'hoshea': 'hosea', 'yoel': 'joel', 'amos': 'amos', 'ovadia': 'obadiah', 'micha': 'micah', 'nahum': 'nahum', 'habakuk': 'habakkuk', 'tzfania': 'zephaniah', 'hagai': 'haggai', 'zecharia': 'zechariah', 'malachi': 'malachi'}
W = {'tanach_en/tanach_' + k: 'tanakh-' + v for k, v in T.items()}; W['tanach_en/megilat_eicha'] = 'tanakh-lamentations'
W.update({'musar/mesilat_yesharim_lusato': 'musar-mesillat-yesharim', 'musar/shaarey_tshuva': 'musar-sha-arei-teshuvah', 'musar/hovot_halevavot/hovot_halevavot_A': 'jewishthought-duties-of-the-heart', 'musar/hovot_halevavot/hovot_halevavot_B': 'jewishthought-duties-of-the-heart',
          'musar/pele_yoets_a': 'musar-pele-yoetz', 'musar/pele_yoets_b': 'musar-pele-yoetz', 'musar/sefer_hasidim': 'musar-sefer-chasidim', 'musar/sefer_hayrah': 'musar-sefer-hayirah', 'musar/mamar_haikarim_lusato': 'jewishthought-essay-on-fundamentals',
          'mahshava/daat_tvunot_lusato': 'jewishthought-daat-tevunot', 'mahshava/derech_hashem_lusato': 'jewishthought-derekh-hashem', 'mahshava/nefesh_hachaym': 'jewishthought-nefesh-hachayim', 'mahshava/sefer_hcuzary': 'jewishthought-kuzari', 'mahshava/tomer_devora': 'musar-tomer-devorah', 'musar/orhot_tsadikim': 'musar-orchot-tzadikim'})
MISH = {b['he'].replace('משנה ', '').strip(): i for i, b in cat.items() if b['cat'] == 'Mishnah' and str(b.get('group')).startswith('Seder') and b['he'].startswith('משנה ')}
ALT = {'מידות': 'מדות', 'נידה': 'נדה', 'עוקצין': 'עוקצים', 'מקוואות': 'מקואות', 'ידיים': 'ידים', 'אבות': 'אבות', 'קנים': 'קינים', 'אוהלות': 'אהלות', 'עדויות': 'עדיות', 'ראש': 'ראש השנה', 'מועד': 'מועד קטן', 'טבול': 'טבול יום'}
BAV = {b['he']: i for i, b in cat.items() if re.fullmatch('bavli-[a-z-]+', i) and b['secs'][0] in ('2a', '25b') and b.get('type') != 'mishnah'}
BAV['שקלים'] = None   # daf yomi of the Yerushalmi: other dapim than on our site
VAL = dict(zip('אבגדהוזחטיכלמנסעפצקרשת', [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400]))
gem = lambda s: sum(VAL.get(c, 0) for c in s)
def ok(s):   # a real Hebrew number: letters from high to low (except 15, 16)
    v = [VAL[c] for c in s if c in VAL]; return len(v) == len(s) and (s in ('טו', 'טז') or s[-2:] in ('טו', 'טז') or all(a > b for a, b in zip(v, v[1:])))
def clean(t):
    t = re.sub('[\u200e\u200f\u202a-\u202e]', '', html.unescape(t)); t = re.sub("[”“״]{1,2}|''|\"+", '"', t); t = re.sub(r'^\s*0*\d+(\.\d)?\s*(?=\D)', '', t); t = re.sub(r'(?<![א-ת])([א-ת])"(?![א-ת])', r"\1'", t)
    return re.sub(r'\s+', ' ', t).strip(' -–')
PARSHA = {'tanakh-genesis': '1-6 6-11 12-17 18-22 23-25 25-28 28-32 32-36 37-40 41-44 44-47 47-50', 'tanakh-exodus': '1-6 6-9 10-13 13-17 18-20 21-24 25-27 27-30 30-34 35-38 38-40',
          'tanakh-leviticus': '1-5 6-8 9-11 12-13 14-15 16-18 19-20 21-24 25-26 26-27', 'tanakh-numbers': '1-4 4-7 8-12 13-15 16-18 19-22 22-25 25-30 30-32 33-36', 'tanakh-deuteronomy': '1-3 3-7 7-11 11-16 16-21 21-25 26-29 29-30 31-31 32-32 33-34'}
BOOK = {'bereshit': 'tanakh-genesis', 'shmot': 'tanakh-exodus', 'vaaykra': 'tanakh-leviticus', 'bamidbar': 'tanakh-numbers', 'dvarim': 'tanakh-deuteronomy'}
MEG = {'megilat_ester': 'tanakh-esther', 'megilat_rut': 'tanakh-ruth', 'shir_hashirim': 'tanakh-song-of-songs'}
EY = {'gitin_new': 'gittin', 'hagiga': 'chagigah', 'ktubot': 'ketubot', 'nedarim': 'nedarim', 'sanhedrin': 'sanhedrin', 'shbat': 'shabbat', 'taanit': 'taanit', 'yevamot': 'yevamot', 'nazir': 'nazir'}
OC, YD = 'halakhah-shulchan-arukh-orach-chayim', 'halakhah-shulchan-arukh-yoreh-de-ah'
HAL = {**{k: OC for k in 'brura_shulhan_aruch hashkamat_hboker tzizit tfilin tfilla brachot rosh_hodesh_k.levana yomtov pessach_sfirat_haaomer sfirat_haomer ben_hametzarim_vetisaah_beav ymim_noraim sukot chnuca purim tu_bishvat shabat'.split()},
       **{k: YD for k in 'basar_behalav kashrut ribit chala maasrot kibud_horim avelut yore_deah'.split()}}
OTHER = [('שפתי חיים לרב פרידלנדר', 'mahshava/sifte_chaaim_fridlander/'), ('הלכות שמירת הלשון', 'halacha/shmirat_halashon'), ('הלכות שביעית', 'halacha/halacha_shviait'), ('אמונה וביטחון', 'musar/emuna_ubytachon'), ('סיפורים על גדולי ישראל', 'musar/sipurim_all_gdole_israel'),
         ('ימים נוראים', 'parashat_shavuaa/moaadim/rosh-hashana'), ('יום הכיפורים', 'parashat_shavuaa/moaadim/yom-kipur'), ('סוכות', 'parashat_shavuaa/moaadim/sukot'), ('חנוכה', 'parashat_shavuaa/moaadim/hanuka'), ('ט״ו בשבט', 'parashat_shavuaa/moaadim/tubishvat'), ('פורים', 'parashat_shavuaa/moaadim/purim'),
         ('הגדה של פסח ופסח', 'parashat_shavuaa/moaadim/hagada'), ('הגדה של פסח ופסח', 'parashat_shavuaa/moaadim/pesah'), ('ספירת העומר ושבועות', 'parashat_shavuaa/moaadim/sfirat'), ('ספירת העומר ושבועות', 'parashat_shavuaa/moaadim/shavuot'), ('בין המצרים ותשעה באב', 'parashat_shavuaa/moaadim/ben-hametzarim')]
def more(d, t):   # -> (work, section or [from, to] or 0) for the series added on 26.12.2026
    x = re.sub('["\'׳]', '', t); num = lambda s: gem(s) if ok(s) else 0
    if d.startswith('parashat_shavuaa/'):
        if re.match('מ?הידברות|נמסר ברשת', t): return None   # recorded for others
        for k, w in MEG.items():
            if d.endswith(k): return w, 0
        m = re.search(r'/\d\d?sefer[-_](bereshit|shmot|vaaykra|bamidbar|dvarim)/(\d\d)', d)
        if not m: return None
        w = BOOK[m[1]]; pr = PARSHA[w].split(); n = int(m[2])
        if not 1 <= n <= len(pr): return w, 0
        a, b = map(int, pr[n - 1].split('-'))
        if 'humash' in d:
            v = [num(y) for z in re.findall(r'(?:פרקים|מפרק|פרק)\s+((?:[א-ת]{1,2}(?:\s*-\s*)?)+)(?![א-ת])', x) for y in re.findall('[א-ת]{1,2}', z)]; v = [y for y in v if a <= y <= b]
            if v: return w, ([min(v), b if 'סוף הפרשה' in t or 'סיום הפרשה' in t and 'פסוקים' not in t else max(v)])
        return w, [a, b]
    if d.startswith('en_yacov/'):
        k = d.split('en_yacov_', 1)[1].split('/')[0]; w = 'bavli-' + EY[k] if k in EY else None
        if not w: return None
        m = re.search(r'(?:דפים|דף)\s+([א-ת]{1,4})(?:\s*-\s*([א-ת]{1,4}))?', x); return w, ([num(m[1]), num(m[2] or m[1])] if m and num(m[1]) else 0)
    if d.startswith('halacha/'):
        w = next((HAL[k] for k in HAL if d.split('/')[1].endswith(k) or ('_' + k) in d.split('/')[1]), None)
        if not w: return None
        m = re.search(r'סימ(?:ן|נים)\s+([א-ת]{1,4})(?:\s*-\s*([א-ת]{1,4}))?(?:\s*-\s*([א-ת]{1,4}))?(?![א-ת])', x); v = [num(y) for y in (m.groups() if m else []) if y]
        if v and v[0]:
            e = [y for y in v if y >= v[0]] or v[:1]; e = max(e); return w, [v[0], e if e - v[0] < 30 else v[0]]
        return w, 0
    if d == 'mahshava/ruaach_haaim': return 'mishnah-pirkei-avot', perek(t, 6, '')
def perek(t, n, multi):
    x = re.sub('["\'׳]', '', t); m = re.search(r'(?:פרק|פרקים)\s+([א-ת]{1,4})(?![א-ת])', x)
    if not m and multi: m = re.search(multi + r'\s+([א-ת]{1,4})(?![א-ת])', x)
    return gem(m[1]) if m and ok(m[1]) and 1 <= gem(m[1]) <= n else 0
def pick(u, ts):   # prefer the title whose number is the number in the file name
    n = re.search(r'0*(\d+)\.mp3$', u, re.I); n = int(n[1]) if n else 0
    for a in ts:
        if any(ok(w) and gem(w) == n for w in re.findall('(?:פרק|דף) ([א-ת]{1,4})(?![א-ת])', re.sub('["\'׳]', '', clean(a)))): return a
    return ts[0]
D = {u: pick(u, ts) for u, ts in ALL.items()}
FIRST = {}   # folder -> masechta, from the titles that name both
for u, a in D.items():
    m = re.search(r'מסכת\s+(.+?)\s*-?\s*דף\s+[א-ת]', clean(a)); d = u[len(B):].rsplit('/', 1)[0]
    if m and d.startswith('gmara/') and BAV.get(m[1].strip(' -')): FIRST[d] = BAV[m[1].strip(' -')]
out = {}; others = {}; none = collections.Counter()
for u, a in sorted(D.items()):
    if not u.startswith(B): continue
    p = u[len(B):]; d = p.rsplit('/', 1)[0]; t = clean(a); w = W.get(d)
    if '/tanach_tre_asar/' in d:
        k = re.sub('^[0-9_]+', '', d.rsplit('/', 1)[1]); w = {'hosheaa': 'tanakh-hosea', 'yoel': 'tanakh-joel', 'aamos': 'tanakh-amos', 'ovadyaa': 'tanakh-obadiah', 'michaa': 'tanakh-micah', 'nahum': 'tanakh-nahum', 'havakuk': 'tanakh-habakkuk', 'tsefanya': 'tanakh-zephaniah', 'chagay': 'tanakh-haggai', 'zecharia': 'tanakh-zechariah', 'malaachi': 'tanakh-malachi'}.get(k)
    if d.endswith('mishna_zavin'): w = 'mishnah-zavim'
    elif 'pirke_avot' in d: w = 'mishnah-pirkei-avot'
    elif d == 'tanach_en/tanach_shir_hashirim': w = 'tanakh-song-of-songs'
    elif d.startswith('mishnayot/'):
        m = re.search(r'מסכת\s+([א-ת]+(?: (?:שני|השנה|קמא|מציעא|בתרא|זרה|קטן|יום))?)', t) or re.search(r'משנה\s+(אהלות|זבים)', t) or re.search(r'(?:פרקי|מסכת)\s+(אבות)', t); w = (MISH.get(m[1]) or MISH.get(ALT.get(m[1]))) if m else None
        w = w or next((o for o in out if out[o].get('dir') == d), None)
    if d.startswith('gmara/'):
        m = re.search(r'(?:מסכת\s+)?((?:ראש השנה|מועד קטן|עבודה זרה|בבא (?:קמא|מציעא|בתרא))|[א-ת]+)(?=\s*-?\s*(?:דף|$))', t.replace('דף היומי', '')); w = BAV.get(m[1]) if m else None
        w = w or next((o for o in out if out[o].get('dir') == d), None) or (FIRST.get(d))
    s2 = None
    if not w:
        r = more(d, t)
        if r: w, s2 = r
    if not w and not re.match('מ?הידברות|נמסר ברשת', t):
        o = next((n for n, q in OTHER if d.startswith(q)), None)
        if o: others.setdefault(o, []).append([N.rewrite(t)[0], p, 0]); continue
    if not w or w not in cat: none[d] += 1; continue
    by_perek = w.startswith(('tanakh-', 'mishnah-')) ; secs = cat[w]['secs']; he = {'tanakh-isaiah': 'ישעיה', 'tanakh-jeremiah': 'ירמיה', 'tanakh-ecclesiastes': 'קוהלת'}.get(w, cat[w]['he'])
    s = perek(t, len(secs), he) if by_perek else 0
    if w.startswith('bavli-'):
        m = re.search(r'דף\s+([א-ת]{1,4})(?![א-ת])', re.sub('["\'׳]', '', t.replace('דף היומי', ''))); s = gem(m[1]) if m and ok(m[1]) and any(x[:-1] == str(gem(m[1])) for x in secs) else 0
    if s2 is not None: s = s2
    title, _ = N.rewrite(t); title = re.sub(r'^דף היומי\s*-?\s*', '', title); title = re.sub('י-ה(?![א-ת])', N.L(N.KUF, N.HE), title); title = re.sub('(?<![א-ת])([ובכלמש]?)א-ל(?![א-ת])', r'\1' + N.L(N.KUF, N.LAMED), title); title = re.sub('(?<![א-ת])([ובכלמש]?)ה"(?= )', r"\1ד'", title)
    title = re.sub("(?<![א-ת])([ובכלמש]?)ה'(?!\\d)", r"\1ד'", title) if not by_perek else title
    out.setdefault(w, dict(he=cat[w]['he'], dir=d, all=[]))['all'].append([title, p, s])
for w, x in out.items():
    x.pop('dir'); x['first'] = cat[w]['secs'][0]; n = len(cat[w]['secs']); got = {k for i in x['all'] for k in (range(i[2][0], i[2][1] + 1) if isinstance(i[2], list) else [i[2]])} - {0}
    if w.startswith(('tanakh-', 'mishnah-')): print(w, len(x['all']), 'files; sections with a shiur', len(got), 'of', n, 'missing', sorted(set(range(1, n + 1)) - got)[:12])
    elif w.startswith('bavli-'):
        ds = {int(y[:-1]) for y in cat[w]['secs']}; print(w, len(x['all']), 'files; dapim', len(got), 'of', len(ds), 'missing', sorted(ds - got)[:12])
    else: print(w, len(x['all']), 'files')
for n_, x_ in others.items(): out['_' + n_] = dict(he=n_, all=x_)
out = dict(sorted(out.items(), key=lambda kv: (kv[0].split('-')[0], cat.get(kv[0], {}).get('order') or 0)))
for x in out.values():   # shorter file: folders once, items [title, file, section, folder number]
    x['dirs'] = sorted({i[1].rsplit('/', 1)[0] for i in x['all']}); x['all'] = [[i[0], i[1].rsplit('/', 1)[1], i[2]] + ([x['dirs'].index(i[1].rsplit('/', 1)[0])] if len(x['dirs']) > 1 else []) for i in x['all']]
D_ = 'public/series'; os.makedirs(D_, exist_ok=True)
# a recording that is live stays, also when a crawl does not find its page again (26.12.2026: 38 were missed)
have = {x['dirs'][i[3] if len(i) > 3 else 0] + '/' + i[1] for x in out.values() for i in x['all']}
keys, n_other = {}, 0
for k in out: keys['other-%d' % n_other if k.startswith('_') else k] = k; n_other += k.startswith('_')
old_index = json.load(open('public/series-index.json'))
for key, v in old_index.items():
    if len(v) > 3: continue
    o = json.load(open(f'{D_}/{key}.json')); k = next((k for k, x in out.items() if x['he'] == v[0]), None)
    for i in o['all']:
        d = o['dirs'][i[3] if len(i) > 3 else 0]
        if d + '/' + i[1] in have: continue
        x = out.setdefault(k or key, {'he': v[0], 'dirs': [], 'all': []})
        if v[2]: x['first'] = v[2]
        if d not in x['dirs']: x['dirs'].append(d)
        x['all'].append([i[0], i[1], i[2], x['dirs'].index(d)]); have.add(d + '/' + i[1])
keep = {k: v for k, v in json.load(open('public/series-index.json')).items() if len(v) > 3}   # series of other speakers (build_klein.py)
for f in os.listdir(D_):
    if f[:-5] not in keep: os.remove(os.path.join(D_, f))
idx = dict(keep)
for k, x in out.items():   # one small file for each sefer, and an index
    key = k if not k.startswith('_') else 'other-%d' % sum(z.startswith('other-') for z in idx); idx[key] = [x['he'], len(x['all']), x.get('first', '')]
    json.dump({'dirs': x['dirs'], 'all': x['all']}, open(f'{D_}/{key}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump(idx, open('public/series-index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'seforim', sum(len(x['all']) for x in out.values()), 'files; not placed:', none.most_common(60))
