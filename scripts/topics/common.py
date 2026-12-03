"""Shared helpers for the topics pipeline: taxonomy loading, catalog, anchor resolver, Hebrew normalisation, live reads.
Everything here only READS public data (taxonomy files in the repo + the site's public /api); uploads go through scripts/links/r2.py."""
import os, re, json, glob, time, urllib.request, urllib.parse, concurrent.futures as cf
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SITE = os.environ.get('TOPICS_SITE', 'https://torah-world.yosefrosner39.workers.dev')
UA = {'User-Agent': 'Mozilla/5.0 torah-world-topics-build'}

def http_json(path, tries=4):
    err = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(SITE + path, headers=UA), timeout=60) as r: return json.load(r)
        except Exception as e:
            err = e; time.sleep(1 + i * 2)
    raise err

def pmap(fn, items, workers=8):
    with cf.ThreadPoolExecutor(workers) as ex: return list(ex.map(fn, items))

# ---------- taxonomy
def load_topics(dirpath=None):
    out, seen = [], set()
    for f in sorted(glob.glob(os.path.join(dirpath or os.environ.get('TOPICS_DIR') or os.path.join(ROOT, 'data', 'topics'), '*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        for t in d['topics']:
            if t['id'] in seen: raise SystemExit('duplicate topic id ' + t['id'])
            seen.add(t['id']); t['_file'] = os.path.basename(f); out.append(t)
    return out

# ---------- Hebrew / Latin normalisation
NIKUD = re.compile('[\u0591-\u05C7]')
FINAL = str.maketrans('ךםןףץ', 'כמנפצ')
def heb(s):
    s = NIKUD.sub('', re.sub(r'<[^>]+>', ' ', s or '')).translate(FINAL)
    s = re.sub(r"[\"'׳״`’‘“”.,:;!?()\[\]{}\-–—/\\|*_]", ' ', s)
    return re.sub(r'\s+', ' ', s).strip()
PREF = 'ובהלמשכד'
def skel(w):
    """consonant skeleton tolerant to ktiv male/chaser: drop ו/י except when that leaves < 2 letters"""
    k = re.sub('[וי]', '', w)
    return k if len(k) >= 2 else w
def tokens(s): return heb(s).split()
def latin(s):
    s = re.sub(r"[^a-z0-9 ]", ' ', s.lower().replace("'", '').replace('’', ''))
    return re.sub(r'\s+', ' ', s).strip()

# ---------- catalog + anchor resolver
def load_catalog(cache=None):
    cache = cache or os.environ.get('TOPICS_CATALOG')
    if cache and os.path.exists(cache): return json.load(open(cache))
    return http_json('/api/catalog')['books']

def corpus_of(b):
    i, cat, grp = b['id'], b.get('cat'), b.get('group') or ''
    if i.startswith('bavli-') and b.get('type') == 'daf': return 'Talmud'
    if cat == 'Tanakh': return 'Tanakh' if grp in ('Torah', 'Prophets', 'Writings') else 'Rishonim'
    if cat == 'Mishnah': return 'Mishnah' if i.startswith('mishnah-') and b.get('commentaries', 0) is not None and not re.search(r'-(on|introduction|preface)-|^mishnah-(rashi|magen|rambam|derekh|lechem|midrash|tosafot|yesh|zeroa|mishnat|notes|motar)', i) else 'Rishonim'
    if cat in ('Talmud', 'Yerushalmi'): return 'Talmud' if i.startswith(('yerushalmi-',)) else 'Rishonim'
    if cat == 'Halakhah': return 'Halacha' if re.match(r'halakhah-(mishneh-torah|shulchan-arukh|tur|kitzur)', i) and '-on-' not in i else 'Rishonim'
    return 'Other'

def key(s): return re.sub(r'[^a-z0-9]', '', s.lower().replace("’", "'").replace("'", ''))
class Catalog:
    def __init__(self, books):
        self.books = {b['id']: b for b in books}
        self.tanakh = {key(b['title']): b['id'] for b in books if b['cat'] == 'Tanakh' and b.get('group') in ('Torah', 'Prophets', 'Writings')}
        self.bavli = {key(b['title']): b['id'] for b in books if b['id'].startswith('bavli-') and b.get('type') == 'daf'}
        self.mishnah = {}
        for b in books:
            if b['id'].startswith('mishnah-') and b['title'].startswith('Mishnah '): self.mishnah[key(b['title'][8:])] = b['id']
        self.mishnah['avot'] = 'mishnah-pirkei-avot'
        self.mt = {key(b['title'][len('Mishneh Torah, '):]): b['id'] for b in books if b['id'].startswith('halakhah-mishneh-torah-') and b['title'].startswith('Mishneh Torah, ')}
        self.sa = {'oc': 'halakhah-shulchan-arukh-orach-chayim', 'yd': 'halakhah-shulchan-arukh-yoreh-de-ah', 'eh': 'halakhah-shulchan-arukh-even-haezer', 'cm': 'halakhah-shulchan-arukh-choshen-mishpat'}
        self.tur = {'oc': 'halakhah-tur-orach-chayim', 'yd': 'halakhah-tur-yoreh-de-ah', 'eh': 'halakhah-tur-even-haezer', 'cm': 'halakhah-tur-choshen-mishpat'}
        self.turmap = {}
    def secs(self, w): return self.books[w]['secs']
    def tur_sec(self, w, siman):
        """Tur sections group several simanim: find the section whose label is the greatest number <= siman"""
        if w not in self.turmap:
            lab = self.books[w].get('secLabels') or {}; m = []
            for s, l in lab.items():
                n = re.search(r'\d+', l or '')
                if n: m.append((int(n.group()), s))
            self.turmap[w] = sorted(m)
        best = None
        for n, s in self.turmap[w]:
            if n <= siman: best = s
        return best

def parse_range(txt):
    """'22:1-3' '13-14' '30b-32b' '1:2-3:4' '5' -> ((c1, v1), (c2, v2)); missing verse = None"""
    txt = txt.strip()
    m = re.fullmatch(r'(\w+)(?::(\d+))?(?:-(\w+)(?::(\d+))?)?', txt)
    if not m: return None
    a, av, b, bv = m.groups()
    if b is None: return (a, av), (a, av)
    if bv is None and av is not None and ':' not in txt.split('-')[1]: return (a, av), (a, b)       # 22:1-3 -> verses 1..3 of chapter 22
    return (a, av), (b, bv)

def secidx(secs, s): return secs.index(s) if s in secs else None

def resolve_anchor(cat, a):
    """anchor string -> {w, s, e, i, j, n(sections spanned)} or None. Syntax: see docs/TOPICS_DESIGN.md"""
    m = re.match(r'^(T|M|B|MT|SA|TUR)\s+(.+?)(?:\s+([0-9a-z:\-]+))?$', a.strip())
    if not m: return None
    kind, name, rng = m.groups()
    if kind in ('SA', 'TUR'):
        part = name.strip().lower(); mm = re.match(r'^(oc|yd|eh|cm)$', part)
        if not mm: return None
        w = (cat.sa if kind == 'SA' else cat.tur)[part]
        if w not in cat.books: return None
    else:
        if kind == 'MT' or kind == 'T' or kind == 'M' or kind == 'B':
            tbl = {'T': cat.tanakh, 'M': cat.mishnah, 'B': cat.bavli, 'MT': cat.mt}[kind]
            w = tbl.get(key(name))
            if not w and rng is None: pass
            if not w:
                # the optional last token may have been part of the name (e.g. 'Bava Metzia' when no range was given) -> try the whole string
                w = tbl.get(key(name + ' ' + (rng or ''))); rng = None if w else rng
            if not w: return None
    secs = cat.books[w]['secs']
    if kind in ('SA', 'TUR'):
        r = parse_range(rng or '') if rng else None
        if not r: return None
        (c1, _), (c2, _) = r
        if kind == 'SA':
            if c1 not in secs or c2 not in secs: return None
            return {'w': w, 's': c1, 'e': c2 if c2 != c1 else None, 'n': secs.index(c2) - secs.index(c1) + 1}
        s1, s2 = cat.tur_sec(w, int(c1)), cat.tur_sec(w, int(c2))
        if not s1 or not s2: return None
        return {'w': w, 's': s1, 'e': s2 if s2 != s1 else None, 'n': secs.index(s2) - secs.index(s1) + 1, 'approx': 1}
    if rng is None:
        return {'w': w, 's': secs[0], 'e': secs[-1], 'n': len(secs)}
    r = parse_range(rng)
    if not r: return None
    (c1, v1), (c2, v2) = r
    if kind == 'B':
        if c1 not in secs or c2 not in secs: return None
        return {'w': w, 's': c1, 'e': c2 if c2 != c1 else None, 'n': secs.index(c2) - secs.index(c1) + 1}
    if c1 not in secs or c2 not in secs: return None
    out = {'w': w, 's': c1, 'e': c2 if c2 != c1 else None, 'n': secs.index(c2) - secs.index(c1) + 1}
    if v1 is not None: out['i'] = int(v1)
    if v2 is not None and (v2 != v1 or c1 != c2): out['j'] = int(v2)
    elif v1 is not None: out['j'] = int(v1)
    return out

def conf_for(r, base=0.95):
    """confidence of a seed location by how narrow it is"""
    if 'i' in r and r['n'] == 1 and r.get('j', 0) - r['i'] <= 11: return base
    n = r['n']
    return round(base * (1.0 if n <= 3 else 0.95 if n <= 12 else 0.85 if n <= 40 else 0.75 if n <= 120 else 0.65), 2)
