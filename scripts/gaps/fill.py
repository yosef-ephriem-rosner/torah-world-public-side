#!/usr/bin/env python3
"""Fill the missing parts of live seforim from the other allowed Sefaria versions (docs/gaps/coverage/*.json lists the seforim).
  fill.py plan  ID...            what each other version would add (words, license); nothing is written
  fill.py build ID... --out DIR  writes the full sefer (all sections, manifest, catalog entry) for upload_pack.py
Section ids, segment numbers and attached mefarshim of the live sefer stay as they are: segments are only added where the live text has none, and new sections get new ids ("f..." when the sefer is numbered
in one row). A part is not added when more than a fifth of its word groups already stand in the sefer (another division of the same text). Needs books.json of Sefaria-Export (--books) and CLOUDFLARE_API_TOKEN."""
import argparse, collections, copy, datetime, json, os, re, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..'), os.path.join(H, '..', 'divine_name')]
import names, upload_r2 as u, import_more_b as mb
LET = re.compile('[\u05d0-\u05ea]+')
def lets(s): return ' '.join(LET.findall(re.sub('[\u0591-\u05c7]', '', re.sub(r'<[^>]+>', '', s))))
def key(s): return re.sub('[אהדק]', 'א', lets(s)).replace(' ', '')      # the same for a holy name in full and in changed form
def words(s): return len(lets(s).split())
def grams(s, n=4): w = lets(s).split(); return [' '.join(w[i:i + n]) for i in range(len(w) - n + 1)]
BASE = None
def r2(key):
    global BASE
    BASE = BASE or f'{u.API}/accounts/{u.account()}/r2/buckets/torah-world-data/objects/'
    return json.loads(r2b(key))
def r2b(key): return u.call('GET', BASE + urllib.parse.quote(key, safe='/'), tries=5)[1]
def live(bid, secs, cache):
    p = os.path.join(cache, bid + '.json')
    if os.path.exists(p): return json.load(open(p))
    try:
        ix = r2(f'packs/{bid}/index.json'); F = [r2b(f'packs/{bid}/{f}') for f in ix['files']]; d = {s: json.loads(F[f][o:o + n]) for s, (f, o, n) in ix['secs'].items()}
    except RuntimeError:
        with ThreadPoolExecutor(6) as ex: d = dict(zip(secs, ex.map(lambda s: r2(f'sections/{bid.replace("-", "/", 1)}/{s}.json'), secs)))
    os.makedirs(cache, exist_ok=True); json.dump(d, open(p, 'w')); return d
def table(text):
    """{(path, idx): [segment texts]} with the holy names already in changed form"""
    return {(s['path'], s['idx']): s['segs'] for s in mb.build_sections(names.walk(text, names.NEW()), {})}
def load(bid, a, cat, use, by):
    b = cat[bid]; title = use[bid]['book']; V = use[bid]['version'].strip(); docs = live(bid, b['secs'], a.cache); vs = []
    for e in by[title]:
        d = mb.fetch(e['json_url'], tries=3); lic, rank = mb.norm_license(d.get('license')); 
        if not lic and 'wikisource.org' in (d.get('versionSource') or ''): lic, rank = 'CC-BY-SA', 2      # Hebrew Wikisource: CC BY-SA 4.0, whatever Sefaria writes
        vs.append(dict(v=e['versionTitle'].strip(), lic=lic, rank=rank if lic else 9, raw=d.get('license'), src=d.get('versionSource'), t=table(d['text']), order=[(s['path'], s['idx']) for s in mb.build_sections(d['text'], {})]))
    cur = [x for x in vs if x['v'] == V]
    if not cur: return None
    sig = collections.defaultdict(list)
    for k, segs in cur[0]['t'].items(): sig[key(' '.join(segs))].append(k)
    where, lost = {}, []
    for s in b['secs']:
        q = sig.get(key(' '.join(docs[s]['text']['segments'])))
        if q: where[s] = q.pop(0) if len(q) > 1 else q[0]
        else: lost.append(s)
    split = {}                                                       # a long section that stands on the site in several pieces (93.1, 93.2 ...): nothing is added inside it
    J = collections.defaultdict(list)
    for k, segs in cur[0]['t'].items():
        if k not in where.values(): J[key(' '.join(segs))].append(k)
    i = 0
    while i < len(lost):
        txt = ''; hit = None
        for j in range(i, min(i + 60, len(lost))):
            txt += key(' '.join(docs[lost[j]]['text']['segments']))
            if txt in J: hit = j; break
        if hit is None: i += 1; continue
        for s in lost[i:hit + 1]: split[s] = J[txt][0]
        i = hit + 1
    lost = [s for s in lost if s not in split]
    return b, title, docs, vs, cur[0], where, lost, split
def fill(bid, a, cat, use, by):
    r = load(bid, a, cat, use, by)
    if not r: return bid, 'version not found', None
    b, title, docs, vs, cur, where, lost, split = r
    if len(lost) > 0.06 * len(b['secs']): return bid, f'{len(lost)} of {len(b["secs"])} live sections do not match their version, e.g. {lost[:3]}', None
    if len(set(where.values())) != len(where): return bid, 'two live sections have one place', None
    G = set(g for d in docs.values() for x in d['text']['segments'] for g in grams(x)); back = {k: s for s, k in where.items()}
    shut = set(split.values())
    ok = sorted((x for x in vs if x is not cur and (x['lic'] or x['v'] in a.unknown) and (not a.only or x['v'] in a.only)), key=lambda x: (x['rank'], -sum(words(q) for t in x['t'].values() for q in t)))
    if a.cmd == 'plan': ok = sorted((x for x in vs if x is not cur), key=lambda x: (x['rank'], -sum(words(q) for t in x['t'].values() for q in t)))
    out = copy.deepcopy(docs); new = {}; stat = collections.Counter(); dup = collections.Counter(); mixed = collections.defaultdict(dict)
    for x in ok:
        for k, segs in x['t'].items():
            if k in shut: continue
            have = out[back[k]]['text']['segments'] if k in back else (new[k][1] if k in new else None)
            add = {i: q for i, q in enumerate(segs) if words(q) and (have is None or i >= len(have) or not words(have[i]))}
            if not add: continue
            g = [z for q in add.values() for z in grams(q)]; n = sum(words(q) for q in add.values())
            if g and sum(z in G for z in g) > 0.2 * len(g): dup[x['v']] += n; continue
            if have is None: new[k] = (x, [segs[i] if i in add else '' for i in range(len(segs))])
            else:
                for i, q in sorted(add.items()):
                    while len(have) <= i: have.append('')
                    have[i] = q
                if k in back: mixed[back[k]][x['v']] = x
            stat[x['v']] += n; G.update(g)
    return bid, None, dict(b=b, title=title, cur=cur, vs=vs, out=out, new=new, stat=stat, dup=dup, mixed=mixed, where=where, back=back, split=split, lost=lost)
def schema(title):
    """{English node title or key: (place in the sefer, Hebrew title)}; '' (the main text) stands where the schema has it"""
    try: sch = mb.fetch(mb.SCHEMA_URL % urllib.parse.quote(title.replace(' ', '_')), tries=2)['schema']
    except Exception: return {}
    m = {}
    def go(n):
        for t in {n.get('key'), n.get('title'), n.get('enTitle')} | {x['text'] for x in n.get('titles') or [] if x.get('lang') == 'en' and x.get('primary')}:
            if t is not None: m.setdefault('' if t == 'default' else t, (len(m), n.get('heTitle') or next((x['text'] for x in n.get('titles') or [] if x.get('lang') == 'he' and x.get('primary')), None)))
        for c in n.get('nodes') or []: go(c)
    for c in sch.get('nodes') or []: go(c)
    return m
def build(bid, R, a):
    b, cur = R['b'], R['cur']; sc = schema(R['title']); hem = {k: v[1] for k, v in sc.items()}; order = []                     # reading order: that of the version with most sections, others put in behind their neighbour
    for x in sorted([v for v in R['vs']], key=lambda v: -len(v['order'])):
        for i, k in enumerate(x['order']):
            if k in order: continue
            j = next((order.index(q) for q in reversed(x['order'][:i]) if q in order), -1); order.insert(j + 1, k)
    if len({k[0] for k in order}) == 1 and all(k[1] for k in order): order.sort(key=lambda k: k[1])
    if sc and all(q in sc for k in order for q in k[0]): order.sort(key=lambda k: ([sc[q][0] for q in k[0]], k[1] or 0))
    else: print('   order by neighbours', bid)
    num = lambda k: f' {k[1]}' if k[1] else ''
    def label(k): return (' · '.join(hem.get(q) or q for q in k[0] if q) + num(k)).strip()
    def label_en(k): return (' · '.join(q for q in k[0] if q) + num(k)).strip()
    def relabel(s, k, piece):                                        # English headings of the first import -> the Hebrew headings of the sefer
        old = lab0[s]; t = old.split()[-1]
        if not re.search('[A-Za-z]', old) or not all(hem.get(q) for q in k[0] if q): return label(k) if old in (label_en(k), label_en((k[0], None))) else old
        return label(k) + (' ' + t if piece and re.fullmatch('[א-ת]{1,3}', t) else '')
    natural = all(k[1] and s == str(k[1]) for s, k in R['where'].items()); work = bid.replace('-', '/', 1); ref = next(iter(R['out'].values())); secs, lab = [], {}; lab0 = b.get('secLabels') or {}; docs = {}
    shut = set(R['split'].values()); natural = natural and not shut
    note = lambda x: dict(version=x['v'], license=x['lic'] or 'CC-BY-NC', source=x['src'])
    for k in order:
        if k in shut:
            for s in [q for q in b['secs'] if R['split'].get(q) == k]:
                secs.append(s); docs[s] = R['out'][s]
                if s in lab0: lab[s] = relabel(s, k, True)
            continue
        if k in R['back']:
            s = R['back'][k]; d = R['out'][s]
            if s in R['mixed']:
                m = list(R['mixed'][s].values()); d['text']['version'] += ' (missing parts from: ' + '; '.join(x['v'] for x in m) + ')'; st = sorted([d['text']['license']] + [x['lic'] or 'CC-BY-NC' for x in m], key=lambda l: ('NC' in l, 'SA' in l, 'BY' in l)); d['text']['license'] = 'CC-BY-NC-SA' if any('NC' in l for l in st) and any('SA' in l for l in st) else st[-1]
            if s in lab0: lab[s] = relabel(s, k, False)
        elif k in R['new']:
            x, segs = R['new'][k]; s = str(k[1]) if natural and k[1] else 'f%04d' % (len([q for q in secs if q[0] == 'f']) + 1)
            while s in R['where'] or s in docs: s += 'x'
            d = {'schema': 1, 'work': work, 'sec': s, 'book': ref['book'], 'kind': ref['kind'], 'text': {**note(x), 'segments': segs}, 'commentary': []}
            if s[0] == 'f': lab[s] = label(k) or R['b']['he']
        else: continue
        secs.append(s); docs[s] = d
    for s in b['secs']:                                              # a few live sections whose place is not known: they stay behind their old neighbour
        if s in R['lost']:
            i = b['secs'].index(s); j = secs.index(b['secs'][i - 1]) + 1 if i else 0; secs.insert(j, s); docs[s] = R['out'][s]
            if s in lab0: lab[s] = lab0[s]
    assert set(R['lost']) | set(R['where']) | set(R['split']) <= set(secs) and len(secs) == len(set(secs)), 'a live section would be lost'
    o = os.path.join(a.out, 'sections', work); os.makedirs(o, exist_ok=True); os.makedirs(os.path.join(a.out, 'manifest'), exist_ok=True)
    for s in secs: json.dump(docs[s], open(os.path.join(o, s + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'); e = {**b, 'secs': secs, 'generated': now}
    if lab: e['secLabels'] = lab
    try: man = r2('manifest/' + bid + '.json')
    except RuntimeError: man = {'id': bid, 'work': work, 'book': R['title'], 'base': note(cur), 'commentaries': []}
    man['catalog_entry'] = e; man['sections'] = len(secs); man['filled'] = [{**note(x), 'words': R['stat'][x['v']]} for x in R['vs'] if R['stat'][x['v']]]; man['filled_on'] = now
    man['commentaries'] = (man.get('commentaries') or []) + [{'title': R['title'], 'who': 'missing parts of the text', **note(x)} for x in R['vs'] if R['stat'][x['v']]]
    json.dump(man, open(os.path.join(a.out, 'manifest', bid + '.json'), 'w'), ensure_ascii=False, indent=1); return e
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['plan', 'build']); ap.add_argument('ids', nargs='+'); ap.add_argument('--out'); ap.add_argument('--cache', default='/tmp/fill-cache'); ap.add_argument('--books', required=True)
    ap.add_argument('--catalog', required=True); ap.add_argument('--only', action='append', default=[], help='fill from these versions only'); ap.add_argument('--unknown', action='append', default=[], help='name of a version without a stated license that docs/LICENSE_GUIDE.md allows'); a = ap.parse_args()
    import csv
    use = {r['book_id']: r for r in csv.DictReader(open(os.path.join(H, '..', '..', 'docs', 'ledger', 'ledger.csv'), encoding='utf-8')) if r['role'] == 'base'}
    cat = {b['id']: b for b in json.load(open(a.catalog))['books']}; by = collections.defaultdict(list)
    d = json.load(open(a.books)); d = d.get('books', d)
    for x in d:
        if x['language'] == 'Hebrew' and x['versionTitle'] != 'merged': by[x['title']].append(x)
    E = []; r2('catalog.json')
    for bid in a.ids:
        try: bid, err, R = fill(bid, a, cat, use, by)
        except Exception as ex: err, R = repr(ex)[:200], None
        if err: print(bid, '| NOT DONE:', err, flush=True); continue
        L = {x['v']: (x['lic'] or 'unknown: ' + str(x['src'])[:60]) for x in R['vs']}
        print(bid, '| live', sum(words(q) for d in R['out'].values() for q in d['text']['segments']) - sum(n for v, n in R['stat'].items()) + sum(words(q) for x, s in R['new'].values() for q in s), 'words | new sections', len(R['new']), '| adds', [(v[:45], n, L[v]) for v, n in R['stat'].items()], '| same text, left out', [(v[:30], n) for v, n in R['dup'].items()], flush=True)
        if a.cmd == 'build' and R['stat']: E.append(build(bid, R, a))
    if a.cmd == 'build':
        os.makedirs(os.path.join(a.out, 'catalog'), exist_ok=True); json.dump({'schema': 1, 'books': E}, open(os.path.join(a.out, 'catalog', 'zz-zz-filled.json'), 'w'), ensure_ascii=False); print(len(E), 'seforim built')
if __name__ == '__main__': main()
