#!/usr/bin/env python3
"""Rebuild placement/<book>/<sec>.json from the stored reports (reports/links/<book>.json verdicts + <book>.placement.json Sefaria-link maps)
without the big links CSV, optionally forcing some commentators to page level; then upload per-file + pack.
Usage: placement_restore.py <book> [--page-all WHO ...] [--cache cache] [--out out] [--dry-run]"""
import sys, os, json, argparse, collections, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'links')); sys.path.insert(0, os.path.join(HERE, '..'))
import r2, common, placement
from pack_links import pack
ap = argparse.ArgumentParser(); ap.add_argument('book'); ap.add_argument('--page-all', nargs='*', default=[]); ap.add_argument('--cache', default='cache'); ap.add_argument('--out', default='out'); ap.add_argument('--dry-run', action='store_true'); a = ap.parse_args()
req = urllib.request.Request('https://torah-world.yosefrosner39.workers.dev/api/catalog', headers={'User-Agent': 'Mozilla/5.0 tw-ai'})
cat = json.load(urllib.request.urlopen(req, timeout=60)); common.set_books(common.catalog_books(cat))
book = a.book; B = common.BOOKS[book]; d = B['dir']
for s in B['secs']:
    fn = os.path.join(a.cache, common.section_key(book, s))
    if not os.path.exists(fn):
        os.makedirs(os.path.dirname(fn), exist_ok=True)
        try: open(fn, 'wb').write(r2.rest_get(common.section_key(book, s)))
        except Exception: pass
rep = json.loads(r2.rest_get(f'reports/links/{book}.json')); pm = json.loads(r2.rest_get(f'reports/links/{book}.placement.json'))
place = collections.defaultdict(set)
for who, v in pm.items():
    for key, segs in v['map'].items():
        sec, k, j = key.split(':'); place[(who, sec, int(k), int(j))].update(segs)
docs = placement.build(book, a.cache, rep, place)
for s, doc in docs.items():
    for who in a.page_all:
        for c in [c for c in common.load_section(a.cache, book, s)['commentary'] if c['who'] == who]:
            keys = [f'{seg}:{i + 1}' for seg, arr in c['seg'].items() for i in range(len(arr))]
            doc['moves'].pop(who, None); doc['page'][who] = keys
for s in B['secs']:    # sections that only have the forced page-level commentators
    if s in docs: continue
    sec = common.load_section(a.cache, book, s)
    if not sec: continue
    for who in a.page_all:
        c = next((c for c in sec['commentary'] if c['who'] == who), None)
        if c: docs.setdefault(s, {'schema': 1, 'work': book, 'sec': s, 'moves': {}, 'page': {}})['page'][who] = [f'{seg}:{i + 1}' for seg, arr in c['seg'].items() for i in range(len(arr))]
print('sections with placement:', len(docs), 'moves:', sum(len(m) for d in docs.values() for m in d['moves'].values()), 'page:', sum(len(m) for d in docs.values() for m in d['page'].values()))
if a.dry_run: sys.exit(0)
for s, doc in docs.items():
    fn = os.path.join(a.out, 'placement', book, s + '.json'); os.makedirs(os.path.dirname(fn), exist_ok=True); json.dump(doc, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
pack({book: list(docs)}, a.out, a.cache, kinds=('placement',), threads=2)
ok = r2.put_many([(f'placement/{book}/{s}.json', os.path.join(a.out, 'placement', book, s + '.json')) for s in docs]); print('uploaded', sum(ok), 'of', len(docs))
