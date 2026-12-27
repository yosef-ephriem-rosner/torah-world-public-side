"""Build public/ygb/<work>.json and index.json: Rabbi Yosef Gavriel Bechhofer's English shiurim on the whole Yerushalmi, and on Tosefta Bava Kamma.
Permission: the rav's own answer by mail, 27.12.2026 ("By all means ... I have no kpeidos, post whatever you want however you want"); asked for: beside the text, download of whole masechtos, version without internet.
Files: archive.org items ygb_yerushalmi (his answer: complete) and 0001-ygb-tosefta-bava-kamma. The titles give dapim of the Vilna print; the table daf -> halachah is Sefaria's ("Vilna" in alts of the index).
Usage: build_bechhofer.py FOLDER_WITH_METADATA catalog.json ; file: [[title, address under https://archive.org/download/, [sections] | 0, 0, minutes, kb], ...]"""
import sys, json, re, os, urllib.request, collections
F, cat = sys.argv[1], {b['id']: b for b in json.load(open(sys.argv[2]))['books']}
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'library-research/1.0'}), timeout=50))
M = dict(zip('Berachos Peah Demai Kilayim Sheviis Terumos Maasros Maaser_Sheni Chala Orla Bikkurim Shabbos Eruvin Pesachim Beitza Rosh_Hashana Yuma Sukkah Taanis Megillah Chagigah Moed_Katan Yevamos Kesuvos Sotah Nedarim Nazir Gittin Kiddushin Bava_Kamma Bava_Metzia Bava_Basra Shavuos Makkos Sanhedrin Avodah_Zara Horayos Niddah Shekalim'.split(),
 'Berakhot Peah Demai Kilayim Sheviit Terumot Maasrot Maaser_Sheni Challah Orlah Bikkurim Shabbat Eruvin Pesachim Beitzah Rosh_Hashanah Yoma Sukkah Taanit Megillah Chagigah Moed_Katan Yevamot Ketubot Sotah Nedarim Nazir Gittin Kiddushin Bava_Kamma Bava_Metzia Bava_Batra Shevuot Makkot Sanhedrin Avodah_Zarah Horayot Niddah Shekalim'.split()))
M = {k.replace('_', ' '): v for k, v in M.items()}; M['Chagiga'] = 'Chagigah'; T = {}
def table(m):   # daf -> [first halachah, last halachah], as (perek, halachah)
    if m in T: return T[m]
    c = os.path.join(F, 'vilna_%s.json' % m)
    if not os.path.exists(c): json.dump(get('https://www.sefaria.org/api/v2/index/Jerusalem_Talmud_' + m)['alts']['Vilna'], open(c, 'w'))
    t = {}
    for n in json.load(open(c))['nodes']:
        a = n.get('startingAddress') or '1a'; k = (int(a[:-1]) - 1) * 2 + (a[-1] == 'b')
        for r in n['refs']:
            if r:
                x = r.rsplit(' ', 1)[1]; p, q = (x.split('-') + [''])[:2]; p = [int(y) for y in p.split(':')]; q = [int(y) for y in q.split(':')] if q else p[:]
                e = p[:3 - len(q)] + q if len(q) < 3 else q; d = k // 2 + 1; s0, e0 = tuple(p[:2]), tuple(e[:2]); o = t.get(d); t[d] = [min(o[0], s0), max(o[1], e0)] if o else [s0, e0]
            k += 1
    T[m] = t; return t
out = collections.defaultdict(list); last = None; warn = []
for f in sorted((f for f in json.load(open(F + '/ygb_yerushal.json'))['files'] if f['name'].endswith('.mp3')), key=lambda f: f['name']):
    t = f.get('title', '').replace('Maasros - Siyum - Maaser Sheni 26, 1 - 2', 'Maasros 26, Maaser Sheni 1 - 2').replace('Eruvin 11 -1 2', 'Eruvin 11 - 12')
    parts = re.findall('(%s)?((?:[ ,]*(?:-)? *\\d+[ab]?)*)' % '|'.join(sorted(M, key=len, reverse=True)), re.sub(r'\d+ \w{3} \d{4} \d\d:\d\d|Siyum( Seder \w+| Shas Yerushalmi)?|Hashlomos', '|', t)); hit = []
    for name, nums in parts:
        d = [int(x) for x in re.findall(r'\d+', nums)]
        if name: last = M[name]
        if (name or d) and last: hit.append((last, d))
    if not hit and last: hit = [(last, [])]
    for m, d in hit:
        w = 'yerushalmi-' + m.lower().replace('_', '-'); tb = table(m)
        if w not in cat: warn.append(w); continue
        if len(d) == 2 and d[1] < d[0]: d = [d[0], d[0] + 1] if d[0] in tb else d[1:]
        secs = []
        if d:
            span = [tb[x] for x in range(d[0], d[-1] + 1) if x in tb]
            if span: a, b = min(s[0] for s in span), max(s[1] for s in span); secs = [s for s in cat[w]['secs'] if a <= tuple(map(int, re.match(r'(\d+)\.(\d+)', s).groups())) <= b]
            else: warn.append((t, m, d, max(tb)))
        he = 'Dapim' if len(d) > 1 and d[0] != d[-1] else 'Daf'
        two = ' (this title and %s 33-34 may be exchanged at the source)' % ('Yevamot' if 'ketubot' in w else 'Ketubot') if t in ('Kesuvos 33 - 34', 'Yevamos 33 - 34') else ''   # each stands in the place of the other in the numbering
        out[w].append([f"{m.replace('_', ' ')}, {he.lower()} {'-'.join(map(str, sorted({d[0], d[-1]})))}" + two if d else f"{m.replace('_', ' ')}, recording {f['name'][:3]}", 'ygb_yerushalmi/' + f['name'], secs or 0, 0, round(float(f['length']) / 60), int(f['size']) >> 10])
seen = set()
for f in sorted((f for f in json.load(open(F + '/0001-ygb-tos.json'))['files'] if f['name'].endswith('.mp3')), key=lambda f: f['name']):
    n = re.sub(r'.*tosefta[_ ](?:bava_kamma|bk)[_ ]', '', f['name'])[:-4]; k = (f['length'], )
    if k in seen: continue
    seen.add(k); v = [(int(a), int(b)) for a, b in re.findall(r'(\d+)-(\d+)', n)]; ps = sorted({a for a, b in v})
    out['tosefta-bava-kamma'].append([v, 'Tosefta Bava Kamma ' + ', '.join('%d:%d' % x for x in v) + (' ' + re.search(r'\d([abc])(?:_|$)', n)[1] if re.search(r'\d([abc])(?:_|$)', n) else ''), '0001-ygb-tosefta-bava-kamma/' + f['name'], [str(p) for p in ps], 0, round(float(f['length']) / 60), int(f['size']) >> 10])
L = sorted(out['tosefta-bava-kamma'], key=lambda i: (i[0], i[1])); out['tosefta-bava-kamma'] = [i[1:] for i in L]
o = 'public/ygb'; os.makedirs(o, exist_ok=True); idx = {'_rav': ['Rabbi Yosef Gavriel Bechhofer']}
for w in sorted(out, key=lambda w: (w[0] != 'y', cat[w].get('order') or 0)):
    l = out[w]; idx[w] = [cat[w]['he'].replace('תלמוד ירושלמי ', '').replace('תוספתא', 'תוספתא'), len(l), cat[w]['secs'][0]]; json.dump(l, open(f'{o}/{w}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    got = {s for i in l for s in (i[2] or [])}; m = {v: k for k, v in M.items()}; print(w, len(l), 'no place', sum(not i[2] for i in l), 'sections', len(got), 'of', len(cat[w]['secs']), 'missing', [s for s in cat[w]['secs'] if s not in got][:8], 'last daf in the table', max(T[next(x for x in T if 'yerushalmi-' + x.lower().replace('_', '-') == w)]) if w[0] == 'y' else '', '| last:', l[-1][0])
json.dump(idx, open(f'{o}/index.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(sum(map(len, out.values())), len(out)); print('look at:', warn)
