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
G.WS3={k:tuple(v[:8]) for k,v in spec.items()}
live={b['id']:b for b in G.getj(G.SITE+'catalog')['books']}
for k in spec: os.environ.get('REBUILD') and live.pop(k,None)      # REBUILD=1: write again a book of this script that is already live
o=G.Out(out,sys.argv[3],live)
_book=o.book
def book(bid,*a,**k):      # 10th value: the words of permission on the title page; they go into the version, which the ledger records
    for x in a[6]: x['version']=G.names.rewrite(x['version'])[0]      # the version quotes a page title
    if len(spec[bid])>9:
        for x in a[6]: x['version']+=f'; permission as written on the title page: "{spec[bid][9]}"'
    return _book(bid,*a,**k)
o.book=book
from import_kaufmann import own
_bare=G.bare; G.bare=lambda x: own(_bare(re.sub(r'\[\[|\]\]','',x)))      # link brackets left open in the source
P=json.load(open(sys.argv[4],encoding='utf-8'))
def keep(w):      # templates that hold text: the general cleaner would drop the source reference or the word itself
    w=re.sub(r'\[\[נ\|([^|\[\]]*)\|(?:[^\[\]]|\[\[[^\[\]]*\]\])*\]\]',r'\1',w)      # a variant typed with link brackets
    w=re.sub(r'\[\[נ\|([^|\[\]{}]*)\|(?:[^\[\]{}]|\[\[[^\[\]]*\]\])*\}\}',r'\1',w)      # the same, closed like a template
    L=[]
    def hide(m): L.append(m[0]); return f'\x01{len(L)-1}\x02'
    w=re.sub(r'\[\[[^\[\]{}]*\]\]',hide,w)      # links stay for the general cleaner; their | must not split a template
    w=re.sub(r'\{\{\s*סרגל ניווט[^{}\n]*(?:\}\})?','',w)      # navigation bar, sometimes left open
    w=re.sub(r'\{\{\s*(?:צבע גופן|גופן)\s*\|(?:[^{}|]*\|)+([^{}|]*)\}\}',r'\1',w)      # colour and font: the words are the last part
    w=re.sub(r'\{\{\s*ממכ\s*\|([^{}]*)\}\}',lambda m:'('+' '.join(x.split('=')[-1] for x in m[1].split('|'))+')',w)      # a reference inside the book
    w=re.sub(r'(?m)^==+ *([^=\n]{1,6}?) *==+[ \t]*(?=\S)',r'\1. ',w)      # a heading mark typed before the text on the same line
    w=re.sub(r'<(?=[א-ת(])','',w); w=re.sub(r'(?m)^== *(?=[א-ת]{1,2}[ \t]*$)','',w)      # a stray < or == before words
    w=w.replace('{{=}}','=').replace('{{ש-רווח}}',' ')
    T={'ק':lambda x: x if x.startswith('(') else f'({x})','נ':lambda x:x,'צ':lambda x:x,'גדול-מודגש':lambda x:x,'הערה':lambda x:f'[הערה: {x}]','עמוד':lambda x:'','ג':lambda x:x,'ערך עם עוגן':lambda x:x,'מרכז':lambda x:x,'רן':lambda x:x,'כו':lambda x:x,'שמאל':lambda x:x,'צפ':lambda x:x,'קטן':lambda x:x,'שורות':lambda x:x.removeprefix('1=').strip()}
    w=re.sub(r'\{\{\s*צמ\s*\|([^{}|]*)\|([^{}|]*)\}\}',r'\1 (\2)',w)      # a quoted verse and its place
    w=re.sub(r'\{\{\s*הפניה-גמ\s*\|(?:מסכת=[^|{}]*\|)?([^{}|]*)\|([^{}|]*)\|([^{}|]*)\}\}',r'(\1 \2 \3)',w)      # a reference to a Talmud page
    w=re.sub(r'\{\{\s*ציטוט\s*\|[^{}]*?תוכן=([^{}|]*)[^{}]*\}\}',r'\1',w).replace('{{ש}}',' ')
    at=0
    while (m:=re.compile(r'\{\{\s*(%s)\s*\|'%'|'.join(T)).search(w,at)):      # outermost first, braces counted
        d,i,cut=1,m.end(),None
        while i<len(w) and d:
            two=w[i:i+2]
            if two in('{{','}}'): d+=1 if two=='{{' else -1; i+=2; continue
            if d==1 and w[i]=='|' and cut is None: cut=i
            i+=1
        if d: at=m.end(); continue      # never closed: left for the general cleaner
        end=i-2 if cut is None or m[1] in ('הערה','רן','כו','שורות') else cut
        w=w[:m.start()]+T[m[1]](w[m.end():end].strip())+w[i:]; at=m.start()
    w=re.sub(r'\{\{?\s*(נ|צ|עמוד|הערה)\s*\|','',w)      # never closed in the source: only the mark goes, the words stay
    w=w.replace('|דפוס=',' [בדפוס:] ').replace('|}','')
    w=re.sub(r"\{\{('''[^{}|]*''')\}\}",r'\1',w)      # an emphasized word typed as a template
    w=re.sub(r'(?m)^\|([^\n{}]*\|\|[^\n{}]*)$',lambda m:m[1].replace('||',' '),w)      # a row of a table: the cells are kept as words
    return re.sub(r'\x01(\d+)\x02',lambda m:L[int(m[1])],w)
P={k:keep(v) for k,v in P.items()}
for r in [v[0] for v in spec.values()]:      # a book typed on one page with section marks: one page for each mark
    one=r+'/הכל' if r+'/הכל' in P else r+'/הכול'
    w=P.get(one)
    if not w or '<קטע התחלה' not in w: continue
    part=re.split(r'<\s*קטע\s+התחלה\s*=\s*([^/>]+?)\s*/?>',w)      # to the next start mark: some end marks are missing
    got={}
    for i in range(1,len(part),2):
        body=re.sub(r'<\s*קטע\s+סוף\s*=[^>]*>','',part[i+1]); body=re.sub(r'(?m)^=+[^\n]*=+[ \t]*$','',body)
        got[part[i].strip()]=got.get(part[i].strip(),'')+body
    for k,v in got.items(): P[r+'/'+k]=v
    del P[one]
for k in [k for k in P if k.startswith("ליקוטי תפילות חלק א' -")]: del P[k]      # a second copy of the introduction
for v in spec.values():      # 11th value: {name to show: page}, for pages that are not typed as subpages
    for a,x in (v[10] if len(v)>10 else {}).items(): P[v[0]+'/'+a]=P[x]
for v in spec.values():      # 9th value: the pages of the book in their order; other pages of the root are left out
    if len(v)>8:
        r=v[0]
        if 'הספר' in v[8]: P[r+'/הספר']=P[r]      # the whole book typed on its title page
        keepers={r+'/'+x for x in v[8]}; assert keepers<=set(P), keepers-set(P)
        for k in [k for k in P if (k.startswith(r+'/') or k.startswith(r+' ')) and k not in keepers]: del P[k]
        P[r]=''.join(f'[[{r}/{x}]]' for x in v[8])
cache=out+'/../pages-'+sys.argv[3]+'.json'; json.dump(P,open(cache,'w'),ensure_ascii=False)
G.wikisource3(o,argparse.Namespace(out=out,src=None,cache=cache))
o.close()
