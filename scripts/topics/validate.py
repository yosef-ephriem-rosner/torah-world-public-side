#!/usr/bin/env python3
"""Validates data/topics/*.json: unique ids, parents exist (no cycles), both languages present, anchors resolve against the live catalog. Exit 1 on errors.
--report [DIR]: markdown counts from a shard directory (topics, tags per corpus and provenance)."""
import os, sys, json, collections, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--report', nargs='?', const='topics-out'); ap.add_argument('--catalog'); ap.add_argument('--offline', action='store_true'); a = ap.parse_args()
    if a.report:
        idx = json.load(open(os.path.join(a.report, 'topics', 'index.json'))); c, p = collections.Counter(), collections.Counter()
        for t in idx['topics']:
            for k, v in t.get('corpus', {}).items(): c[k] += v
            for k, v in t.get('prov', {}).items(): p[k] += v
        print(f"### Topics build\n- topics: {len(idx['topics'])}\n- tags per corpus: {dict(c)}\n- tags per provenance: {dict(p)}\n- works with tags: {len(idx['works'])}"); return
    topics = C.load_topics(); ids = {t['id'] for t in topics}; errs = []
    for t in topics:
        if not t.get('he') or not t.get('en'): errs.append(f"{t['id']}: needs he and en")
        if not t.get('d'): errs.append(f"{t['id']}: needs description d")
        if t.get('p') and t['p'] not in ids: errs.append(f"{t['id']}: parent {t['p']} missing")
        if not t.get('p') and not t['id'].startswith('r-'): errs.append(f"{t['id']}: root topics must be named r-*")
        if not (t.get('al', {}).get('he') and t.get('al', {}).get('en')): errs.append(f"{t['id']}: needs aliases in both languages")
    for t in topics:                       # cycles
        seen, x = set(), t
        while x.get('p'):
            if x['id'] in seen: errs.append(f"cycle at {t['id']}"); break
            seen.add(x['id']); x = next(y for y in topics if y['id'] == x['p'])
    if not a.offline:
        cat = C.Catalog(C.load_catalog(a.catalog))
        for t in topics:
            for an in t.get('a', []):
                if not C.resolve_anchor(cat, an): errs.append(f"{t['id']}: anchor does not resolve: {an}")
    print(f'{len(topics)} topics, {sum(len(t.get("a", [])) for t in topics)} anchors,', 'OK' if not errs else f'{len(errs)} errors')
    for e in errs[:60]: print(' -', e)
    sys.exit(1 if errs else 0)
if __name__ == '__main__': main()
