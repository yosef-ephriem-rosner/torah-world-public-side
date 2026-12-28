"""Build public/daf-digest.json: "Daf Digest" (The Chicago Center), one PDF for every daf, in English. Links to their own files, unaltered.
Permission in writing, 27.12.2026, asked for the page beside the daf or a link: "You can do both. We would like to try generate traffic to the Site Itself."
Usage: build_daf_digest.py FOLDER catalog.json   (FOLDER: the 40 pages https://dafdigest.org/masechtos/<Seder>/<Masechta> as <Masechta>.html; DEAD.txt there: addresses that do not open)
Out: {work: [their masechta, page of the masechta, {daf: file name}]}"""
import sys, re, json, os, glob
F = sys.argv[1]; cat = {b['id'] for b in json.load(open(sys.argv[2]))['books']}
M = dict(zip('Berachos Shabbos Eruvin Pesachim Shekalim Yoma Sukkah Beitza Rosh-HaShana Taanis Megilla Moed-Katan Chagiga Yevamos Kesuvos Nedarim Nazir Sotah Gittin Kiddushin Bava-Kama Bava-Metzia Bava-Basra Sanhedrin Makkos Shevuos Avodah-Zarah Horayos Zevachim Menachos Chullin Bechoros Arachin Temurah Kereisos Meilah Kinim Tamid Midos Niddah'.split(),
 'berakhot shabbat eruvin pesachim shekalim yoma sukkah beitzah rosh-hashanah taanit megillah moed-katan chagigah yevamot ketubot nedarim nazir sotah gittin kiddushin bava-kamma bava-metzia bava-batra sanhedrin makkot shevuot avodah-zarah horayot zevachim menachot chullin bekhorot arakhin temurah keritot meilah kinnim tamid middot niddah'.split()))
dead = set(open(F + '/DEAD.txt').read().split()) if os.path.exists(F + '/DEAD.txt') else set(); out, odd = {}, []
page = {u.rsplit('/', 1)[1]: u for u in open(F + '/list').read().split()}
for t, w in M.items():
    s = open(f'{F}/{t}.html', errors='ignore').read(); d = {}
    for u, i, n in re.findall(r"<a href=[\"']?([^\s>\"']+\.pdf)[\"']?[^>]*id='([^']*)'[^>]*>\s*([^<]*?)\s*</a>", s, re.I):
        if u in dead: continue
        b = 'https://dafdigest.org/masechtos/'
        m = re.match(r'\d+', n)
        if not u.startswith(b) or not m: odd.append((t, u, n)); continue
        d.setdefault(m[0], u[len(b):])
    ids = [x for x in ('bavli-' + w, 'yerushalmi-' + w, 'mishnah-' + w) if x in cat]
    if not ids: odd.append((t, 'no work')); continue
    out[ids[0]] = [t.replace('-', ' '), page[t], d]
    k = sorted(map(int, d)); gaps = [x for x in range(k[0], k[-1]) if x not in k] if k else []
    print(ids[0], len(d), k[:1], k[-1:], 'gaps', gaps[:12])
json.dump(out, open('public/daf-digest.json', 'w'), separators=(',', ':'))
print(len(out), sum(len(v[2]) for v in out.values()), 'odd', odd[:20])
