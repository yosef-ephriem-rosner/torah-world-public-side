"""Build public/series-shiurim.json: Hebrew shiurim of Rav Boaz Shalom (taamu.co.il), tied to the perek on our site. Links only, files unchanged.
Permission, read on the live page 25.12.2026: https://taamu.co.il/?p=146923 (free spreading in any media, unchanged, no payment, source named, direct link).
Source list: the cached pages of taamu_crawl.py. Usage: python3 build_series.py CACHE_DIR catalog.json
{work: {he, all: [[title, path, section or 0], ...]}}; path is under https://upload.taamu.co.il/ . Not taken: the series on Michtav MeEliyahu (family), other speakers."""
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
out = {}; none = collections.Counter()
for u, a in sorted(D.items()):
    if not u.startswith(B): continue
    p = u[len(B):]; d = p.rsplit('/', 1)[0]; t = clean(a); w = W.get(d)
    if '/tanach_tre_asar/' in d:
        k = re.sub('^[0-9_]+', '', d.rsplit('/', 1)[1]); w = {'hosheaa': 'tanakh-hosea', 'yoel': 'tanakh-joel', 'aamos': 'tanakh-amos', 'ovadyaa': 'tanakh-obadiah', 'michaa': 'tanakh-micah', 'nahum': 'tanakh-nahum', 'havakuk': 'tanakh-habakkuk', 'tsefanya': 'tanakh-zephaniah', 'chagay': 'tanakh-haggai', 'zecharia': 'tanakh-zechariah', 'malaachi': 'tanakh-malachi'}.get(k)
    if d.startswith('mishnayot/'):
        m = re.search(r'מסכת\s+([א-ת]+(?: (?:שני|השנה|קמא|מציעא|בתרא|זרה|קטן|יום))?)', t) or re.search(r'משנה\s+(אהלות|זבים)', t); w = (MISH.get(m[1]) or MISH.get(ALT.get(m[1]))) if m else None
        w = w or next((o for o in out if out[o].get('dir') == d), None)
    if d.startswith('gmara/'):
        m = re.search(r'(?:מסכת\s+)?((?:ראש השנה|מועד קטן|עבודה זרה|בבא (?:קמא|מציעא|בתרא))|[א-ת]+)(?=\s*-?\s*(?:דף|$))', t.replace('דף היומי', '')); w = BAV.get(m[1]) if m else None
        w = w or next((o for o in out if out[o].get('dir') == d), None) or (FIRST.get(d))
    if not w or w not in cat: none[d] += 1; continue
    by_perek = w.startswith(('tanakh-', 'mishnah-')) ; secs = cat[w]['secs']; he = {'tanakh-isaiah': 'ישעיה', 'tanakh-jeremiah': 'ירמיה', 'tanakh-ecclesiastes': 'קוהלת'}.get(w, cat[w]['he'])
    s = perek(t, len(secs), he) if by_perek else 0
    if w.startswith('bavli-'):
        m = re.search(r'דף\s+([א-ת]{1,4})(?![א-ת])', re.sub('["\'׳]', '', t.replace('דף היומי', ''))); s = gem(m[1]) if m and ok(m[1]) and any(x[:-1] == str(gem(m[1])) for x in secs) else 0
    title, _ = N.rewrite(t); title = re.sub(r'^דף היומי\s*-?\s*', '', title); title = re.sub('י-ה(?![א-ת])', N.L(N.KUF, N.HE), title); title = re.sub('(?<![א-ת])([ובכלמש]?)א-ל(?![א-ת])', r'\1' + N.L(N.KUF, N.LAMED), title); title = re.sub('(?<![א-ת])([ובכלמש]?)ה"(?= )', r"\1ד'", title)
    title = re.sub("(?<![א-ת])([ובכלמש]?)ה'(?!\\d)", r"\1ד'", title) if not by_perek else title
    out.setdefault(w, dict(he=cat[w]['he'], dir=d, all=[]))['all'].append([title, p, s])
for w, x in out.items():
    x.pop('dir'); x['first'] = cat[w]['secs'][0]; n = len(cat[w]['secs']); got = {i[2] for i in x['all']} - {0}
    if w.startswith(('tanakh-', 'mishnah-')): print(w, len(x['all']), 'files; sections with a shiur', len(got), 'of', n, 'missing', sorted(set(range(1, n + 1)) - got)[:12])
    elif w.startswith('bavli-'):
        ds = {int(y[:-1]) for y in cat[w]['secs']}; print(w, len(x['all']), 'files; dapim', len(got), 'of', len(ds), 'missing', sorted(ds - got)[:12])
    else: print(w, len(x['all']), 'files')
out = dict(sorted(out.items(), key=lambda kv: (kv[0].split('-')[0], cat[kv[0]].get('order') or 0)))
for x in out.values():   # shorter file: folders once, items [title, file, section, folder number]
    x['dirs'] = sorted({i[1].rsplit('/', 1)[0] for i in x['all']}); x['all'] = [[i[0], i[1].rsplit('/', 1)[1], i[2]] + ([x['dirs'].index(i[1].rsplit('/', 1)[0])] if len(x['dirs']) > 1 else []) for i in x['all']]
json.dump(out, open('public/series-shiurim.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'seforim', sum(len(x['all']) for x in out.values()), 'files; not placed:', none.most_common(60))
