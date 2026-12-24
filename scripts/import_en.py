#!/usr/bin/env python3
"""English translation layer for BASE texts, from Sefaria's official bulk export only. Output contract: docs/ENGLISH_LAYER.md.

  python3 scripts/import_en.py build  --work DIR [--id tanakh-genesis ...] [--cat tanakh]   # -> DIR/out/en/<id>/<sec>.json + DIR/reports/<id>.json
  python3 scripts/import_en.py index  --work DIR                                            # -> DIR/out/en/index.json, DIR/summary.json
  CLOUDFLARE_API_TOKEN=... python3 scripts/import_en.py upload --work DIR [--per5min 540]    # resumable (DIR/uploaded.json); writes only en/ keys

Alignment: the Hebrew base version named in docs/ledger/ledger.csv is cut again with the same rules as the importers; section ids must equal the live
catalog, and sample sections must equal the live /api/section text, or the whole book is skipped. A section is skipped when the English has more
segments than the Hebrew, when a complete version is short there, or when segment lengths fit a shifted numbering better than ours."""
import argparse, collections, concurrent.futures as cf, csv, difflib, glob, hashlib, html, json, math, os, re, statistics, sys, threading, time, urllib.parse, urllib.request
from html.parser import HTMLParser
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path[:0] = [HERE, os.path.join(HERE, 'divine_name')]
import names, names_en
from audit_licenses import RANK, get as http_get, head_meta, norm
SITE = 'https://torah-world.yosefrosner39.workers.dev'
BOOKS = 'https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/books.json'
ORDER = ['tanakh', 'mishnah', 'bavli', 'halakhah', 'midrash', 'musar', 'yerushalmi', 'tosefta', 'jewishthought', 'chasidut', 'kabbalah', 'liturgy', 'secondtemple', 'responsa']
CHUNK = int(re.search(r'^CHUNK\s*=\s*(\d+)', open(os.path.join(HERE, 'import_thought.py')).read(), re.M).group(1))
# owner decision 2026-12-25: the William Davidson (Steinsaltz) English is used for the Bavli (readers can block it, public/profile.js); other Koren/Steinsaltz stay out; not translations or not suitable: emoji, AI output, other languages
DAVIDSON = re.compile(r'^William Davidson Edition - English$')
EXCLUDE = re.compile(r'(?i)davidson|steinsaltz|koren|emoji|\bAI\b|gpt|\bGerman\b|Deutsch|fran[cç]ais|espa[nñ]ol|traduc|tradu[zç]|into Hebrew|yiddish|artscroll|oz vehadar')
PREF = ['JPS 1917', 'Metsudah Chumash', 'Kulp', 'Silverstein', 'published by JPS', 'Touger', 'Minor Tractates', 'Guggenheimer', 'Hyamson', 'Sefaria Midrash Rabbah', 'Open Mishnah', 'Metsudah', 'Eighteen Treatises', 'Feuer', 'Glazer']
LAST = re.compile(r'(?i)gender|with onkelos|contemporary torah|modernized|jewish english')

# ---------- html ----------
OK = {'b', 'i', 'small', 'big', 'br', 'strong', 'em'}; DROP = {'script', 'style', 'sup'}; VOID = {'br', 'img', 'hr', 'input', 'wbr', 'meta', 'link'}
class Clean(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=True); s.o = []; s.st = []; s.drop = 0
    def handle_starttag(s, t, a):
        c = dict(a).get('class') or ''
        if t in VOID:
            if not s.drop: s.o.append('<br/>' if t in ('br', 'hr') else '')
            return
        d = t in DROP or 'footnote' in c
        s.st.append((t, d)); s.drop += d
        if not s.drop and t in OK: s.o.append(f'<{t}>')
        elif not s.drop and t in ('p', 'div', 'li') and s.o: s.o.append(' ')
    def handle_startendtag(s, t, a):
        if t == 'br' and not s.drop: s.o.append('<br/>')
    def handle_endtag(s, t):
        if not any(x[0] == t for x in s.st): return
        while s.st:
            x, d = s.st.pop()
            if not s.drop and x in OK: s.o.append(f'</{x}>')
            s.drop -= d
            if x == t: break
    def handle_data(s, d):
        if not s.drop: s.o.append(d.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))
def clean_en(x):
    p = Clean(); p.feed(x); p.close()
    while p.st:
        t, d = p.st.pop()
        if not p.drop and t in OK: p.o.append(f'</{t}>')
        p.drop -= d
    s = ''.join(p.o)
    for _ in range(3): s = re.sub(r'<(b|i|small|big|strong|em)>\s*</\1>', ' ', s)
    s = re.sub(r'[\s\u00a0]+', ' ', s).strip()
    s = re.sub(r'^(?:<br/>\s*)+|(?:\s*<br/>)+$', '', s)
    return names_en.rewrite_en(s) if re.search(r'\w', re.sub('<[^>]*>', '', s)) else ''

ENW = re.compile(r'(?i)\b(?:the|and|of|to|is|that|in|he|it|for|with|his)\b'); FRW = re.compile(r'(?i)\b(?:de|la|que|el|los|las|del|por|con|une|les|des|est|et|dans|pour|der|und|das|nicht|ist|não|uma|com|os)\b')
def foreign(s):
    t = re.sub('<[^>]*>', '', s); return len(FRW.findall(t)) > max(3, 1.5 * len(ENW.findall(t)))

def flat(x):
    if isinstance(x, list):
        for y in x: yield from flat(y)
    elif isinstance(x, str): yield x
def he_txt(x): return re.sub(r'[^\u05d0-\u05ea]', '', names.rewrite(re.sub(r'<[^>]*>', '', re.sub(r'<sup[^>]*>.*?</sup>|<i class="footnote">.*?</i>', '', ' '.join(flat(x)), flags=re.S)))[0]) if x else ''
def has(x): return any(s.strip() for s in flat(x))
def depth(x): return 1 + max((depth(y) for y in x), default=0) if isinstance(x, list) else 0

# ---------- sections: (sec, path of dict keys and list indexes, offset, raw segments) ----------
def leaves(t, p=()):
    if isinstance(t, dict):
        for k, v in t.items(): yield from leaves(v, p + (k,))
    elif isinstance(t, list): yield p, t
def amud(i): return f'{i // 2 + 1}{"ab"[i % 2]}'
def s_core(t, name):
    p = ()
    if isinstance(t, dict):
        k = '' if isinstance(t.get(''), list) else next((k for k, v in t.items() if isinstance(v, list)), None)
        if k is None: return []
        p = (k,); t = t[k]
    return [(name(i), p + (i,), 0, x if isinstance(x, list) else [x]) for i, x in enumerate(t) if has(x)]
def s_walk(t):     # import_more_b.build_sections
    lv = list(leaves(t)); out = []; single = len(lv) == 1
    for p, l in lv:
        secs = [(None, l)] if all(isinstance(x, str) or x is None for x in l) else [(i, x if isinstance(x, list) else [x] if isinstance(x, str) else []) for i, x in enumerate(l)]
        for i, raw in secs:
            if has(raw): out.append((str((i or 0) + 1) if single else str(len(out) + 1), p + (() if i is None else (i,)), 0, raw))
    return out
def s_yer(t):
    if not isinstance(t, list): return []
    return [(f'{c + 1}.{h + 1}', (c, h), 0, x if isinstance(x, list) else [x]) for c, ch in enumerate(t) if isinstance(ch, list) for h, x in enumerate(ch) if has(x)]
def s_thought(t):  # import_thought.sections_of
    out = []
    def fl(l, pre, p):
        if depth(l) <= 1:
            ix = [i for i, x in enumerate(l) if isinstance(x, str)]
            if len(ix) != len(l): return
            for k in range(0, len(l), CHUNK): out.append((f'{pre}{k // CHUNK + 1}', p, k, l[k:k + CHUNK]))
        else:
            for i, x in enumerate(l):
                if isinstance(x, str): x = [x]
                if isinstance(x, list) and has(x): out.append((f'{pre}{i + 1}', p + (i,), 0, x))
    if isinstance(t, list): fl(t, '', ())
    elif isinstance(t, dict):
        for k, (p, l) in enumerate(leaves(t)): fl(l, f'{k + 1}.', p)
    seen = set(); return [x for x in out if has(x[3]) and not (x[0] in seen or seen.add(x[0]))]
STRATS = [('walk', s_walk), ('thought', s_thought), ('yer', s_yer), ('core', lambda t: s_core(t, lambda i: str(i + 1))), ('daf', lambda t: s_core(t, amud))]

def en_part(t, p, off, n_chunk):
    """raw English segments at the same address; None = no text there; 'shape' = different structure"""
    for k in p:
        if isinstance(k, str):
            if not isinstance(t, dict) or k not in t: return None
        elif not isinstance(t, list): return 'shape' if t else None
        elif k >= len(t): return None
        t = t[k]
    if not t or not has(t): return None
    if not isinstance(t, list): return 'shape'
    return t[off:off + n_chunk] if n_chunk else t

def corr(a, b):
    if len(a) < 5 or len(set(a)) < 2 or len(set(b)) < 2: return None
    try: return statistics.correlation(a, b)
    except statistics.StatisticsError: return None
def shift_r(hl, el):
    """correlation of log lengths at shift 0, and the best of shifts -1/+1"""
    def r(d):
        ps = [(math.log(hl[i]), math.log(el[i + d])) for i in range(len(hl)) if 0 <= i + d < len(el) and hl[i] and el[i + d]]
        return corr([p[0] for p in ps], [p[1] for p in ps]) if ps else None
    o = [x for x in (r(-1), r(1)) if x is not None]
    return r(0), max(o) if o else None

def live(bid, sec):
    # our own site refuses Python's default client name (403); send an honest one
    q = urllib.request.Request(f'{SITE}/api/section?work={urllib.parse.quote(bid)}&sec={urllib.parse.quote(sec)}', headers={'User-Agent': 'torah-world-import/1.0'})
    for i in range(4):
        try:
            with urllib.request.urlopen(q, timeout=60) as r: d = json.load(r); break
        except Exception:
            if i == 3: raise
            time.sleep(2 * (i + 1))
    return [x.get('he') or '' for x in d['segments']]

# ---------- one book ----------
def export(url, tries=4): return json.loads(http_get(url, tries=tries))
def commentary(cats): return any(re.search('ommentary|Rishonim on|Acharonim on|^Targum$', c) for c in cats)
def build(job):
    b, base, hebs, ens, work = job; bid = b['id']; rep = dict(id=bid, title=b['title'], total=len(b['secs']), log=[], secs=0); log = rep['log']
    def finish(why=None):
        if why: rep['skipped'] = why
        os.makedirs(work + '/reports', exist_ok=True); json.dump(rep, open(f'{work}/reports/{bid}.json', 'w'), ensure_ascii=False, indent=1); return rep
    try:
        vers = []
        for e in ens:
            name = e['versionTitle']; lang = re.search(r'\[([a-z]{2,3})\]\s*$', name) or re.search(r'\[([a-z]{2,3})\]', name)
            if lang and lang[1] != 'en': log.append([name, 'not English: ' + lang[1]]); continue
            m = head_meta(e['json_url']); lic = norm(m.get('license'))
            if not lic: log.append([name, f"license not allowed: {m.get('license')}"]); continue
            if not (DAVIDSON.search(name) and bid.startswith('bavli-')) and (EXCLUDE.search(name) or re.search(r'(?i)koren|steinsaltz', str(m.get('versionSource')))): log.append([name, 'excluded by rule']); continue
            d = export(e['json_url']); lic = norm(d.get('license'))
            al = d.get('actualLanguage')
            if not lic or (al and al != 'en'): log.append([name, f'license/language on full file: {d.get("license")} {al}']); continue
            sample = ' '.join(list(flat([l for _, l in leaves(d['text'])]))[:400])
            if len(re.findall('[\u05d0-\u05ea\u0400-\u04ff\u0600-\u06ff]', sample)) > len(re.findall('[A-Za-z]', sample)): log.append([name, 'text is not in Latin letters']); continue
            fw = len(re.findall(r'(?i)\b(?:the|and|of|to|is|that)\b', sample)); nw = len(re.findall(r'[A-Za-z]+', sample))
            if nw > 60 and fw / nw < 0.08: log.append([name, 'text does not look English']); continue
            src = str(d.get('versionSource') or ''); src = src if re.match(r'https?://', src) else 'https://www.sefaria.org'
            vers.append(dict(title=names_en.rewrite_en(d.get('versionTitle') or name), license=lic, source=src, text=d['text']))
        if not vers: return finish('no usable English version')
        vn = lambda t: re.sub(r'[^\w]', '', t.lower())   # books.json drops punctuation from version titles
        cand = sorted(hebs, key=lambda x: (x['versionTitle'] != base['version'], vn(x['versionTitle']) != vn(base['version'])))
        exact = cand and vn(cand[0]['versionTitle']) == vn(base['version'])
        want = b['secs']; best = None
        for h in cand[:1] if exact else cand[:8]:   # version gone from the export: any version whose text equals the live site will do
            text = export(h['json_url'])['text']
            for n, f in STRATS:
                try: ss = f(text)
                except Exception: continue
                if [s[0] for s in ss] == want: best = (n, ss); break
            if best: break
        if not best: return finish('our section ids could not be rebuilt from the base text' + ('' if exact else f" (base version not in export: {base['version']})"))
        if not exact: log.append(['base text', f"base version {base['version']!r} not in export; used {h['versionTitle']!r} after comparing with the live site"])
        rep['strategy'], secs = best
        def same(i):
            """is the rebuilt Hebrew section the one the site shows? (same count, same text per segment; small edits allowed)"""
            sec, _, _, raw = secs[i]; lt = [he_txt(x) for x in live(bid, sec)]; mine = [he_txt(x) for x in raw]
            if len(mine) != len(lt): return False
            return all(x == y or difflib.SequenceMatcher(None, x[:300], y[:300], autojunk=False).ratio() > 0.75 for x, y in zip(mine, lt))
        pick = sorted({0, len(secs) // 4, len(secs) // 2, 3 * len(secs) // 4, len(secs) - 1})
        wrong = {secs[i][0] for i in pick if not same(i)}
        if wrong or not exact:      # the export changed since our import: compare every section and keep only the identical ones
            if len(secs) > 800: return finish(f'live sections {sorted(wrong)} differ from the rebuilt ones; book too long to compare fully')
            wrong = {secs[i][0] for i in range(len(secs)) if not same(i)}
            log.append(['base text', f'{len(wrong)} of {len(secs)} live sections differ from the current export, skipped: ' + ' '.join(sorted(wrong)[:40])])
            secs = [x for x in secs if x[0] not in wrong]
            if not secs: return finish('no live section equals the rebuilt base text')
        rep['live_checked'] = 'all' if wrong else [secs[i][0] for i in pick]
        hl = {s[0]: [len(he_txt(x)) for x in s[3]] for s in secs}; nseg = sum(1 for v in hl.values() for x in v if x)
        for v in vers:
            v['s'] = {}; raw = {}; eq = 0
            for sec, p, off, r in secs:
                x = en_part(v['text'], p, off, CHUNK if best[0] == 'thought' and depth(r) <= 1 and p and off or best[0] == 'thought' and len(r) == CHUNK else 0)
                if x is None: continue
                if x == 'shape': log.append([v['title'], sec, 'different structure']); continue
                while x and not has(x[-1]): x = x[:-1]
                raw[sec] = x; eq += len(x) == len(r)
            complete = len(raw) >= 3 and eq >= 0.8 * len(raw); rs = []
            for sec, x in raw.items():
                H = hl[sec]
                if len(x) > len(H): log.append([v['title'], sec, f'more English segments than Hebrew ({len(x)}>{len(H)})']); continue
                seg = [clean_en(' '.join(flat(y))) if y else '' for y in x]; el = [len(re.sub('<[^>]*>', '', y)) for y in seg]
                r0, r1 = shift_r(H, el)
                if r0 is not None: rs.append(r0)
                # equal counts were right in every case read by eye (Lamentations, Proverbs 9, Yevamot 9 ...), so there the bar for "shifted" is high
                full = len(x) == len(H)
                if r0 is not None and r1 is not None and (r1 > 0.85 and r1 > r0 + 0.5 and len(H) >= 12 if full else r1 > 0.5 and r1 > r0 + 0.25): log.append([v['title'], sec, f'lengths fit shifted numbering better (r0={r0:.2f}, shifted={r1:.2f})']); continue
                if len(x) < len(H) and complete and not (r0 is not None and r0 >= 0.6): log.append([v['title'], sec, f'complete version is short here ({len(x)}<{len(H)})']); continue
                nf = sum(map(foreign, seg))
                if nf: log.append([v['title'], sec, f'segments in another language left out ({nf})']); seg = ['' if foreign(y) else y for y in seg]
                if any(y and not hh for y, hh in zip(seg, H)): log.append([v['title'], sec, 'English where the Hebrew segment is empty']); continue
                if any(seg): v['s'][sec] = {str(i + 1): y for i, y in enumerate(seg) if y}
            v['r'] = round(statistics.median(rs), 2) if rs else None
            if v['r'] is not None and len(rs) >= 3 and v['r'] < 0.35 and eq < 0.8 * len(raw): log.append([v['title'], f"whole version dropped: lengths do not follow the Hebrew (median r={v['r']})"]); v['s'] = {}
            v['cov'] = sum(len(x) for x in v['s'].values()) / max(1, nseg)
            del v['text']
        vers = [v for v in vers if v['s']]
        if not vers: return finish('no version aligned')
        def rank(v): return 99 if LAST.search(v['title']) else next((i for i, p in enumerate(PREF) if p in v['title']), 50)
        odir = f'{work}/out/en/{bid}'; os.makedirs(odir, exist_ok=True)
        for f in glob.glob(odir + '/*.json'): os.remove(f)
        main = collections.Counter(); bad = []
        for sec, _, _, r in secs:
            n = sum(1 for x in hl[sec] if x)
            vs = sorted((v for v in vers if sec in v['s']), key=lambda v: (-round(len(v['s'][sec]) / n * 4), rank(v), -v['cov'], RANK[v['license']], v['title']))
            uq = []
            for v in vs:   # the same translation under two names is shown once
                if not any(sum(u['s'][sec].get(k) == y for k, y in v['s'][sec].items()) >= 0.8 * len(v['s'][sec]) for u in uq): uq.append(v)
            vs = uq[:3]
            if not vs: continue
            doc = dict(schema=1, work=bid, sec=sec, versions=[dict(title=v['title'], license=v['license'], source=v['source'], seg=v['s'][sec]) for v in vs])
            for v in vs:
                for y in [v['title'], *v['s'][sec].values()]:
                    q = names_en.scan(y)
                    if q: bad.append([sec, v['title'], q[:3]])
            main[vs[0]['title']] += 1; json.dump(doc, open(f'{odir}/{sec}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        used = {}
        rep.update(secs=sum(main.values()), main=main.most_common(1)[0][0], forbidden=bad[:20], versions=[dict(title=v['title'], license=v['license'], source=v['source'], sections=len(v['s']), coverage=round(v['cov'], 3), r=v['r']) for v in vers])
        return finish()
    except Exception as e: return finish('error: ' + repr(e)[:200])

def cached(work, name, url):
    p = f'{work}/{name}'
    if not os.path.exists(p): os.makedirs(work, exist_ok=True); open(p, 'wb').write(urllib.request.urlopen(url, timeout=300).read())
    return json.load(open(p))

def cmd_build(a):
    C = cached(a.work, 'catalog.json', urllib.request.Request(SITE + '/api/catalog', headers={'User-Agent': 'torah-world-import/1.0'})); C = C['books'] if isinstance(C, dict) else C
    he, en = collections.defaultdict(list), collections.defaultdict(list)
    for v in cached(a.work, 'books.json', BOOKS)['books']:
        if v['versionTitle'] != 'merged': (he if v['language'] == 'Hebrew' else en)[v['title']].append(v)
    led = {}
    for x in csv.DictReader(open(os.path.join(ROOT, 'docs/ledger/ledger.csv'))):
        if x['role'] == 'base': led[x['book_id']] = dict(title=x['title'] or x['book'], version=x['version'])
    jobs = []
    for b in C:
        if (a.id and b['id'] not in a.id) or (a.cat and b['id'].split('-')[0] not in a.cat): continue
        base = led.get(b['id']); t = base and base['title']
        if not t or not en[t] or commentary(en[t][0]['categories']): continue
        if os.path.exists(f"{a.work}/reports/{b['id']}.json") and not a.force: continue
        jobs.append((b, base, he[t], en[t], a.work))
    jobs.sort(key=lambda j: (ORDER.index(j[0]['id'].split('-')[0]), 'mishneh-torah' not in j[0]['id'], 'shulchan-arukh' not in j[0]['id'], j[0]['order']))
    print(len(jobs), 'books', flush=True)
    with cf.ProcessPoolExecutor(a.procs) as ex:
        for i, r in enumerate(ex.map(build, jobs)):
            if len(jobs) < 30 or i % 50 == 0 or r.get('forbidden'): print(r['id'], f"{r['secs']}/{r['total']}", r.get('main') or r.get('skipped'), (r.get('forbidden') or [])[:2], flush=True)

def fix(f):
    """apply the current name rules once more to a built file; returns forbidden forms still there"""
    d = json.load(open(f)); n = json.loads(json.dumps(d)); bad = []
    for v in n['versions']:
        v['title'] = names_en.rewrite_en(v['title']); v['seg'] = {k: names_en.rewrite_en(x) for k, x in v['seg'].items()}
        bad += [[d['work'], d['sec'], q] for x in [v['title'], *v['seg'].values()] for q in [names_en.scan(x)] if q]
    if n != d: json.dump(n, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    return bad, n != d

def cmd_index(a):
    with cf.ProcessPoolExecutor(4) as ex: fx = list(ex.map(fix, glob.glob(a.work + '/out/en/*/*.json'), chunksize=100))
    print(len(fx), 'files checked for holy names,', sum(x[1] for x in fx), 'rewritten; forbidden left:', [y for x in fx for y in x[0]][:10])
    books = {}; S = collections.Counter(); lic = collections.Counter(); skip = collections.Counter(); why = collections.Counter(); bad = []
    for f in sorted(glob.glob(a.work + '/reports/*.json')):
        r = json.load(open(f)); c = r['id'].split('-')[0]
        if r.get('skipped'): skip[re.sub(r'[\d:].*', '', r['skipped'])[:60]] += 1
        for l in r['log']: why[re.sub(r'[\d(].*', '', l[-1]).strip()[:60]] += 1
        if r['secs']:
            books[r['id']] = dict(secs=r['secs'], total=r['total'], version=r['main']); S[c + ' books'] += 1; S[c + ' secs'] += r['secs']
            for v in r['versions']: lic[v['license']] += 1
    json.dump(dict(schema=1, books=books), open(a.work + '/out/en/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    out = dict(books=len(books), sections=sum(b['secs'] for b in books.values()), by_cat=dict(S), versions_by_license=dict(lic), books_skipped=dict(skip), log_reasons=dict(why.most_common(25)), forbidden=[y for x in fx for y in x[0]])
    json.dump(out, open(a.work + '/summary.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1)[:5000])

def cmd_upload(a):
    import upload_r2 as U
    if not U.TOKEN: sys.exit('CLOUDFLARE_API_TOKEN missing')
    base = f"{U.API}/accounts/{U.account()}/r2/buckets/{os.environ.get('R2_BUCKET', 'torah-world-data')}/objects/"
    sf = a.work + '/uploaded.json'; done = json.load(open(sf)) if os.path.exists(sf) else {}; lock = threading.Lock(); nxt = [time.time()]; gap = 300 / min(a.per5min, 590); fail = []; n = [0]
    cur = ''; lst = base.rstrip('/')     # what is really in the bucket (the etag of an object is its md5), so a lost work folder can be rebuilt and resumed
    while True:
        d = json.loads(U.call('GET', f'{lst}?prefix=en/&per_page=1000' + (f'&cursor={urllib.parse.quote(cur)}' if cur else ''))[1])
        done.update({o['key']: o['etag'].strip('"') for o in d['result'] if o['key'] != 'en/index.json'}); cur = (d.get('result_info') or {}).get('cursor')
        if not cur or not (d['result_info'].get('is_truncated')): break
    ids = [r for r in json.load(open(a.work + '/out/en/index.json'))['books'] if not a.cat or r.split('-')[0] in a.cat]
    ids.sort(key=lambda i: (ORDER.index(i.split('-')[0]), 'mishneh-torah' not in i, 'shulchan-arukh' not in i, i))
    files = [f for i in ids for f in sorted(glob.glob(f'{a.work}/out/en/{glob.escape(i)}/*.json'))]
    def put(path):
        key = os.path.relpath(path, a.work + '/out').replace(os.sep, '/'); raw = open(path, 'rb').read(); h = hashlib.md5(raw).hexdigest()
        if not key.startswith('en/') or '..' in key: raise SystemExit('refusing key ' + key)
        if done.get(key) == h: return
        for s in (x for d in [json.loads(raw)] for v in d.get('versions', []) for x in [v['title'], *v['seg'].values()]):
            if names_en.scan(s): fail.append((key, 'forbidden name ' + str(names_en.scan(s)[:2]))); return
        with lock: t = max(nxt[0], time.time()); nxt[0] = t + gap
        time.sleep(max(0, t - time.time()))
        try: U.call('PUT', base + urllib.parse.quote(key, safe='/'), raw, 'application/json; charset=utf-8')
        except Exception as e: fail.append((key, str(e)[:150])); return
        with lock:
            done[key] = h; n[0] += 1
            if n[0] % 100 == 0: json.dump(done, open(sf + '.tmp', 'w')); os.replace(sf + '.tmp', sf)
            if n[0] % 500 == 0: print(n[0], 'uploaded; total', len(done), 'of', len(files), flush=True); partial()
    def partial():
        """live index lists only books whose built sections are all uploaded"""
        full = json.load(open(a.work + '/out/en/index.json')); cnt = collections.Counter(k.split('/')[1] for k in done if k.count('/') == 2)
        full['books'] = {k: v for k, v in full['books'].items() if cnt[k] >= v['secs']}
        U.call('PUT', base + 'en/index.json', json.dumps(full, ensure_ascii=False, separators=(',', ':')).encode(), 'application/json; charset=utf-8'); return len(full['books'])
    print(len(files), 'files,', len(done), 'already uploaded', flush=True)
    with cf.ThreadPoolExecutor(3) as ex: list(ex.map(put, files))
    json.dump(done, open(sf, 'w')); print('done:', n[0], 'new,', len(done), 'total,', len(fail), 'failed; books in live index:', partial())
    for x in fail[:10]: print('FAILED', *x)
    sys.exit(1 if fail else 0)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['build', 'index', 'upload']); ap.add_argument('--work', required=True); ap.add_argument('--id', nargs='*'); ap.add_argument('--cat', nargs='*')
    ap.add_argument('--procs', type=int, default=8); ap.add_argument('--force', action='store_true'); ap.add_argument('--per5min', type=int, default=540); a = ap.parse_args()
    {'build': cmd_build, 'index': cmd_index, 'upload': cmd_upload}[a.cmd](a)
