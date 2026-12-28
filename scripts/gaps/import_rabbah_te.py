#!/usr/bin/env python3
"""Full Torat Emet edition of Midrash Rabbah on Esther, Kohelet and Shir HaShirim with their 16 public-domain mefarshim, as books of their own
(the live Wikisource books of the three are partial and stay as they are).
usage, from a new empty folder: python3 import_rabbah_te.py   -> rabbah_out/ ; set the catalog file as below, then scripts/upload_pack.py rabbah_out
Undo: delete catalog/zz-importer3-rabbah.json in R2, then scripts/merge_catalog.py."""
import argparse, glob, json, os, sys, urllib.request
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [S, os.path.join(S, 'divine_name')]
import import_more_b as mb
T = ['Esther Rabbah', 'Kohelet Rabbah', 'Shir HaShirim Rabbah']
slug = mb.slug; mb.slug = lambda t: slug(t) + '-torat-emet' if t in T else slug(t)
for t in T: mb.main_title(argparse.Namespace(family='rabbah', title=t, out='rabbah_out'))
site = 'https://' + 'torah-world.yosefrosner39.workers.dev'
B = {b['id']: b for b in json.load(urllib.request.urlopen(urllib.request.Request(site + '/api/catalog', headers={'User-Agent': 'tw-import'})))['books']}
E = []
for f in glob.glob('rabbah_out/manifest/midrash-*.json'):
    m = json.load(open(f)); e = m['catalog_entry']; old = B[e['id'].replace('-torat-emet', '')]
    e.update(he=old['he'].split(' (')[0] + ' (עם מפרשים)', order=old.get('order', e['order']), group=old['group'])
    if e.get('secLabels'): e['secLabels'] = {k: 'פתיחתא' if v == 'Petichta' else v for k, v in e['secLabels'].items()}
    E.append(e); json.dump(m, open(f, 'w'), ensure_ascii=False, indent=1)
os.makedirs('rabbah_out/catalog', exist_ok=True)
json.dump({'schema': 1, 'books': E}, open('rabbah_out/catalog/zz-importer3-rabbah.json', 'w'), ensure_ascii=False)
