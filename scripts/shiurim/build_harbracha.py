"""Build public/hb/<work>.json and public/hb/index.json: Hebrew shiurim of Yeshivat Har Bracha, tied to the place on our site. Links only.
License, read 27.12.2026 in the footer and the page data of https://yhb.org.il/ : "התוכן באתר ישיבת הר ברכה מופץ תחת רישיון CC BY 4.0" (credit to the yeshiva and the rav).
Source list: the site's own public list, https://yhb.org.il/wp-json/wp/v2/media?media_type=audio (hb_audio.json). Usage: build_harbracha.py hb_audio.json catalog.json
index {work: [name, number, first section]}, "_rav": names; file: [[title, file, section | [from, to] | 0, rav number, minutes], ...] under https://cdn1.yhb.org.il/uploads/ """
import sys, json, re, html, os, collections, urllib.parse
A = json.load(open(sys.argv[1])); cat = {b['id']: b for b in json.load(open(sys.argv[2]))['books']}; B = 'https://cdn1.yhb.org.il/uploads/'
VAL = dict(zip('אבגדהוזחטיכלמנסעפצקרשת', [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400])); gem = lambda s: sum(VAL.get(c, 0) for c in s)
def ok(s): v = [VAL.get(c, 0) for c in s]; return all(v) and (s[-2:] in ('טו', 'טז') or all(a > b for a, b in zip(v, v[1:])))
q = lambda t: re.sub('["\'׳״]', '', t)
BAV = {q(b['he']): i for i, b in cat.items() if re.fullmatch('bavli-[a-z-]+', i) and b['secs'][0] in ('2a', '25b') and b.get('type') != 'mishnah'}
BAV.pop('שקלים', None); BAV['שקלים'] = 'yerushalmi-shekalim'; BAV['כתובת'] = BAV['כתובות']
MISH = {q(b['he']).replace('משנה ', '').strip(): i for i, b in cat.items() if b['cat'] == 'Mishnah' and str(b.get('group')).startswith('Seder')}
for a, b in {'מידות': 'מדות', 'נידה': 'נדה', 'עוקצין': 'עוקצים', 'מקוואות': 'מקואות', 'ידיים': 'ידים', 'קנים': 'קינים', 'אוהלות': 'אהלות', 'אהלות': 'אהילות', 'ערכין': 'ערכים', 'מכשירין': 'מכשירים', 'עדויות': 'עדיות', 'פרקי אבות': 'אבות', 'אבות': 'פרקי אבות'}.items():
    for x, y in ((a, b), (b, a)):
        if x not in MISH and y in MISH: MISH[x] = MISH[y]
TAN = {q(b['he']): i for i, b in cat.items() if b['cat'] == 'Tanakh' and b.get('group') in ('Torah', 'Prophets', 'Writings')}
for a, b in {'ישעיהו': 'ישעיה', 'ירמיהו': 'ירמיה', 'תהילים': 'תהלים', 'קהלת': 'קוהלת', 'שמואל א': 'שמואל א׳'}.items():
    for x, y in ((a, b), (b, a)):
        if q(x) not in TAN and q(y) in TAN: TAN[q(x)] = TAN[q(y)]
PEN = {'פסח': 'pesach', 'ברכות': 'berakhot'}
CH = [('tanakh-genesis', 'בראשית נח לך_לך וירא חיי_שרה תולדות ויצא וישלח וישב מקץ ויגש ויחי', '1-6 6-11 12-17 18-22 23-25 25-28 28-32 32-36 37-40 41-44 44-47 47-50'), ('tanakh-exodus', 'שמות וארא בא בשלח יתרו משפטים תרומה תצוה כי_תשא ויקהל פקודי', '1-6 6-9 10-13 13-17 18-20 21-24 25-27 27-30 30-34 35-38 38-40'),
      ('tanakh-leviticus', 'ויקרא צו שמיני תזריע מצורע אחרי_מות קדושים אמור בהר בחוקותי', '1-5 6-8 9-11 12-13 14-15 16-18 19-20 21-24 25-26 26-27'), ('tanakh-numbers', 'במדבר נשא בהעלותך שלח קרח חקת בלק פנחס מטות מסעי', '1-4 4-7 8-12 13-15 16-18 19-22 22-25 25-30 30-32 33-36'),
      ('tanakh-deuteronomy', 'דברים ואתחנן עקב ראה שופטים כי_תצא כי_תבוא ניצבים וילך האזינו וזאת_הברכה', '1-3 3-7 7-11 11-16 16-21 21-25 26-29 29-30 31-31 32-32 33-34')]
PAR = {n.replace('_', ' '): (w, list(map(int, r.split('-')))) for w, ns, rs in CH for n, r in zip(ns.split(), rs.split())}
SPELL = {'תצווה': 'תצוה', 'חוקת': 'חקת', 'נצבים': 'ניצבים', 'שלח לך': 'שלח', 'ניצבים ילך': 'ניצבים', 'אחרי': 'אחרי מות', 'בחקותי': 'בחוקותי', 'כי תשא': 'כי תשא'}
def rng(s):
    v = [gem(x) for x in re.findall('[א-ת]{1,3}', s) if ok(x)]; return (v[0] if len(v) == 1 else [min(v), max(v)] if v and max(v) - min(v) < 12 else v[0]) if v else 0
def place(t, rav):
    x = q(t).replace('–', '-'); x = re.sub(r'-הרב-.*$', '', x) if re.match('[א-ת]+(-[אב])?-[א-ת]+-הרב', x) else x
    m = re.match(r'\d+-הרב-יונדב-זר-תנך-יומי-יהושע-(\d+)', x)
    if m: return 'tanakh-joshua', int(m[1]), 'יהושע פרק %d' % int(m[1])
    if 'מאור קיים' in rav or not rav and ' דף ' in x:
        x = x.replace('Bekhorot ', 'בכורות דף ').replace('Chullin ', 'חולין דף ').replace('גף', 'דף'); x = re.sub(r'-(\d+)$', lambda z: {'31': 'לא', '32': 'לב', '40': 'מ'}.get(z[1], z[0]), x)
        t = x if 'דף' in x and 'דף' not in t else t.replace('גף', 'דף')
        m = re.match(r'(?:מסכת )?(.+?)\s+דף\s+([א-ת]{1,3})(?:\s*-\s*([א-ת]{1,3}))?', x) or re.match(r'הקדמה למסכת (.+)()()', x)
        if m and BAV.get(m[1].strip()):
            w = BAV[m[1].strip()]; return w, 0 if w.startswith('yerushalmi') or not m[2] else rng(m[2] + ('-' + m[3] if m[3] else '')), t
        return None
    if 'ארונס' in rav:
        m = re.match(r'(.+?)\s+([א-ת]{1,2}(?:\s*-\s*[א-ת]{1,2})?)(?:\s.*|,.*)?$', x); w = m and MISH.get(m[1].strip()); return (w, rng(m[2]), t) if w else None
    if 'פרש' in x[:4]:
        n = re.sub(r'^פרש(?:ת|ות)[\s-]*', '', x).split(',')[0].strip(); L = [n] if n in PAR or n in SPELL else [y for y in re.split(r'\s*-\s*|\s+(?=מסעי|וילך|קדושים|פקודי|מצורע|בחוקותי|בלק)', n)]
        L = [PAR.get(SPELL.get(y.strip(), y.strip())) for y in L]
        if L and all(L): return L[0][0], [L[0][1][0], L[-1][1][1]], t
        return None
    if any(r in rav for r in ('יונדב', 'כחלון', 'וייץ', 'יואיר')):
        y = x.replace('-', ' ') if re.match('[א-ת]+(-[אב])?-[א-ת]+$', x) else x
        for n in sorted(TAN, key=len, reverse=True):
            if re.match(re.escape(n) + r'(?=[\s,]|$)', y):
                r = rng(re.split('פסוק', y[len(n):])[0].split(',')[0] or y[len(n):].lstrip(', ').split(',')[0]) if y[len(n):].strip(', ') else 0
                k = len(cat[TAN[n]]['secs']); hi = r[1] if isinstance(r, list) else r; return TAN[n], r if hi <= k else 0, t
        return None
    if 'מלמד' in rav and ('אורחות' in x or re.match(r'שער ה', x)):
        return 'musar-orchot-tzadikim', 0, re.sub(r'^\d+-הרב-אליעזר-מלמד-אורחות-צדיקים-תשעד-', '', t).replace('-', ' ')
    if 'שבח' in rav and re.match(r'שער|הקדמה', x) and 'תפארת' not in x: return 'jewishthought-duties-of-the-heart', 0, t
    if 'שבח' in rav and x.startswith('תפארת ישראל'): return 'jewishthought-tiferet-yisrael', 0, t
    if 'גלון' in rav and x.startswith('נתיב '): return 'jewishthought-netivot-olam', 0, t
    m = re.match(r'(פסח|ברכות) ([א-ת]{1,2}), ', x)
    if m and not rav: return 'halakhah-peninei-halakhah-' + PEN[m[1]], rng(m[2]), 'פניני הלכה, ' + t
NAME = {'הר יונדב זר': 'הרב יונדב זר', 'הרב יונדב': 'הרב יונדב זר', 'הרב יואיר וייץ': 'הרב יאיר וייץ'}
DEAD = set(json.load(open(sys.argv[3]))) if len(sys.argv) > 3 else set()   # files that do not answer
out = collections.defaultdict(list); ravs = []; none = collections.Counter(); ex = collections.defaultdict(list); seen = set()
for a in A:
    t = re.sub(r'\s+', ' ', html.unescape(urllib.parse.unquote(a['title']['rendered']))).strip(); m = a['media_details']; rav = (m.get('artist') or '').strip(); rav = NAME.get(rav, rav)
    r = place(t, rav) if a['source_url'].startswith(B) and a['source_url'][len(B):] not in DEAD else None
    if not r or r[0] not in cat: none[rav] += 1; ex[rav].append(t); continue
    if r[0] == 'tanakh-joshua' and not rav: rav = 'הרב יונדב זר'
    w, s, t = r; sec = m.get('length'); sec = int(sec) if str(sec or '').isdigit() else 0
    if not sec and re.fullmatch(r'[\d:]+', str(m.get('length_formatted') or '')): 
        for p in m['length_formatted'].split(':'): sec = sec * 60 + int(p)
    k = (w, q(t), rav, m.get('filesize'))
    if k in seen: continue
    seen.add(k); rav = rav or ('קריאת הספר' if 'peninei' in w else 'ישיבת הר ברכה')
    if rav not in ravs: ravs.append(rav)
    out[w].append([t, a['source_url'][len(B):], s, ravs.index(rav), round(sec / 60)])
o = 'public/hb'; os.makedirs(o, exist_ok=True); idx = {'_rav': ravs}; lo = lambda i: (i[2][0] if isinstance(i[2], list) else i[2])
for w, l in sorted(out.items(), key=lambda kv: (kv[0].split('-')[0], cat[kv[0]].get('order') or 0)):
    l.sort(key=lambda i: (lo(i), i[0])); idx[w] = [cat[w]['he'], len(l), cat[w]['secs'][0]]; json.dump(l, open(f'{o}/{w}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    got = {n for i in l for n in (range(i[2][0], i[2][1] + 1) if isinstance(i[2], list) else [i[2]])} - {0}; S = {int(m[0]) for x in cat[w]['secs'] for m in [re.match(r'\d+', x)] if m}
    print(w, len(l), 'no place', sum(i[2] == 0 for i in l), 'covered', len(got & S), 'of', len(S), 'outside', sorted(got - S)[:5], 'missing', sorted(S - got)[:8])
json.dump(idx, open(f'{o}/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(sum(map(len, out.values())), 'recordings on', len(out), 'seforim; left out', sum(none.values())); 
for r, l in ex.items(): print(r, len(l), l[:7])
