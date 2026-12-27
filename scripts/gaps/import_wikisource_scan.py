#!/usr/bin/env python3
"""Books of docs/gaps/WIKISOURCE_SCAN_2026-12-27.md, from the monthly Hebrew Wikisource dump (not the live site).

  1. pages:  python3 -c "import import_gaps as G; G.dump_pages('hews.xml.bz2','pages.json',('<root title>',))"
  2. build:  python3 scripts/gaps/import_wikisource_scan.py spec.json <new out dir> <mode name> pages.json
  3. move report-*.json out of the out dir, then scripts/upload_pack.py <out dir>
spec.json: {book id: [root page, English title, Hebrew title, category, group, author, 'list', skip substring or null]}
"""
import sys,json,re,argparse,os
here=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[here,os.path.dirname(here)]
import import_gaps as G
CACHE=None
spec=json.load(open(sys.argv[1],encoding='utf-8')); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
G.WS3={k:tuple(v) for k,v in spec.items()}
live={b['id']:b for b in G.getj(G.SITE+'catalog')['books']}
o=G.Out(out,sys.argv[3],live)
from import_kaufmann import own
_bare=G.bare; G.bare=lambda x: own(_bare(x))
P=json.load(open(sys.argv[4],encoding='utf-8'))
for r in [v[0] for v in spec.values()]:      # a book typed on one page with section marks: one page for each mark
    w=P.get(r+'/הכל')
    if not w or '<קטע התחלה' not in w: continue
    part=re.split(r'<\s*קטע\s+התחלה\s*=\s*([^/>]+?)\s*/?>',w)      # to the next start mark: some end marks are missing
    got={}
    for i in range(1,len(part),2):
        body=re.sub(r'<\s*קטע\s+סוף\s*=[^>]*>','',part[i+1]); body=re.sub(r'(?m)^=+[^\n]*=+[ \t]*$','',body)
        got[part[i].strip()]=got.get(part[i].strip(),'')+body
    for k,v in got.items(): P[r+'/'+k]=v
    del P[r+'/הכל']
for k in [k for k in P if k.startswith("ליקוטי תפילות חלק א' -")]: del P[k]      # a second copy of the introduction
cache=out+'/../pages-'+sys.argv[3]+'.json'; json.dump(P,open(cache,'w'),ensure_ascii=False)
G.wikisource3(o,argparse.Namespace(out=out,src=None,cache=cache))
o.close()
