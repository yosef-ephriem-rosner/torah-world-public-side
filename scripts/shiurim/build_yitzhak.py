"""Rabbi Yitzhak Grossman, his shiurim other than Halachos of the Daf, in English, on archive.org. Builds public/yg/ (links only, files unchanged)
and the list docs/shiurim/yitzhak_grossman.json (title, license, place of every item). A place is taken only from the item's own title; no clear place = Shiurim page only.
Usage: python3 fetch_yitzhak.py CACHE; python3 build_yitzhak.py CACHE catalog.json"""
import collections, glob, html, json, os, re, sys, urllib.parse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../divine_name')); import names as N
C = sys.argv[1]; cat = {b['id']: b for b in json.load(open(sys.argv[2]))['books']}
S = json.load(open(C + '/search.json'))['response']['docs']
S = {x['identifier']: x for x in S if x.get('creator') == 'Yitzhak'}
meta = {i: json.load(open(f'{C}/meta/{i}.json')) for i in S if os.path.exists(f'{C}/meta/{i}.json')}
# proof: the accounts that uploaded the items his own feeds link to
linked = set(re.findall(r'archive\.org/(?:download|details|embed)/([A-Za-z0-9._\-%]+)', open(C + '/reading-responsa.xml').read() + open(C + '/parashah-explorations.xml').read()))
linked = {urllib.parse.unquote(i) for i in linked}
acc = collections.Counter(meta[i]['m']['uploader_hash'] for i in linked if i in meta)
assert acc, 'no item of the feeds found'
HIS = {a for a, n in acc.items() if n == max(acc.values())}
print('items the feeds link to, in this list:', sum(acc.values()), '; uploading accounts among them:', sorted(acc.values(), reverse=True), '; items of that account:', sum(m['m']['uploader_hash'] in HIS for m in meta.values()))
# ---- places
PR = {'tanakh-genesis': ('Bereishis:1-6 Noach|Noah:6-11 Lech-Lecha:12-17 Vayera|Vayeira:18-22 Hayei-Sarah|Haye-Sarah|Chayei-Sarah:23-25 Toldos:25-28 Vayeitzei|Vayeze|Vayetze:28-32 Vayishlah|Vayishlach:32-36 Vayeshev|Vayeishev|VaYeishev:37-40 Mikeitz|Mikez|Miketz:41-44 Vayigash:44-47 Vayehi|Vayechi:47-50'),
      'tanakh-exodus': 'Shemos:1-6 Vaeira|VaEra|Vaera:6-9 Bo:10-13 Beshalah|BeShalah|Beshalach:13-17 Yisro:18-20 Mishpatim:21-24 Terumah:25-27 Tetzaveh|Tezaveh:27-30 Ki-Sisa|Ki-Sissa:30-34 Vayakheil|Vayakhel:35-38 Pekudei:38-40',
      'tanakh-leviticus': 'Vayikra:1-5 Tzav|Zav:6-8 Shemini:9-11 Tazria:12-13 Metzora|Mezora:14-15 Aharei-Mos|Ahare-Mos|Acharei-Mos:16-18 Kedoshim:19-20 Emor:21-24 Behar:25-26 Behukosai|Bechukosai:26-27',
      'tanakh-numbers': 'Bamidbar|Bemidbar:1-4 Naso:4-7 Behaaloscha|Behaalosecha:8-12 Shelah|Shelach:13-15 Korah|Korach:16-18 Hukas|Chukas:19-22 Balak:22-25 Pinehas|Pinhas|Pinchas|Phinehas:25-30 Matos:30-32 Masei:33-36',
      'tanakh-deuteronomy': 'Devarim:1-3 Vaeshanan|Vaeshhanan:3-7 Eikev:7-11 Reeh:11-16 Shoftim:16-21 Ki-Seitzei|Ki-Seizei|Ki-Seze:21-25 Ki-Savo:26-29 Nitzavim|Nizavim:29-31 Vayeilech:31-31 Haazinu:32-32 Vezos-Haberachah:33-34'}
norm = lambda s: re.sub(r"['’]", '', s).lower().replace('-', ' ').strip()
PARSHA = {}
for w, s in PR.items():
    for names, a, b in re.findall(r'([^ :]+):(\d+)-(\d+)', s):
        for n in names.split('|'): PARSHA[norm(n)] = (w, int(a), int(b))
def parsha(t):
    m = re.match(r'(?:Parashas )?([^:]+?)\s*:', t)
    if not m: return None
    s = norm(m[1].replace('/', ' '))
    if s in PARSHA: return PARSHA[s]
    words = s.split()   # a double parashah: both halves must be names, in the same sefer
    for k in range(1, len(words)):
        a, b = PARSHA.get(' '.join(words[:k])), PARSHA.get(' '.join(words[k:]))
        if a and b and a[0] == b[0]: return a[0], a[1], b[2]
    return None
MAS = {'Berachos': 'berakhot', 'Sucah': 'sukkah', 'Sukkah': 'sukkah', 'Bezah': 'beitzah', 'Beitzah': 'beitzah', 'Pesahim': 'pesachim', 'Yoma': 'yoma', 'Kesuvos': 'ketubot', 'Nedarim': 'nedarim', 'Gittin': 'gittin', 'Kidushin': 'kiddushin', 'Yevamos': 'yevamot',
       'Sanhedrin': 'sanhedrin', 'Shevuos': 'shevuot', 'Bava Kama': 'bava-kamma', 'Bava Mezia': 'bava-metzia', 'Bava Basra': 'bava-batra', 'Nidah': 'niddah', 'Shabbas': 'shabbat', 'Eruvin': 'eruvin'}
CM = 'halakhah-shulchan-arukh-choshen-mishpat'
def place(t):
    """-> (kind, [[work, from, to, amud]]); from 0 = the whole sefer"""
    p = parsha(t)
    if p: return 'parashah', [[p[0], p[1], p[2], '']]
    if t.startswith('Yehoshua'):
        r = re.findall(r'(?<![\d:-])(\d{1,2}):\d+(?:-(?:(\d{1,2}):)?\d+)?', t)
        ch = {int(x) for pair in r for x in pair if x}
        ch |= {int(x) for x in re.findall(r'^Yehoshua:? (\d{1,2}):', t)}
        return 'yehoshua', [['tanakh-joshua', min(ch), max(ch), '']] if ch and max(ch) <= 24 else []
    kind = 'haburah' if re.match(r'(M?ini[- ])?[Hh]aburah\b', t) else 'other'
    m = re.match(r'(?:Mini[- ])?[Hh]aburah:? (?:HM|CM) (\d+):', t)
    if m and 1 <= int(m[1]) <= 427: return 'haburah', [[CM, int(m[1]), int(m[1]), '']]
    m = re.match(r'(?:(?:Mini[- ])?[Hh]aburah:? )?(%s)\b:?(?: (\d{1,3})([ab])?\b)?' % '|'.join(MAS), t)
    if m and (kind == 'haburah' or m[2] or re.match(r'(Sucah|Yevamos):', t)):
        w = 'bavli-' + MAS[m[1]]; d = int(m[2] or 0); a = m[3] or ''
        x = re.match(r'[^:]*:[^:]*: (\d{2,3})([ab]):', t)          # "Yevamos: Ha'Ishah Basra: 122a: ..."
        if not d and x: d, a = int(x[1]), x[2]
        secs = cat[w]['secs']
        if d and not any(s[:-1] == str(d) and s.endswith(a) for s in secs): d, a = 0, ''
        return ('haburah' if kind == 'haburah' else 'gemara'), [[w, d, d, a]]
    if kind == 'other' and re.match(r'(Shut\b|She.eilas\b|.*#\d|.*\b(OH|YD|EH|HM):? ?#?\d)', t) and not re.match(r'(Orhos Haim|ESHTS|Shivti)', t): kind = 'responsa'
    return kind, []
# ---- items
LIC = {f'creativecommons.org/licenses/{k}/{v}/': f'{k.upper()} {v}' for k in ('by', 'by-sa', 'by-nd', 'by-nc', 'by-nc-sa', 'by-nc-nd') for v in ('2.5', '3.0', '4.0')}
left = collections.defaultdict(list); items = []; seen = {}
def secs_of(v):
    v = str(v or '')
    try: return int(float(v)) if ':' not in v else sum(int(float(x)) * 60 ** n for n, x in enumerate(reversed(v.split(':'))))
    except ValueError: return 0
for i, s in sorted(S.items(), key=lambda kv: (kv[1].get('date') or '', kv[0])):
    title = re.sub(r'\s+', ' ', html.unescape(s.get('title') or '')).strip()
    if i not in meta: left['no item record'].append(i); continue
    m = meta[i]
    if m['m']['uploader_hash'] not in HIS: left['uploaded by another account'].append(i); continue
    lic = re.sub(r'^https?://', '', m['m'].get('licenseurl') or '')
    if lic not in LIC: left['no Creative Commons license (%s)' % (lic or 'none')].append(i); continue
    if m.get('dark'): left['item closed'].append(i); continue
    if re.match(r'(?i)halachos of the daf|shabbas:? \d+-\d+|.*\(halachos of the daf\)', title): left['Halachos of the Daf (live already)'].append(i); continue
    F = [f for f in m['f'] if f['name'].lower().endswith('.mp3') and not f.get('private')]
    orig = [f for f in F if f.get('source') == 'original']; F = orig or F
    if not F: left['no open MP3 file'].append(i); continue
    shown = N.rewrite(title)[0]
    if shown != title: print('holy name changed in a title:', i)
    kind, at = place(title)
    at = [a for a in at if a[0] in cat]
    got = []   # one item can hold the same subject given in two or three places: each sound file is a recording
    for f in sorted(F, key=lambda f: f['name']):
        length = secs_of(f.get('length'))
        keys = [f.get('md5'), (f.get('size'), f.get('length'))]
        if any(k in seen for k in keys) or length and any(abs(length - g) <= 1 for g in got): left['same recording uploaded twice (file)'].append(i); continue
        for k in keys: seen[k] = i
        got.append(length)
        date = (s.get('date') or '')[:10]
        m2 = re.search(r'(20[12]\d)(0[1-9]|1[0-2])([0-2]\d|3[01])', f['name'])
        if len(F) > 1 and m2: date = '-'.join(m2.groups())
        items.append(dict(id=i, t=shown, f=f['name'], d=date, s=length, l=LIC[lic], kb=round(int(f.get('size') or 0) / 1024), k=kind, at=at))
# ---- files for the site: [title, item, file, date, seconds, license, kb]
os.makedirs('public/yg', exist_ok=True)
for old in glob.glob('public/yg/*.json'): os.remove(old)
row = lambda x: [x['t'], x['id'], x['f'], x['d'], x['s'], x['l'], x['kb']]
dump = lambda o, p: json.dump(o, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
W = {}
for x in items:
    for w, a, b, am in x['at']: W.setdefault(w, []).append(row(x) + [a, b, am])
for w, l in W.items():
    l.sort(key=lambda r: (r[7], r[8], r[3], r[0])); dump(l, f'public/yg/{w}.json')
dump({w: [cat[w]['he'], len(l), cat[w]['secs'][0]] for w, l in sorted(W.items())}, 'public/yg/index.json')
# the list for the Shiurim page and the download page: each row ends with the group and the sefer
dump([row(x) + [x['k'], x['at'][0][0] if x['at'] else ''] for x in items], 'public/yg/all.json')
dump({'account_proof': 'uploading account of the items that his podcast feeds link to', 'items': [dict(id=x['id'], title=x['t'], date=x['d'], license=x['l'], kind=x['k'], place=x['at']) for x in items],
      'left_out': {k: v for k, v in left.items()}}, 'docs/shiurim/yitzhak_grossman.json')
print('items in the search:', len(S), 'items kept:', len({x['id'] for x in items}), 'recordings:', len(items))
print('kinds:', collections.Counter(x['k'] for x in items))
print('placed by kind:', collections.Counter(x['k'] for x in items if x['at']), 'placed:', sum(bool(x['at']) for x in items))
print('licenses:', collections.Counter(x['l'] for x in items))
print('left out:', {k: len(v) for k, v in left.items()})
print('without date:', sum(not x['d'] for x in items), 'without length:', sum(not x['s'] for x in items))
