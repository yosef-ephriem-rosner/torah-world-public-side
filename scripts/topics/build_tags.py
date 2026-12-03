#!/usr/bin/env python3
"""Build topic -> passage tags and write the shards (see docs/TOPICS_DESIGN.md).
Tiers: anchor (seed location in the taxonomy file), heading (siman/title text of Shulchan Arukh / Kitzur matches a topic's Hebrew names), link (follows the site's cross-reference links from narrow anchors).
The AI tier is a separate script (scripts/topics/ai_tag.py) and merges into the same shards.
Scope (incremental): --topics id,id (only these topics, replaces their old tags) | --works w,w (only tags located in these works; use after adding books) | default: everything.
Store: --out DIR (local) or --r2 (bucket; needs CLOUDFLARE_API_TOKEN). Reads only public data (taxonomy files, /api/catalog, /api/section, /api/links)."""
import os, re, sys, json, time, argparse, datetime, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, store as S

KEEP_CORPORA = {'Tanakh', 'Mishnah', 'Talmud', 'Halacha'}   # link targets kept (commentary-only and Other books are reachable from the passage itself)
PROV_RANK = {'anchor': 4, 'heading': 3, 'link': 2, 'ai': 1, 'lex': 1}
STOP = set('דין דיני הלכות הלכה סימן סעיף ובו סעיפים כל אשר מה מי את על אל לא כי אם הוא היא זה זו או גם בו בה הם אלו אלה דברים דבר ענין עניין איזה אחד שני כמה צריך יש אין'.split())
GENERIC_ONE = set('תפילה תורה אמן מצוה מצות מלך דם קרבן'.split())  # single words too generic for heading matches on their own

def extract_heading(he):
    """siman heading = the first <b>..</b> of the first segment, without nikud and without the trailing 'ובו N סעיפים'"""
    m = re.search(r'<b>(.*?)</b>', he or '', re.S)
    if not m: return ''
    h = C.NIKUD.sub('', re.sub(r'<[^>]+>', ' ', m.group(1))); h = re.sub(r'\s+', ' ', h).strip()
    return re.sub(r'[ .,:]*ובו .*?(סעיפים|סעיף)\s*[.:]?\s*$', '', h).strip()

def topic_phrases(t):
    """Hebrew phrases of a topic usable for heading matching: [(tokens, weight)] (names + aliases)"""
    out = []
    if t.get('nh'): return out          # topic opted out of heading matching (too generic)
    for p in [t['he']] + t.get('al', {}).get('he', []):
        tk = [w for w in C.tokens(p) if w not in STOP]
        if not tk: continue
        if len(tk) == 1 and (len(tk[0]) < 4 or tk[0] in GENERIC_ONE): continue
        out.append((tuple(tk), 0.7))      # measured precision of heading matches ~72% (hand-checked sample of 95), so 0.7
    return out

def tok_match(pt, ht, ktiv):
    """phrase token pt matches heading token ht: exact, or with one prefix letter; ktiv variants (ו/י dropped, same letter on both sides) only for multi-word phrases"""
    if pt == ht: return True
    for h in (ht, ht[1:] if len(ht) > 3 and ht[0] in C.PREF else None):
        if not h: continue
        if h == pt: return True
        if ktiv and (h.replace('ו', '') == pt.replace('ו', '') or h.replace('י', '') == pt.replace('י', '')): return True
    return False

def match_heading(heading, phrases):
    ht = C.tokens(heading)
    best = 0
    for tk, wgt in phrases:
        if all(any(tok_match(p, h, len(tk) > 1) for h in ht) for p in tk): best = max(best, wgt)
    return best

class Resolver:
    """Sefaria-style ref strings from the links packs ('Bava Metzia 21a:3') -> site work/sec/idx"""
    def __init__(self, cat):
        self.cat = cat; self.t = {}
        for b in cat.books.values(): self.t.setdefault(b['title'].lower(), b['id'])
        self.titles = sorted(self.t, key=len, reverse=True)
    def ref(self, s):
        sl = s.lower()
        for t in self.titles:
            if sl.startswith(t + ' '):
                m = re.match(r'^(\d+[ab]?|\d+(?:\.\d+)*)(?::(\d+))?', s[len(t) + 1:])
                if not m: return None
                w = self.t[t]; sec = m.group(1)
                if sec not in self.cat.books[w]['secs']: return None
                return {'work': w, 'sec': sec, 'idx': int(m.group(2) or 0)}
        return None

def sec_range(secs, r):
    i0 = secs.index(r['s']); i1 = secs.index(r['e']) if r.get('e') else i0
    return secs[i0:i1 + 1]

def anchor_tags(topics, cat):
    tags, bad = [], []
    for t in topics:
        for a in t.get('a', []):
            r = C.resolve_anchor(cat, a)
            if not r: bad.append((t['id'], a)); continue
            c = C.conf_for(r) * (0.85 if r.get('approx') else 1)
            tag = {'t': t['id'], 'w': r['w'], 's': r['s'], 'c': round(c, 2), 'p': 'anchor', 'r': a}
            for k in ('e', 'i', 'j'):
                if r.get(k) is not None: tag[k] = r[k]
            tags.append(tag)
        # Tur: derived from the Shulchan Arukh anchors of the same topic (same siman numbering, slightly lower confidence)
        for a in t.get('a', []):
            if a.startswith('SA '):
                r = C.resolve_anchor(cat, 'TUR' + a[2:])
                if r:
                    tag = {'t': t['id'], 'w': r['w'], 's': r['s'], 'c': round(C.conf_for(r) * 0.8, 2), 'p': 'anchor', 'r': 'TUR' + a[2:] + ' (derived)'}
                    if r.get('e'): tag['e'] = r['e']
                    tags.append(tag)
    return tags, bad

def heading_tags(topics, cat, works, workers=8, cache_file=None, max_df=12):
    """Pass 1 loads the heading of every siman (cached). Pass 2 matches topic phrases; a single-word phrase is ignored when that word occurs in more than max_df headings (too generic, e.g. 'ישראל', 'כלים')."""
    jobs = [(w, s) for w in works if w in cat.books for s in cat.books[w]['secs']]
    hc = json.load(open(cache_file)) if cache_file and os.path.exists(cache_file) else {}
    def load(job):
        w, s = job; k = f'{w}|{s}'
        if k not in hc:
            try: d = C.http_json(f'/api/section?work={w}&sec={s}')
            except Exception: return
            segs = d.get('segments') or []
            hc[k] = extract_heading(segs[0]['he']) if segs else ''
    C.pmap(load, jobs, workers)
    if cache_file: os.makedirs(os.path.dirname(cache_file) or '.', exist_ok=True); json.dump(hc, open(cache_file, 'w'), ensure_ascii=False)
    df = collections.Counter()
    for h in hc.values():
        for w in set(C.tokens(h)):
            df[w] += 1
            if len(w) > 3 and w[0] in C.PREF: df[w[1:]] += 1
    phr = {t['id']: [(tk, wg) for tk, wg in topic_phrases(t) if len(tk) > 1 or df[tk[0]] <= max_df] for t in topics}
    tags = []
    for w, s in jobs:
        h = hc.get(f'{w}|{s}')
        if not h: continue
        for tid, ph in phr.items():
            m = match_heading(h, ph)
            if m: tags.append({'t': tid, 'w': w, 's': s, 'c': m, 'p': 'heading', 'r': h[:90]})
    return tags, len(jobs)

def ok_link(L):
    """quotations and ein-mishpat/halakhah links are precise; generic 'parallel'/'commentary'/'midrash' Sefaria links are too loose for topic propagation (hand check: ~60% vs ~85%); our own string-match and AI parallels are kept"""
    return L.get('type') in ('quotation', 'halakhah') or (L.get('type') == 'parallel' and L.get('source') in ('string-match', 'model'))

def ok_target(cat, w):
    return (C.corpus_of(cat.books[w]) in KEEP_CORPORA and not w.startswith('yerushalmi-')) or w.startswith(('halakhah-rif-', 'halakhah-rosh-', 'halakhah-sefer-hachinukh', 'halakhah-sefer-hamitzvot'))

def link_tags(anchor, cat, rs, workers=8, max_span=3, per_src=4, per_topic=40):
    """follow links (outgoing + incoming) from narrow anchor passages"""
    jobs = []
    for a in anchor:
        if a['p'] != 'anchor' or a['w'] not in cat.books: continue
        if a.get('i') is None and not (a['w'].startswith('halakhah-') and 'tur' not in a['w'])  : continue   # an amud/chapter-wide anchor would drag in every link of the page: only verse/mishnah-precise anchors (and short Halakhah ranges) are followed
        secs = cat.books[a['w']]['secs']
        rng = sec_range(secs, a) if a['s'] in secs else []
        if not rng or len(rng) > max_span: continue
        for s in rng:
            lo = a.get('i') if s == a['s'] else None; hi = a.get('j') if s == (a.get('e') or a['s']) else None
            jobs.append((a, s, lo, hi))
    cache = {}
    def get(w, s):
        k = (w, s)
        if k not in cache:
            try: cache[k] = C.http_json(f'/api/links?work={w}&sec={s}')
            except Exception: cache[k] = {'links': [], 'incoming': []}
        return cache[k]
    PR = {'Tanakh': 0, 'Mishnah': 1, 'Talmud': 2, 'Halacha': 3, 'Rishonim': 4, 'Other': 5}
    def one(job):
        a, s, lo, hi = job; d = get(a['w'], s); out = []
        for L in d['links']:
            if not ok_link(L): continue
            idx = (L.get('from') or {}).get('idx', 0)
            if lo is not None and idx and idx < lo: continue
            if hi is not None and idx and idx > hi: continue
            to = L.get('to') or {}
            tgt = {'work': to['work'], 'sec': str(to['sec']), 'idx': to.get('idx') or 0} if to.get('work') else (rs.ref(to['sefaria']) if to.get('sefaria') else None)
            if tgt and tgt['work'] in cat.books and ok_target(cat, tgt['work']): out.append((tgt, L.get('confidence') or 0.6, L.get('source'), idx, a))
        for L in d['incoming']:
            if not ok_link(L): continue
            fr = L.get('from') or {}; to = L.get('to') or {}
            if not fr.get('work'): continue
            idx = to.get('idx', 0)
            if lo is not None and idx and idx < lo: continue
            if hi is not None and idx and idx > hi: continue
            if fr['work'] in cat.books and ok_target(cat, fr['work']): out.append(({'work': fr['work'], 'sec': str(fr['sec']), 'idx': fr.get('idx') or 0}, L.get('confidence') or 0.6, L.get('source'), idx, a))
        return out
    res = collections.defaultdict(list)
    for out in C.pmap(one, jobs, workers):
        for tgt, lc, src, sidx, a in out:
            if tgt['work'] == a['w'] and tgt['sec'] == a['s']: continue
            res[(a['t'], a['w'], a['s'], sidx)].append((tgt, lc, src, a))
    tags = []
    for (tid, w, s, sidx), L in res.items():
        L.sort(key=lambda x: (PR[C.corpus_of(cat.books[x[0]['work']])], -x[1]))
        for tgt, lc, src, a in L[:per_src]:
            c = round(min(0.55, a['c'] * 0.6 * (0.9 if src == 'model' else 1.0) * min(1, lc + 0.05)), 2)   # hand-checked precision of link-derived tags ~62% (n=80), so <= 0.55
            tags.append({'t': tid, 'w': tgt['work'], 's': tgt['sec'], 'c': c, 'p': 'link', 'r': f"{cat.books[w]['title']} {s}" + (f':{sidx}' if sidx else '')}
                        | ({'i': tgt['idx'], 'j': tgt['idx']} if tgt['idx'] else {}))
    best = collections.defaultdict(list)
    for tg in tags: best[tg['t']].append(tg)
    out = []
    for tid, L in best.items(): out += sorted(L, key=lambda x: -x['c'])[:per_topic]
    return out

def merge_best(tags):
    """one tag per (topic, work, s, e, i, j): keep the highest provenance rank then confidence"""
    best = {}
    for t in tags:
        k = (t['t'], t['w'], t['s'], t.get('e'), t.get('i'), t.get('j'))
        o = best.get(k)
        if not o or (PROV_RANK[t['p']], t['c']) > (PROV_RANK[o['p']], o['c']): best[k] = t
    return list(best.values())

def write_shards(store, topics, cat, tags, scope_topics=None, scope_works=None, cap=700, add_only=False):
    """Writes shards for the given scope only (small rewrites). Returns number of objects written."""
    idx = store.get('topics/index.json') or {'schema': 1, 'topics': [], 'works': {}}
    byid = {t['id']: t for t in idx['topics']}
    full = scope_topics is None and scope_works is None
    new_by_topic, new_by_work = collections.defaultdict(list), collections.defaultdict(list)
    for tg in tags: new_by_topic[tg['t']].append(tg); new_by_work[tg['w']].append(tg)
    out = []; counts = {}
    # --- which by-topic / by-work shards change
    if full: touched_topics = {t['id'] for t in topics}; touched_works = set(new_by_work) | set(idx.get('works', {}))
    elif add_only: touched_topics = set(new_by_topic); touched_works = set(new_by_work)
    elif scope_topics: touched_topics = set(scope_topics); touched_works = set(new_by_work)
    else: touched_topics = set(new_by_topic); touched_works = set(scope_works)
    # by-work
    for w in sorted(touched_works):
        old = [] if full else [dict(x, w=w) for x in (store.get(f'topics/by-work/{w}.json') or {}).get('tags', [])]
        if add_only: pass
        elif scope_topics: old = [x for x in old if x['t'] not in scope_topics]
        elif scope_works and w in scope_works: old = []
        mine = new_by_work.get(w, [])
        tg = sorted(merge_best(old + mine), key=lambda x: (x['s'], x.get('i') or 0, -x['c']))
        if tg: out.append((f'topics/by-work/{w}.json', {'schema': 1, 'work': w, 'tags': [{k: v for k, v in x.items() if k != 'w'} for x in tg]}))
        for x in tg: x['w'] = w
    # by-topic (need all tags of a touched topic: old ones from the existing shard, minus scope, plus new)
    for tid in sorted(touched_topics):
        old = [] if (full or (scope_topics and not add_only)) else (store.get(f'topics/by-topic/{tid}.json') or {}).get('tags', [])
        if scope_works and not add_only: old = [x for x in old if x['w'] not in scope_works]
        allt = sorted(merge_best(old + new_by_topic.get(tid, [])), key=lambda x: (-PROV_RANK[x['p']], -x['c']))
        n = collections.Counter(C.corpus_of(cat.books[x['w']]) for x in allt if x['w'] in cat.books)
        pv = collections.Counter(x['p'] for x in allt)
        counts[tid] = {'n': len(allt), 'corpus': dict(n), 'prov': dict(pv)}
        keep = allt[:cap]
        out.append((f'topics/by-topic/{tid}.json', {'schema': 1, 'id': tid, 'total': len(allt), 'tags': keep}))
    # index: taxonomy + counts + works used (small)
    for t in topics:
        e = {k: t[k] for k in ('id', 'he', 'en', 'p', 'd') if k in t}; e['al'] = t.get('al', {'he': [], 'en': []})
        old = byid.get(t['id'], {})
        e['n'] = counts.get(t['id'], {}).get('n', old.get('n', 0)); e['corpus'] = counts.get(t['id'], {}).get('corpus', old.get('corpus', {})); e['prov'] = counts.get(t['id'], {}).get('prov', old.get('prov', {}))
        byid[t['id']] = e
    for tid in list(byid):
        if tid not in {t['id'] for t in topics}: del byid[tid]
    works = idx.get('works', {})
    for w in {x['w'] for x in tags} | set(touched_works):
        b = cat.books.get(w)
        if b and any(x['w'] == w for x in tags) or w in works and b: works[w] = {'he': b.get('he'), 'en': b['title'], 'cat': b.get('cat'), 'corpus': C.corpus_of(b), 'type': b.get('type'), 'secs': len(b['secs'])}
    idx = {'schema': 1, 'generated': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z'), 'topics': [byid[k] for k in byid], 'works': works}
    out.append(('topics/index.json', idx))
    store.put_many(out)
    return len(out), counts

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', help='local output dir (default out/)'); ap.add_argument('--r2', action='store_true')
    ap.add_argument('--topics', help='comma separated topic ids (incremental: only these topics)'); ap.add_argument('--works', help='comma separated work ids (incremental: new books)')
    ap.add_argument('--no-heading', action='store_true'); ap.add_argument('--no-links', action='store_true'); ap.add_argument('--catalog'); ap.add_argument('--dry', action='store_true'); ap.add_argument('--cache', help='headings cache json'); ap.add_argument('--merge-ai', help='JSONL from ai_tag.py: add these tags to the shards (nothing else changes)')
    ap.add_argument('--heading-works', default='halakhah-shulchan-arukh-orach-chayim,halakhah-shulchan-arukh-yoreh-de-ah,halakhah-shulchan-arukh-even-haezer,halakhah-shulchan-arukh-choshen-mishpat,halakhah-kitzur-shulchan-arukh')
    a = ap.parse_args()
    topics = C.load_topics(); cat = C.Catalog(C.load_catalog(a.catalog)); rs = Resolver(cat)
    st = S.R2Store() if a.r2 else S.LocalStore(a.out or os.path.join(C.ROOT, 'out'))
    if a.merge_ai:
        ai = [json.loads(l) for l in open(a.merge_ai, encoding='utf-8') if l.strip()]
        ids = {t['id'] for t in topics}; ai = [x for x in ai if x['t'] in ids and x['w'] in cat.books and x['p'] == 'ai']
        n, _ = write_shards(st, topics, cat, ai, add_only=True); print('merged', len(ai), 'ai tags;', n, 'objects'); return
    sel_t = set(a.topics.split(',')) if a.topics else None; sel_w = set(a.works.split(',')) if a.works else None
    work_topics = [t for t in topics if (not sel_t or t['id'] in sel_t)]
    tags, bad = anchor_tags(work_topics, cat)
    if bad: print('UNRESOLVED anchors:', bad)
    if sel_w: tags = [x for x in tags if x['w'] in sel_w]
    n_anchor = len(tags)
    hw = [w for w in a.heading_works.split(',') if not sel_w or w in sel_w]
    nh = 0
    if not a.no_heading and hw:
        ht, nsec = heading_tags(work_topics, cat, hw, cache_file=a.cache); tags += ht; nh = len(ht); print(f'heading: {nsec} sections -> {nh} tags')
    if not a.no_links:
        anc = [x for x in tags if x['p'] == 'anchor'] if not sel_w else [x for x in anchor_tags(work_topics, cat)[0]]
        lt = link_tags(anc, cat, rs)
        if sel_w: lt = [x for x in lt if x['w'] in sel_w]
        tags += lt; print('link tags', len(lt))
    tags = merge_best(tags)
    print('tags', len(tags), 'anchor', n_anchor, 'heading', nh)
    if a.dry: return
    n, counts = write_shards(st, topics, cat, tags, sel_t, sel_w)
    print('wrote objects:', n)
if __name__ == '__main__': main()
