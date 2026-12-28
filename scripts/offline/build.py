#!/usr/bin/env python3
"""Builds the Torah World library that works WITHOUT internet: a folder that opens from index.html by double click.
  1. python3 scripts/offline/fetch.py <cache> --size basic      reads the live data (read only, can be stopped and started again)
  2. python3 scripts/offline/build.py <cache> <out folder> --size basic [--version haredi] [--english] [--zip]
--version leaves out what that version of the site leaves out (public/versions.js): general, haredi (default for basic), strict.
Every text goes through scripts/divine_name again; the build stops if a full holy Name is left anywhere."""
import argparse, base64, collections, datetime, hashlib, html, json, os, re, shutil, subprocess, sys, time, urllib.parse, zipfile, zlib
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path[:0] = [HERE, os.path.join(ROOT, 'scripts', 'divine_name')]
import books, names, names_en
from r2 import R2, API

T_MAX, C_MAX = 700_000, 1_600_000          # characters in one text / mefarshim file before packing
TAG = re.compile(r'<(/?)([a-zA-Z][a-zA-Z0-9]*)[^>]*?(/?)>')
_M = names.M; _c = lambda *x: _M.join(map(chr, x))
MAYBE = re.compile('|'.join([names.FOUR.pattern, _c(0x5d0, 0x5dc, 0x5d4, 0x5d9), _c(0x5d0, 0x5dc, 0x5d5, 0x5d4), '\u05d0' + _M + '\u05dc' + _M + '(?![\u05d0-\u05ea])', _c(0x5e9, 0x5d3, 0x5d9),
                             _c(0x5e6, 0x5d1, 0x5d0, 0x5d5, 0x5ea), _c(0x5d9, 0x5d4) + '(?![\u05d0-\u05ea])', _c(0x5d0, 0x5d3) + _M + '\u05d5?' + _M + _c(0x5e0, 0x5d9)]))
BR = re.compile(r'<br/?>'); PARTS = re.compile(r'(<br/?>)')
bare = lambda s: TAG.sub('', BR.sub(' ', s)) if '<' in s else s        # letters only; a new line parts words
IN = r'(?:<(?!br)[^>]*>)*'                                              # bold or small signs between the letters of one Name
SPLIT = re.compile((names.M + IN + names.M).join(map(chr, (0x5d9, 0x5d4, 0x5d5, 0x5d4))) + names.M)
def rewrite(s):
    """names.rewrite, but only where a quick look finds something that could be a holy Name (the full rewrite is slow), and also when the first letter of a Name is bold"""
    if not MAYBE.search(bare(s)): return s
    if '<' in s: s = SPLIT.sub(lambda m: names.four(TAG.sub('', m[0])) + ''.join(TAG.findall(m[0]) and re.findall(r'<[^>]*>', m[0])), s)
    # whole lines, not single words: some rules look at the word before or after (names.py)
    return ''.join(names.rewrite(x)[0] if MAYBE.search(bare(x)) else x for x in PARTS.split(s))
# Personal names (Shmuel, Lemuel, Shevuel) in which an older names run had put a kuf by mistake: only with vowels, tsere under the kuf ("she-mukal", made lenient, is another word)
WRONG_NAME = re.compile('(?<![\u05d0-\u05ea])((?:[\u05d5\u05d1\u05d4\u05db\u05dc\u05de\u05e9\u05d3]' + _M + '){0,3}(?:\u05e9' + _M + '[\u05de\u05d1]|\u05dc' + _M + '\u05de)' + _M + '\u05d5' + _M + ')\u05e7(?=[\u0591-\u05c7]*\u05b5[\u0591-\u05c7]*\u05dc' + _M + '(?![\u05d0-\u05ea]))')
SHMU = re.compile('(?<![\u05d0-\u05ea])[\u05d5\u05d1\u05d4\u05db\u05dc\u05de\u05e9\u05d3]{0,3}\u05e9\u05de\u05d5\u05e7\u05dc(?![\u05d0-\u05ea])')
undo = lambda s: WRONG_NAME.sub('\\1\u05d0', s) if '\u05e7' in s else s
KEEP = {'b', 'i', 'small', 'big', 'br', 'strong', 'em', 'sup', 'sub', 'u'}
def clean(s):
    """only plain layout tags, no attributes (so no pictures, links or scripts can hide in a text)"""
    if '<' in s: s = TAG.sub(lambda m: f'<{m[1]}{m[2].lower()}>' if m[2].lower() in KEEP else (' ' if m[2].lower() in ('p', 'div', 'li', 'tr') else ''), s)
    return s
FIXES = {}
for _b, *_k in json.load(open(os.path.join(HERE, 'repairs.json'), encoding='utf-8'))['words']: FIXES.setdefault(_b, set()).add(tuple(_k))
WORD = re.compile('[^\\s\u05be]+'); LET = re.compile('[\u05d0-\u05ea]')
def repair(s, fx):
    """puts back the letter in ordinary words that were changed by mistake (repairs.json)"""
    chars, pos = [], []
    for m in re.finditer(r'<[^>]*>|.', s, re.S):
        if len(m[0]) > 1: chars += ' ' if m[0].startswith('<br') else ''; pos += [m.start()] if m[0].startswith('<br') else []
        else: chars.append(m[0]); pos.append(m.start())
    t = ''.join(chars); w = [(''.join(LET.findall(m[0])), m.start(), m[0]) for m in WORD.finditer(t)]; w = [x for x in w if x[0]]; out = list(s)
    for n, (k, a, x) in enumerate(w):
        if (w[n - 1][0] if n else '', k, w[n + 1][0] if n + 1 < len(w) else '') in fx:
            q = x.rindex('\u05e7'); out[pos[a + q]] = '\u05d3' if k.endswith('\u05d9') else '\u05d0'
    return ''.join(out)
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))

class Cache(R2):                            # reads the cache only; never the network
    known = None
    def _call(self, url):
        key = urllib.parse.unquote(url[len(API) + 1:])
        if Cache.known is None: Cache.known = {k for p in ('packs/', 'linkpacks/', 'enpacks/', 'altbase/', 'tie/', 'placement/') for k, _ in self.list(p)}
        if key.split('/')[0] in ('packs', 'linkpacks', 'enpacks', 'altbase', 'tie', 'placement') and key not in Cache.known: return None
        raise FileNotFoundError(key + ' is not downloaded yet: run fetch.py')

def section(r, i, sec, ix, bins):
    e = ix and ix['secs'].get(sec)
    if e:
        f = ix['files'][e[0]]
        if f not in bins: bins[f] = r.get(f'packs/{i}/{f}')
        return json.loads(bins[f][e[1]:e[1] + e[2]])
    return r.json(f'sections/{i.replace("-", "/", 1)}/{sec}.json')

def en_name(s): return names_en.rewrite_en(s) if s and not s.startswith('http') else (s or '')
def he_who(titles):
    """Hebrew name of a mefaresh out of the titles of his seforim: what they share, without 'on <sefer>'"""
    l = [re.split(r' על (?!ה?יד )|; ', t)[0].strip(' ,-') for t in titles if t]; k = 0
    top = collections.Counter(l).most_common(1)
    if top and (top[0][1] > 1 or len(l) == 1): return top[0][0]
    l = [x.split() for x in l]
    while l and all(len(x) > k and x[k] == l[0][k] for x in l): k += 1
    return ' '.join(l[0][:k]).strip(' ,-') if l else ''

def comments(doc, pl, drop, stre):
    """the same placing as worker/index.js /api/section: [who, [[line, html], ...]], line 0 = the whole page"""
    out = []
    for c in doc['commentary']:
        w = c['who']; c['who'] = en_name(w)
        if w in drop or (stre and stre.search(c.get('version') or '')): continue
        mv = ((pl or {}).get('moves') or {}).get(w) or {}; pg = set(((pl or {}).get('page') or {}).get(w) or []); l = []
        for seg, arr in c['seg'].items():
            for n, he in enumerate(arr):
                k = f'{seg}:{n + 1}'
                if k in mv: l += [[int(t), n, he] for t in mv[k]] or [[0, n, he]]
                else: l.append([0 if k in pg else int(seg), n, he])
        l += [[0, 1000 + n, he] for n, he in enumerate(c.get('unplaced') or [])]
        l.sort(key=lambda x: (x[0], x[1])); l = [[a, h] for a, _, h in l if h]
        if l: out.append((c, l))
    return out

def one_book(a):
    try: return one_book_(a)
    except FileNotFoundError as e:
        if not a[4]['partial']: raise
        return a[2]['id'], None, collections.Counter(), 0, [], []

def one_book_(a):
    cache, out, b, ver, opts = a
    i = b['id']; fx = FIXES.get(i); r = Cache(cache); st = collections.Counter(); T = names.NEW(); src = collections.OrderedDict(); fix = 0
    stre = re.compile(ver['src'], re.I) if ver['src'] else None
    private = b.get('data') and json.load(open(os.path.join(opts['private'], b['data']), encoding='utf-8'))
    ix = None if private else r.json(f'packs/{i}/index.json'); bins = {}
    pix = None if private else r.json(f'linkpacks/{i}/placement.index.json'); pb = {}
    alt = r.json(f'altbase/{i}.json') if stre and b['type'] == 'daf' else None
    def he(s):
        nonlocal fix
        c0 = clean(s); c = undo(c0); st['wrong_name'] += c != c0; s2 = rewrite(c)
        if re.search('[A-Za-z]', re.sub('<[^>]*>', '', s2)): s2 = names_en.rewrite_en(s2)
        if s2 != c: fix += 1
        if fx and '\u05e7' in s2:
            s3 = repair(s2, fx); st['repaired'] += s3 != s2; s2 = s3
        return s2
    def credit(who, x):
        k = J([who, en_name(x.get('version')), x.get('license') or '', x.get('source') or '']); src[k] = src.get(k, 0) + 1
    folder = os.path.join(out, 'data', i.split('-')[0]); os.makedirs(folder, exist_ok=True)
    chunks = {'t': [], 'c': [], 'e': []}; cur = {'t': {}, 'c': {}, 'e': {}}; size = {'t': 0, 'c': 0, 'e': 0}; bounds = {'t': [], 'c': [], 'e': []}; secs = []; whos = collections.Counter(); heb = {}
    def flush(k):
        if not cur[k]: return
        n = len(chunks[k]); raw = J(cur[k]).encode(); z = zlib.compressobj(7, zlib.DEFLATED, -15); d = z.compress(raw) + z.flush()
        d_ = os.path.join(out, 'english', i.split('-')[0]) if k == 'e' else folder; os.makedirs(d_, exist_ok=True)
        with open(os.path.join(d_, f'{i}.{k}{n}.js'), 'w', newline='\n') as f: f.write(f'TWD("{i}","{k}{n}","{base64.b64encode(d).decode()}")')
        chunks[k].append(len(raw)); bounds[k].append(len(secs)); cur[k] = {}; size[k] = 0
    eix = (r.json(f'enpacks/{i}/index.json') if opts['english'] else None) or {}; ebin = r.get(f'enpacks/{i}/{eix["file"]}') if eix.get('secs') else None
    for sec in b['secs']:
        try: d = private.get(sec) if private else section(r, i, sec, ix, bins)
        except FileNotFoundError:
            if not opts['partial']: raise
            d = None
        if not d: st['missing'] += 1; st['miss:' + i] += 1; continue
        t = d['text']; seg = t['segments']
        if stre and stre.search(t.get('version') or ''):      # a version without Steinsaltz: the other Gemara text
            s2 = alt and alt['secs'].get(sec)
            if s2 and len(s2) == len(seg): seg, t = s2, {**alt, 'segments': s2}; st['alt'] += 1
            else: seg, t = [''] * len(seg), {'version': '', 'license': '', 'source': ''}; st['noalt'] += 1      # the mefarshim stay, the reader says that the text is missing
        pl = None
        if pix and sec in pix['secs']:
            e = pix['secs'][sec]; f = pix['files'][e[0]]
            if f not in pb: pb[f] = r.get(f'linkpacks/{i}/{f}')
            pl = json.loads(pb[f][e[1]:e[1] + e[2]])
        elif not private: pl = r.json(f'placement/{i}/{sec}.json')
        o = {'s': [he(x or '') for x in seg]}
        if isinstance(d.get('at'), list): o['at'] = d['at']
        cs = {}
        for c, l in comments(d, pl, set(ver['who']) | set(opts['skip']), stre):
            cs.setdefault(c['who'], []).extend([a_, he(h)] for a_, h in l); whos[c['who']] += len(l); heb.setdefault(c['who'], set()).add(c.get('he_title') or ''); credit(c['who'], c)
        if not any(o['s']) and not cs: st['empty'] += 1; continue
        if t.get('version') or t.get('license'): credit('', t)
        st['secs'] += 1; st['segs'] += len(o['s']); st['comments'] += sum(map(len, cs.values()))
        n = sum(map(len, o['s'])); st['chars'] += n
        if size['t'] and size['t'] + n > T_MAX: flush('t')
        cur['t'][sec] = o; size['t'] += n
        n = sum(len(x[1]) for l in cs.values() for x in l); st['cchars'] += n
        if size['c'] and size['c'] + n > C_MAX: flush('c')
        if cs: cur['c'][sec] = cs
        size['c'] += n
        if ebin and sec in eix['secs']:
            e = eix['secs'][sec]; vs = [v for v in json.loads(ebin[e[0]:e[0] + e[1]]).get('versions', []) if not (stre and stre.search(v.get('title') or ''))]
            if vs:
                v = vs[0]; es = {k: names_en.rewrite_en(clean(x)) for k, x in v['seg'].items() if x}; bad = [y for x in es.values() for y in names_en.scan(x)]
                if bad: raise SystemExit(f'{i} {sec}: holy name in the English: {bad[:3]}')
                n = sum(map(len, es.values())); credit('English', {'version': v.get('title'), 'license': v.get('license'), 'source': v.get('source')})
                if size['e'] and size['e'] + n > T_MAX: flush('e')
                cur['e'][sec] = es; size['e'] += n
        secs.append(sec)
    for k in 'tce': flush(k)
    if not secs: return i, None, st, fix, [], []
    lab = {s: names.rewrite(str(b['secLabels'][s]).strip())[0] for s in secs if b.get('secLabels') and b['secLabels'].get(s) is not None}
    m = {'secs': secs, 'lab': lab, 'word': b.get('secWord'), 'wordEn': b.get('secWordEn'), 'tb': bounds['t'], 'cb': bounds['c'], 'eb': bounds['e'], 'who': [w for w, _ in whos.most_common()], 'src': [json.loads(k) for k in src]}
    tie = None if private else r.json(f'tie/{i}.json')
    if tie:      # machine-read mefarshim placed on the page (scripts/tie): only those that are in this folder
        keep = set(opts['ids']); L = {s_: [x for x in l if tie['books'][x[0]] in keep] for s_, l in tie['secs'].items() if s_ in set(secs)}; L = {k: v for k, v in L.items() if v}
        if L: m['tie'] = {'books': tie['books'], 'secs': L}
    with open(os.path.join(folder, f'{i}.m.js'), 'w', encoding='utf-8', newline='\n') as f: f.write(f'TWM("{i}",{J(m)})')
    return i, {'n': len(secs), 'first': secs[0], 'en': len(chunks['e'])}, st, fix, m['src'], heb

def check_file(p):
    s = open(p, encoding='utf-8').read(); text = f'{os.sep}data{os.sep}' in p or f'{os.sep}english{os.sep}' in p; bad = []
    if s.startswith('TWD('): s = zlib.decompress(base64.b64decode(s.split('","')[2][:-2]), -15).decode()
    if names.FOUR.search(bare(s)): bad.append((p, 'four letters'))
    for x in re.findall(r'"((?:[^"\\]|\\.)*)"', s) if text else [s]:
        if WRONG_NAME.search(x): bad.append((p, 'Shmuel with a kuf')); break
        if rewrite(x) != x: bad.append((p, x[:80])); break
    if f'{os.sep}english{os.sep}' in p and names_en.scan(s): bad.append((p, 'English'))
    return bad

def check_names(out, ex):
    """opens every finished file again, unpacks it, and looks for a full holy Name (Hebrew, or Latin letters)"""
    ps = [os.path.join(d, f) for d, _, fs in os.walk(out) for f in fs if f.endswith(('.js', '.html', '.txt', '.css'))]
    return len(ps), [b for l in ex.map(check_file, ps, chunksize=8) for b in l]

def finder(ids):
    """the authors of the site (public/finder.json), only those with a sefer in this folder"""
    D = json.load(open(os.path.join(ROOT, 'public', 'finder.json'), encoding='utf-8')); A = []; new = {}; B = {}
    for i, x in D['books'].items():
        if i not in ids or not x or not x[0]: continue
        for k in x[0]:
            if k not in new: new[k] = len(A); A.append(D['authors'][k])
        B[i] = [new[k] for k in x[0]]
    return names.rewrite(J({'authors': A, 'books': B}))[0]

def online(ids, ver):
    """what the website has beside these seforim and what needs internet: {names: [[Hebrew, English, 1 shiurim / 2 leaflets], ...], at: {sefer: [[name number, places], ...]}}
    places: 0 = the sefer as a whole; [numbers of perek, daf or siman]; ["1.1", ...] = names of chapters; {"no": [...]} = every daf but these"""
    pub = os.path.join(ROOT, 'public'); load = lambda f: json.load(open(os.path.join(pub, f), encoding='utf-8')); names_, at = [], {}
    def add(name, i, places):
        if i not in ids: return
        if name not in names_: names_.append(name)
        at.setdefault(i, []).append([names_.index(name), places])
    def nums(l):
        n = set()
        for v in l: n.update(v if isinstance(v, list) and v and isinstance(v[0], str) else range(v[0], v[1] + 1) if isinstance(v, list) and v else [v] if v else [])
        return sorted(n, key=lambda x: (isinstance(x, str), x)) or 0
    for i, x in load('daf-shiurim.json').items(): add(['הרב דוד גרוסמן, באנגלית', 'Rav Dovid Grossman, in English', 1], i, {'no': x.get('miss') or []})
    for i, x in load('series-index.json').items():
        if i in ids: add(['הרב ראובן חיים קליין, באנגלית', 'Rabbi Reuven Chaim Klein, in English', 1] if x[3:] == ['klein'] else ['הרב בועז שלום, בעברית', 'Rav Boaz Shalom, in Hebrew', 1], i, nums([r[2] for r in load(f'series/{i}.json')['all']]))
    def folder(d, name):
        for i in load(d + '/index.json'):
            if i in ids: add(name, i, nums([r[2] for r in load(f'{d}/{i}.json')]))
    if not any(re.search(p, 'halakhah-peninei-halakhah-berakhot') for p in ver['ids']): folder('hb', ['ישיבת הר ברכה, בעברית', 'Yeshivat Har Bracha, in Hebrew', 1])      # as on the site (public/harbracha.js)
    folder('ygb', ['הרב יוסף גבריאל בכהופר, באנגלית', 'Rabbi Yosef Gavriel Bechhofer, in English', 1])
    for i, l in load('halachos-daf.json').items(): add(['הלכות הדף, הרב יצחק גרוסמן, באנגלית', 'Halachos of the Daf, Rabbi Yitzhak Grossman, in English', 1], 'yerushalmi-shekalim' if i == 'bavli-shekalim' else i, 0 if i == 'bavli-shekalim' else nums([x[2:4] for x in l]))
    for i, x in load('daf-digest.json').items(): add(['Daf Digest, באנגלית', 'Daf Digest, in English', 2], i, sorted(map(int, x[2])) if i.startswith('bavli-') else 0)
    for i, x in load('real-clear-daf.json').items(): add(['Rabbi Shmuel Wise, Real Clear Daf, באנגלית', 'Rabbi Shmuel Wise, Real Clear Daf, in English', 1], i, sorted(map(int, x[2])) if i.startswith('bavli-') else 0)
    av = {}
    for x in load('toras-avigdor.json').values(): av.setdefault(x[1], []).append([x[2], x[3]])
    for i, l in av.items(): add(['תורת אביגדור (הרב אביגדור מילר זצ״ל) על הפרשה', 'Toras Avigdor (Rav Avigdor Miller zt"l) on the parsha', 2], i, nums(l))
    return {'names': names_, 'at': at}

FREE = re.compile(r'^(public domain|pd|cc0|cc[- ]by(-nc)?(-sa)?( \d\.\d)?|gnu fdl 1\.3)$', re.I)      # licenses that let everybody copy the text on, free of charge
def not_free(S):
    """every license in the finished folder that is not one of these: such a sefer has to be looked at and held (books.HOLD) or cleared"""
    out = {}
    for i, src in S:
        for who, v, li, so in src:
            if not FREE.match((li or '').strip()): out.setdefault(li or '(empty)', set()).add(i)
    return {k: sorted(v) for k, v in out.items()}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cache'); ap.add_argument('out'); ap.add_argument('--size', default='basic', choices=['basic', 'full']); ap.add_argument('--version', choices=['general', 'haredi', 'strict'])
    ap.add_argument('--english', action='store_true'); ap.add_argument('--zip', action='store_true'); ap.add_argument('--private', default='.'); ap.add_argument('--only', default=''); ap.add_argument('--partial', action='store_true', help='for tests: skip what is not downloaded'); a = ap.parse_args()
    version = a.version or ('haredi' if a.size == 'basic' else 'general'); t0 = time.time()
    X = json.loads(subprocess.check_output(['node', os.path.join(HERE, 'extract.js')])); ver = X['VERSIONS'][version]; r = Cache(a.cache); cat = books.catalog(r)
    ids = [i for i in books.choose(cat, a.size) if not any(re.search(p, i) for p in ver['ids'])]
    if a.only: ids = [i for i in ids if re.search(a.only, i)]
    if os.path.exists(a.out):
        if not os.path.exists(os.path.join(a.out, 'app', 'catalog.js')) and os.listdir(a.out): sys.exit(a.out + ' is not an offline library: choose an empty folder')
        shutil.rmtree(a.out)
    os.makedirs(os.path.join(a.out, 'app')); open(os.path.join(a.out, 'app', 'catalog.js'), 'w').close()   # marks the folder as ours, so that a new build may replace it
    jobs = [(a.cache, a.out, cat[i], ver, {'english': a.english, 'private': a.private, 'partial': a.partial, 'ids': ids, 'skip': books.BASIC_WITHOUT if a.size == 'basic' else []}) for i in ids]; st = collections.Counter(); C = []; S = []; fixes = 0; changed = {}; W = {}
    with ProcessPoolExecutor() as ex:
        for i, info, s, fix, src, whos in ex.map(one_book, jobs):
            st += s; fixes += fix; changed.update({i: fix} if fix else {}); b = cat[i]
            if not info: print('left out (no text):', i); continue
            h = X['HIER'].get(i); g = h if h else [[g, X['HEGROUP'].get(g, '')] for g in (b.get('group') or '').split(' / ') if g]; [W.setdefault(k, set()).update(v) for k, v in whos.items()]
            C.append([i, b['he'], en_name(b['title']), b['cat'], g, b.get('order') or 0, {'daf': 'd', 'chumash': 'c'}.get(b['type'], 'm'), info['n'], info['first'], b.get('author') or '', info['en']]); S.append([i, src])
    order = list(X['CAT']) + ['Responsa', 'Jewish Thought', 'Second Temple']; C.sort(key=lambda x: (order.index(x[3]) if x[3] in order else 99, x[5]))
    day = datetime.date.today().isoformat(); info = {'size': a.size, 'version': version, 'versionHe': ver['he'], 'versionEn': ver['en'], 'date': day, 'seforim': len(C), 'english': int(a.english), 'all': 1}
    WHO = {k: X['HEWHO'].get(k) or rewrite(he_who(v)) for k, v in W.items()}; ON = {'Onkelos (Torat Emet)': 'אונקלוס (תורת אמת)', 'Onkelos (Targum Onkelos, vocalized according to t)': 'אונקלוס (מנוקד)', 'Onkelos (Sifsei Chachomim Chumash, Metsudah Publi)': 'אונקלוס (מצודה)'}
    WHO = {**X['HEWHO'], **{k: ON.get(k, v) for k, v in WHO.items() if v}}
    w = lambda p, s: open(os.path.join(a.out, p), 'w', encoding='utf-8', newline='\n').write(s)
    w('app/catalog.js', f'var TWI={J(info)};\nvar TWC={names.rewrite(J(C))[0]};\nvar TWN={J({"who": WHO, "cat": X["CAT"], "order": X["ORDER"]})};\nvar TWP={names.rewrite(J({c[0]: cat[c[0]]["partial"] for c in C if cat[c[0]].get("partial")}))[0]};\n')
    w('app/sources.js', f'TWS({names.rewrite(J(S))[0]});\n')
    w('app/finder.js', f'var TWF={finder({c[0] for c in C})};\n')
    w('app/online.js', f'var TWON={J(online({c[0] for c in C}, ver) if version != "strict" else {"names": [], "at": {}})};\n')
    A = os.path.join(HERE, 'reader')
    for f in ('app.js', 'inflate.js', 'about.js', 'addons.js'): shutil.copy(os.path.join(A, f), os.path.join(a.out, 'app', f))
    shutil.copy(os.path.join(ROOT, 'public', 'companions.js'), os.path.join(a.out, 'app', 'companions.js')); shutil.copy(os.path.join(A, 'index.html'), a.out)
    F = os.path.join(ROOT, 'public', 'fonts'); b64 = lambda f: 'data:font/woff2;base64,' + base64.b64encode(open(os.path.join(F, f), 'rb').read()).decode()
    # The look of the website: its own stylesheet, fonts and drawings, taken from public/ at build time
    css = ''.join(open(os.path.join(p), encoding='utf-8').read() + '\n' for p in (os.path.join(A, 'style.css'),))
    site = open(os.path.join(ROOT, 'public', 'styles.css'), encoding='utf-8').read()
    latin = ''.join(f'@font-face{{font-family:"Frank Ruhl Libre";font-weight:{n};src:url({b64(f"frank-ruhl-latin-{n}.woff2")}) format("woff2");unicode-range:U+0000-00FF,U+2018-201F,U+2039-203A}}\n' for n in (400, 700))
    w('app/site.css', latin + site)
    js = open(os.path.join(ROOT, 'public', 'app.js'), encoding='utf-8').read()
    w('app/art.js', js[js.index('const ICONS = {'):js.index('function libraryTiles')])
    shutil.copy(os.path.join(ROOT, 'public', 'logo-mark.svg'), os.path.join(a.out, 'app', 'logo.svg'))
    w('app/page.js', '/* The printed-page view: taken from public/app.js at build time (scripts/offline/extract.js) */\n' + X['PAGE'] + '\n'); shutil.copy(os.path.join(ROOT, 'public', 'daf-renderer.js'), os.path.join(a.out, 'app', 'daf-renderer.js'))
    w('app/parts.js', 'var TWPARTS=1;\n')
    w('app/style.css', re.sub(r'url\(([\w-]+\.woff2)\)', lambda m: f'url({b64(m[1])})', css))
    lic = not_free(S)
    if lic: print('LICENSE to look at:', J(lic)[:3000])
    os.makedirs(os.path.join(a.out, 'licenses'))
    for f in ('OFL-FrankRuhlLibre.txt', 'OFL-NotoRashiHebrew.txt'): shutil.copy(os.path.join(F, f), os.path.join(a.out, 'licenses', f))
    L = [f'Torah World, library without internet. Sources and licenses of all {len(C)} seforim in this folder ({day}).', 'Keep this file with every copy. License texts: creativecommons.org/licenses', '']
    for i, src in S:
        L += ['', f'{cat[i]["he"]} | {cat[i]["title"]}'] + [f'  {who or "text"}: {v} | {li} | {so}' for who, v, li, so in src]
    shutil.copy(os.path.join(ROOT, 'docs', 'ledger', 'licenses', 'gnu-fdl-1.3.txt'), os.path.join(a.out, 'licenses', 'GNU-FDL-1.3.txt'))
    shutil.copy(os.path.join(ROOT, 'NOTICE'), os.path.join(a.out, 'licenses', 'NOTICE.txt'))      # daf-renderer (MIT) and the others
    w('licenses/SOURCES.txt', names.rewrite('\n'.join(L))[0]); shutil.copy(os.path.join(A, 'READ-ME.txt'), a.out)
    import allindex; word_list = allindex.build(a.out)
    with ProcessPoolExecutor() as ex: n, bad = check_names(a.out, ex)
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(a.out) for f in fs)
    rep = {**info, 'license_to_look_at': lic, 'held': sorted(books.HOLD),  'word_list': word_list, 'files': n, 'folder_mb': round(size / 1e6, 1), 'texts_changed_by_name_check': fixes, 'files_with_full_name': len(bad), 'changed_in': changed, 'counts': {k: v for k, v in st.items() if not k.startswith('miss:')}, 'missing_sections': {k[5:]: v for k, v in st.items() if k.startswith('miss:')}, 'seconds': round(time.time() - t0)}
    if bad: print(J(rep)); print('STOP, full Name in:', bad[:10]); sys.exit(2)
    if a.zip:
        z = a.out.rstrip('/') + '.zip'
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as Z:
            for d, _, fs in os.walk(a.out):
                for f in sorted(fs): p = os.path.join(d, f); Z.write(p, os.path.join(os.path.basename(a.out.rstrip('/')), os.path.relpath(p, a.out)))
        rep['zip_mb'] = round(os.path.getsize(z) / 1e6, 1); rep['zip_sha256'] = hashlib.sha256(open(z, 'rb').read()).hexdigest()
    json.dump(rep, open(a.out.rstrip('/') + '.report.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(rep, indent=1, ensure_ascii=False))
if __name__ == '__main__': main()
