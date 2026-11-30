#!/usr/bin/env python3
"""Merge approved AI link candidates into the book's R2 link packs (links + linksin) without touching other links.
Input: a JSONL of approved links  {work, sec, idx, ws?, we?, to:{work,sec,idx}, conf, note, kind}  (kind = pasuk|halakha|parallel|...).
Per source book: read the current links pack, drop earlier source=model entries of the same kind, add the new ones, write per-file + pack.
Per target book: same for linksin (inverse links). A canonical copy of all AI links per book is stored at reports/ai/links/<book>.json,
so they can be re-merged after the base pipeline (links_all.py) rebuilds a book:   publish.py --remerge <book>.
Usage: publish.py approved.jsonl --kind pasuk [--dry-run] [--cache cache] [--out out]"""
import sys, os, json, argparse, collections, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'links')); sys.path.insert(0, os.path.join(HERE, '..'))
import r2
from pack_links import pack

def existing(kind, book, cache):
    """-> {sec: doc} from the current pack (or per-file objects when there is no pack)"""
    got = r2.get_pack_files('linkpacks', kind, book, cache); out = {}
    for s, fn in got.items(): out[s] = json.load(open(fn, encoding='utf-8'))
    return out
TITLES = {}
def load_titles():
    import urllib.request
    req = urllib.request.Request('https://torah-world.yosefrosner39.workers.dev/api/catalog', headers={'User-Agent': 'Mozilla/5.0 tw-ai'})
    for b in json.load(urllib.request.urlopen(req, timeout=60))['books']: TITLES[b['id']] = b['title']
def tgt_key(t):
    """one key for the same passage whether the link points to the site ({work,sec,idx}) or to a Sefaria ref string"""
    if 'work' in t and TITLES.get(t['work']): return f"{TITLES[t['work']]} {t['sec']}:{t['idx']}"
    return t.get('sefaria') or (t.get('work'), t.get('sec'), t.get('idx'))
def merge(docs, add, kind_tags, work, now):
    """docs: {sec: doc}; add: {sec: [links]} -> list of modified secs. Earlier model links of these kinds are replaced (also in sections with no new link)."""
    mod = []
    for sec, d in docs.items():
        if sec not in add and any(l.get('source') == 'model' and l.get('kind') in kind_tags for l in d['links']):
            d['links'] = [l for l in d['links'] if not (l.get('source') == 'model' and l.get('kind') in kind_tags)]; mod.append(sec)
    for sec, links in add.items():
        d = docs.get(sec) or {'schema': 1, 'work': work, 'sec': sec, 'generated': now, 'links': []}
        keep = [l for l in d['links'] if not (l.get('source') == 'model' and l.get('kind') in kind_tags)]
        fk = lambda l: (l['from'].get('work'), l['from'].get('sec'), l['from'].get('idx'), tgt_key(l['to']))   # linksin: other side's work/sec are part of the identity
        have = {fk(l) for l in keep}
        for l in links:
            if fk(l) in have: continue   # string-match / Sefaria already has it
            keep.append(l)
        d['links'] = keep; d['generated'] = now; docs[sec] = d; mod.append(sec) if sec not in mod else None
    return mod

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('approved'); ap.add_argument('--kind', default=''); ap.add_argument('--cache', default='cache'); ap.add_argument('--out', default='out')
    ap.add_argument('--dry-run', action='store_true'); ap.add_argument('--only-kind', default='', help='links or linksin'); ap.add_argument('--books', default='')
    a = ap.parse_args(); load_titles(); now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    fwd = collections.defaultdict(lambda: collections.defaultdict(list)); inv = collections.defaultdict(lambda: collections.defaultdict(list))
    for line in open(a.approved, encoding='utf-8'):
        r = json.loads(line); fr = {'idx': r['idx']}
        if r.get('ws') is not None: fr['ws'] = r['ws']; fr['we'] = r['we']
        L = {'from': fr, 'to': r['to'], 'type': 'suggested', 'source': 'model', 'kind': r.get('kind') or a.kind, 'confidence': r['conf'], 'note': r['note'], 'review': 'unreviewed'}
        fwd[r['work']][r['sec']].append(L)
        t = r['to']
        if 'work' in t: inv[t['work']][t['sec']].append({'from': dict(work=r['work'], sec=r['sec'], **fr), 'to': {'work': t['work'], 'sec': t['sec'], 'idx': t['idx']}, 'type': 'suggested', 'source': 'model', 'kind': r.get('kind') or a.kind, 'confidence': r['conf'], 'note': r['note'], 'review': 'unreviewed'})
    only = set(filter(None, a.books.split(',')))
    kinds = {l['kind'] for t in fwd.values() for ls in t.values() for l in ls}
    ups = []; packs = {}
    for kind, tab in (('links', fwd), ('linksin', inv)):
        if a.only_kind and a.only_kind != kind: continue
        for book, add in tab.items():
            if only and book not in only: continue
            docs = existing(kind, book, a.cache)
            if not docs: print('no pack for', kind, book, '(per-file fallback)', flush=True)
            for sec in add:
                if sec not in docs:
                    try: docs[sec] = json.loads(r2.rest_get(f'{kind}/{book}/{sec}.json'))
                    except Exception: pass
            if kind == 'linksin':
                for sec in add: add[sec].sort(key=lambda l: (l['to']['idx'], -l['confidence']))
            mod = merge(docs, add, kinds, book, now)
            for sec in mod:
                fn = os.path.join(a.out, kind, book, sec + '.json'); os.makedirs(os.path.dirname(fn), exist_ok=True)
                json.dump(docs[sec], open(fn, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); ups.append((f'{kind}/{book}/{sec}.json', fn))
            # unmodified sections come from the cache copy of the old pack
            for sec, d in docs.items():
                fn = os.path.join(a.cache, kind, book, sec + '.json')
                if sec not in mod and not os.path.exists(os.path.join(a.out, kind, book, sec + '.json')): pass
            packs.setdefault(kind, {})[book] = list(docs)
            if kind == 'links':   # canonical AI copy
                ai = {s: [l for l in d['links'] if l.get('source') == 'model'] for s, d in docs.items()}; ai = {s: v for s, v in ai.items() if v}
                fn = os.path.join(a.out, 'reports', 'ai', 'links', book + '.json'); os.makedirs(os.path.dirname(fn), exist_ok=True); json.dump(ai, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); ups.append((f'reports/ai/links/{book}.json', fn))
            print(kind, book, 'sections modified:', len(mod), 'links added:', sum(len(v) for v in add.values()), flush=True)
    if a.dry_run: print('dry run: nothing uploaded; per-file uploads would be', len(ups)); return
    # pack first (versioned names, index last), then per-file
    for kind, books in packs.items(): pack(books, a.out, a.cache, kinds=(kind,), threads=2)
    ok = r2.put_many(ups); bad = [u for u, k in zip(ups, ok) if not k]
    print('uploaded', len(ups) - len(bad), 'files;', len(bad), 'failed')
    if bad: sys.exit(1)
if __name__ == '__main__': main()
