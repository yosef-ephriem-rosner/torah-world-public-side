"""Build public/toras-avigdor.json: booklets of Toras Avigdor (Rav Avigdor Miller zt"l) for every parsha. Links to their own PDF files, unaltered.
Permission in writing from Toras Avigdor, 27.12.2026: "you may absolutely share our material on your site, as long as it is unaltered & attributed to Toras Avigdor."
Usage: build_toras_avigdor.py LIST.json [DEAD.json] (list: list_toras_avigdor.py). Out: {name: [Hebrew name, work, from perek, to perek, [[kind, year, address], ...]]}; kind: en, enj (children), yi, yij, hej (the files with a plain Hebrew name are Yiddish: looked at, 27.12.2026)"""
import sys, json, re, urllib.parse, collections
L = json.load(open(sys.argv[1])); DEAD = set(json.load(open(sys.argv[2]))) if len(sys.argv) > 2 else set()
CH = [('tanakh-genesis', 'Bereishis Noach Lech_Lecha Vayera Chayei_Sarah Toldos Vayeitzei Vayishlach Vayeishev Mikeitz Vayigash Vayechi', 'בראשית נח לך_לך וירא חיי_שרה תולדות ויצא וישלח וישב מקץ ויגש ויחי', '1-6 6-11 12-17 18-22 23-25 25-28 28-32 32-36 37-40 41-44 44-47 47-50'),
      ('tanakh-exodus', 'Shemos Vaera Bo Beshalach Yisro Mishpatim Terumah Tetzaveh Ki_Sisa Vayakhel Pekudei', 'שמות וארא בא בשלח יתרו משפטים תרומה תצוה כי_תשא ויקהל פקודי', '1-6 6-9 10-13 13-17 18-20 21-24 25-27 27-30 30-34 35-38 38-40'),
      ('tanakh-leviticus', 'Vayikra Tzav Shemini Tazria Metzora Acharei_Mos Kedoshim Emor Behar Bechukosai', 'ויקרא צו שמיני תזריע מצורע אחרי_מות קדושים אמור בהר בחקותי', '1-5 6-8 9-11 12-13 14-15 16-18 19-20 21-24 25-26 26-27'),
      ('tanakh-numbers', 'Bamidbar Naso Behaaloscha Shelach Korach Chukas Balak Pinchas Matos Masei', 'במדבר נשא בהעלתך שלח קרח חקת בלק פינחס מטות מסעי', '1-4 4-7 8-12 13-15 16-18 19-22 22-25 25-30 30-32 33-36'),
      ('tanakh-deuteronomy', 'Devarim Vaeschanan Eikev Reeh Shoftim Ki_Seitzei Ki_Savo Nitzavim Vayeilech Haazinu', 'דברים ואתחנן עקב ראה שופטים כי_תצא כי_תבוא נצבים וילך האזינו', '1-3 3-7 7-11 11-16 16-21 21-25 26-29 29-30 31-31 32-32')]
SP = {'chayeisara': 'chayeisarah', 'vayeira': 'vayera', 'vayetzei': 'vayeitzei', 'miketz': 'mikeitz', 'bshalach': 'beshalach', 'nasso': 'naso', 'behaalosecha': 'behaaloscha', 'chukkas': 'chukas', 'kiseitze': 'kiseitzei', 'kitisa': 'kisisa', 'vaetchanan': 'vaeschanan', 'ekev': 'eikev',
      'תצווה': 'תצוה', 'חוקת': 'חקת', 'בהעלותך': 'בהעלתך', 'פנחס': 'פינחס', 'בחוקותי': 'בחקותי', 'ניצבים': 'נצבים', 'שלחלך': 'שלח', 'אחרי': 'אחרימות'}
k = lambda s: re.sub('[^a-zא-ת]', '', s.lower()); EN, HE, R = {}, {}, {}
for w, e, h, r in CH:
    for a, b, c in zip(e.split(), h.split(), r.split()): n = a.replace('_', ' '); R[n] = [b.replace('_', ' '), w, *map(int, c.split('-'))]; EN[k(a)] = HE[k(b)] = n
def names(s):   # one parsha, or two that are joined
    s = SP.get(s, s)
    for M in (EN, HE):
        if s in M: return [M[s]]
        for a in M:
            b = SP.get(s[len(a):], s[len(a):])
            if s.startswith(a) and b in M: return [M[a], M[b]]
    return []
best = {}
for x in L:
    u = x['source_url']; f = urllib.parse.unquote(u.rsplit('/', 1)[1])[:-4]
    if u in DEAD or re.search(r'(?i)easy|print|הדפסה|espa|paracha|test|ענטפערט', f): continue
    m = re.match(r'TA[-_](Junior[-_])?(.+?)[-_](57\d\d)(?:-\d)?$', f)
    if m: kind, p, y = 'enj' if m[1] else 'en', m[2], int(m[3])
    else:
        y = re.search(r'תשפ([א-ז])?', f); y = 5780 + ('אבגדהוז'.index(y[1]) + 1 if y[1] else 0) if y else 0; g = re.sub(r'-?תשפ[א-ז]?|-\d+$|^PDF-|^\d+-', '', f)
        if 'פאר-קינדער' in g: kind, p = 'yij', g.split('פאר-קינדער')[1]
        elif 'לילדים' in g: kind, p = 'hej', g.replace('תורת-אביגדור', '').replace('לילדים', '').replace('פרשת', '')
        elif g.startswith('תורת-אביגדור-'): kind, p = 'yi', g[13:].replace('פרשת-', '')
        else: continue
    for n in names(k(p)):
        o = best.setdefault(n, {}).get(kind)
        if not o or (y, x['date']) > (o[0], o[1]): best[n][kind] = (y, x['date'], u)
out = {n: R[n] + [[[t, best[n][t][0], best[n][t][2]] for t in ('en', 'enj', 'yi', 'yij', 'hej') if t in best[n]]] for n in R if n in best}
json.dump(out, open('public/toras-avigdor.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'parshiyos; missing', [n for n in R if n not in out], collections.Counter(t[0] for v in out.values() for t in v[4]))
