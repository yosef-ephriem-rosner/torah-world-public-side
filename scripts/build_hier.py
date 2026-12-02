#!/usr/bin/env python3
"""Build public/hier.json: for every catalog book id, the list of [en, he] group names above it (from Sefaria's table_of_contents.json).
Used by the UI to show Rambam -> Sefer -> Hilchot -> chapters etc. Usage: python3 scripts/build_hier.py [toc.json]"""
import json, sys, subprocess, urllib.request
toc_path = sys.argv[1] if len(sys.argv) > 1 else '/tmp/toc.json'
toc = json.load(open(toc_path))
cat = json.loads(subprocess.check_output(['curl', '-s', 'https://torah-world.yosefrosner39.workers.dev/api/catalog']))['books']
by = {}
def walk(n, path):
    if isinstance(n, list):
        for x in n: walk(x, path)
    elif 'contents' in n:
        walk(n['contents'], path + [[n.get('category', ''), n.get('heCategory', '')]])
    elif 'title' in n:
        by.setdefault(n['title'], path)
walk(toc, [])
res, miss = {}, []
for b in cat:
    p = by.get(b['title']) or by.get(b['title'].replace('’', "'"))
    if not p: miss.append(b['id']); continue
    res[b['id']] = p[1:]            # drop the top-level family (already our 'cat')
# strip single-chain prefixes shared by every book of a family (e.g. Talmud > Bavli)
fam = {}
for b in cat:
    if b['id'] in res: fam.setdefault(b['cat'], []).append(b['id'])
for c, ids in fam.items():
    while True:
        firsts = {json.dumps(res[i][0]) if res[i] else None for i in ids}
        if len(firsts) == 1 and None not in firsts and all(res[i] for i in ids): 
            for i in ids: res[i] = res[i][1:]
        else: break
json.dump(res, open('public/hier.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(res), 'with hierarchy;', len(miss), 'missing:', miss[:10])
