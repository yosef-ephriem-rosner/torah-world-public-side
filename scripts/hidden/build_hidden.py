#!/usr/bin/env python3
"""Builds the list of hidden texts from docs/permissions/hidden_sources.json and the license ledger (docs/ledger/ledger.json).
Writes worker/hidden.js (server: 404 for the books, commentaries left out of pages, search, links, manifests) and public/hidden.js (pages: left out of the book lists).
Nothing is deleted from R2. To bring a source back: remove it from hidden_sources.json, run this script, push to main."""
import json, os, re, urllib.parse
ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
cfg = json.load(open(os.path.join(ROOT, 'docs/permissions/hidden_sources.json'), encoding='utf-8'))
rows = json.load(open(os.path.join(ROOT, 'docs/ledger/ledger.json'), encoding='utf-8'))['rows']
pats = [re.compile(s['match']) for s in cfg['sources']]
host = lambda u: (urllib.parse.urlparse(u or '').hostname or '').lower()
hit = lambda u: any(p.search(host(u)) for p in pats)
books, who, count = set(), {}, {s['id']: 0 for s in cfg['sources']}
for r in rows:
    if not hit(r['source_url']): continue
    for s, p in zip(cfg['sources'], pats):
        if p.search(host(r['source_url'])): count[s['id']] += 1
    if r['role'] == 'base': books.add(r['book_id'])
for r in rows:
    if r['role'] == 'commentary' and hit(r['source_url']) and r['book_id'] not in books and r['commentator']:
        who.setdefault(r['book_id'], set()).add(r['commentator'])
data = {'books': sorted(books), 'who': {k: sorted(v) for k, v in sorted(who.items())}}
src = '|'.join('(?:' + s['match'] + ')' for s in cfg['sources']) or '(?!)'
head = '// Made by scripts/hidden/build_hidden.py from docs/permissions/hidden_sources.json. Do not edit by hand.\n'
open(os.path.join(ROOT, 'worker/hidden.js'), 'w', encoding='utf-8').write(head +
    'export const HIDDEN = ' + json.dumps(data, ensure_ascii=False) + ';\n' +
    'export const HIDDEN_SRC = new RegExp(' + json.dumps(src) + ');\n')
open(os.path.join(ROOT, 'public/hidden.js'), 'w', encoding='utf-8').write(head +
    'window.HIDDEN = ' + json.dumps(data, ensure_ascii=False) + ';\n')
print('versions:', count, '| whole books:', len(books), '| commentaries on', len(who), 'books,', sum(len(v) for v in who.values()), 'pairs')
