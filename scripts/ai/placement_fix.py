#!/usr/bin/env python3
"""Move all comments of one commentator in one book to page level (placement.page) when its own numbering does not follow the base text
(e.g. Ran on Shabbat keyed by its own order -> comment 'segments' beyond the text). Keeps existing placement moves for other comments.
Usage: placement_fix.py <book> <commentator> [--dry-run] [--cache cache] [--out out]"""
import sys, os, json, argparse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'links')); sys.path.insert(0, os.path.join(HERE, '..'))
import r2
from pack_links import pack
ap = argparse.ArgumentParser(); ap.add_argument('book'); ap.add_argument('who'); ap.add_argument('--cache', default='cache'); ap.add_argument('--out', default='out'); ap.add_argument('--dry-run', action='store_true'); a = ap.parse_args()
req = urllib.request.Request('https://torah-world.yosefrosner39.workers.dev/api/catalog', headers={'User-Agent': 'Mozilla/5.0 tw-ai'})
secs = next(b['secs'] for b in json.load(urllib.request.urlopen(req, timeout=60))['books'] if b['id'] == a.book)
cat, rest = a.book.split('-', 1)
docs = {s: json.load(open(fn, encoding='utf-8')) for s, fn in r2.get_pack_files('linkpacks', 'placement', a.book, a.cache).items()}
mod = []
for s in secs:
    try: sec = json.loads(r2.rest_get(f'sections/{cat}/{rest}/{s}.json'))
    except Exception: continue
    c = next((c for c in sec['commentary'] if c['who'] == a.who), None)
    if not c: continue
    keys = [f'{seg}:{i + 1}' for seg, arr in c['seg'].items() for i in range(len(arr))]
    d = docs.get(s) or {'schema': 1, 'work': a.book, 'sec': s, 'moves': {}, 'page': {}}
    page = set(d.setdefault('page', {}).get(a.who, [])) | set(keys) - set((d.get('moves') or {}).get(a.who, {}))
    new = sorted(page)
    if new != sorted(d['page'].get(a.who, [])):
        d['page'][a.who] = new; docs[s] = d; mod.append(s)
        fn = os.path.join(a.out, 'placement', a.book, s + '.json'); os.makedirs(os.path.dirname(fn), exist_ok=True); json.dump(d, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('sections changed:', len(mod))
if a.dry_run or not mod: sys.exit(0)
pack({a.book: list(docs)}, a.out, a.cache, kinds=('placement',), threads=2)
ok = r2.put_many([(f'placement/{a.book}/{s}.json', os.path.join(a.out, 'placement', a.book, s + '.json')) for s in mod]); print('uploaded', sum(ok), 'of', len(mod))
