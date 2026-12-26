"""Build public/daf-shiurim.json: which shiur file belongs to which daf. The recordings stay on archive.org (we link, unchanged).
Rav Dovid Grossman zt"l, dafyomi.org. License of the archive.org items: CC BY-NC-ND 3.0; the uploader states that the
webmaster of dafyomi.org gave permission. Usage: python3 scripts/shiurim/build_daf_shiurim.py DIR_WITH_METADATA catalog.json"""
import glob, json, re, sys
MAP = dict(Brachos='berakhot', Shabbos='shabbat', Eruvin='eruvin', Pesachim='pesachim', RoshHashanna='rosh-hashanah', Yoma='yoma', Succah='sukkah', Beitzah='beitzah', Taanis='taanit', Megilah='megillah', MoedKatan='moed-katan', Chagiga='chagigah', Yevamos='yevamot', Nedarim='nedarim', Nazir='nazir', Sotah='sotah', Gittin='gittin', Kiddushin='kiddushin', BavaKama='bava-kamma', BavaMetzia='bava-metzia', BavaBasra='bava-batra', Sanhedrin='sanhedrin', Makkos='makkot', Shevuos='shevuot', AvodaZara='avodah-zarah', Horayos='horayot', Zevachim='zevachim', Menachos='menachot', Chullin='chullin', Bechoros='bekhorot', Temurah='temurah', Kerisus='keritot', Meilah='meilah', Nidah='niddah')
src, cat = sys.argv[1], {b['id']: b for b in json.load(open(sys.argv[2]))['books']}
out = {}
def files(item):
    d = json.load(open(f'{src}/DafYomi--{item}.json'))
    r = {}
    for x in d['files']:
        m = re.fullmatch(r'([a-z_]+)_(\d{3})([ab])\.MP3', x['name'])
        if m: pre = m[1]; r[str(int(m[2])) + m[3]] = round(int(x['size']) / 1024)
    return pre, r
def add(work, item):
    pre, have = files(item); secs = cat[work]['secs']
    row = [f'{n}{ab}' for n in range(int(secs[0][:-1]), int(secs[-1][:-1]) + 1) for ab in 'ab']; row = row[row.index(secs[0]):row.index(secs[-1]) + 1]
    miss = [s for s in row if s not in have or s not in secs]   # also pages that the site does not have (Nazir 33b)
    out[work] = {'he': cat[work]['he'], 'first': secs[0], 'last': secs[-1], 'kb': [have[s] for s in secs if s in have],   # sizes in reading order, for the download page
         'item': 'DafYomi--' + item, 'pre': pre, 'n': sum(s in have for s in secs), **({'miss': miss} if miss else {})}
    extra = [s for s in have if s not in secs]
    print(work, len(secs) - len(miss), 'missing', miss[:12], 'not on the site', extra[:12], len(extra))
for item, t in MAP.items(): add('bavli-' + t, item)
add('bavli-tamid', 'Meilah')
json.dump(out, open('public/daf-shiurim.json', 'w'), separators=(',', ':'))
print(len(out), sum(v['n'] for v in out.values()))
