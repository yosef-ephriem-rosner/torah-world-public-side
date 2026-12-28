#!/usr/bin/env python3
"""Yedei Moshe on Midrash Rabbah (Torah), from the Hebrew Wikisource dump: one book per midrash, one section per parsha.
usage: python3 scripts/gaps/import_yedei_moshe.py pages.json <new out dir>   (then move report-*.json and run scripts/upload_pack.py)"""
import sys,json,re,os,urllib.parse,collections
here=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[here,os.path.dirname(here)]
import import_gaps as G
from import_kaufmann import own
P=json.load(open(sys.argv[1],encoding='utf-8')); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
o=G.Out(out,'yedei-moshe',{b['id']:b for b in G.getj(G.SITE+'catalog')['books']})
def num(h): return sum(G.G.get(c,0) for c in h)
def paras(t):
    t=re.sub(r'<noinclude>.*?</noinclude>|\[\[קטגוריה:[^\]]*\]\]|<!--.*?-->','',t,flags=re.S)
    t=re.sub(r'\{\{\s*[*]\s*(?:\|[^{}]*)?\}\}|\{\{\s*ררר\s*\}\}',' ',t)
    t=re.sub(r'\{\{\s*ק\s*\|([^{}|]*)\}\}',lambda m:m[1] if m[1].startswith('(') else f'({m[1]})',t)
    t=re.sub(r'\{\{[^{}|]*\|([^{}|]*)\}\}',r'\1',t)
    t=re.sub(r"\[\[(?:[^\[\]|]*\|)?([^\[\]|]*)\]\]",r'\1',t)
    out_=[]
    for p in re.split(r'\n\s*\n|\n(?=\'\'\')',t):
        p=re.sub(r'<(?!/?b>)[^>]*>',' ',p); p=re.sub(r"'''(.*?)'''",r'<b>\1</b>',p).replace("'''",'').replace("''",'')
        p=re.sub(r'(?m)^[:*#=]+|=+$','',p); p=re.sub(r'\s+',' ',p).strip()
        if re.search('[א-ת]',p): out_.append(own(G.bare(p)))
    return out_
for slug,en,he,total in [('bereshit','Bereishit','בראשית',100),('shemot','Shemot','שמות',52),('vayikra','Vayikra','ויקרא',37),('bamidbar','Bamidbar','במדבר',23),('devarim','Devarim','דברים',11)]:
    pre=f'ידי משה על {he} רבה/'
    by=collections.defaultdict(list)
    for k in P:
        if k.startswith(pre) and k.count('/')==2 and not P[k].lstrip().startswith('#'): a,b=k.split('/')[1:]; by[num(a)].append((num(b),b,k))
    secs=[]
    for n,L in sorted(by.items()):
        segs=[]
        for _,b,k in sorted(L):
            x=paras(P[k])
            if x: segs+=[f'({b}) '+x[0]]+x[1:]
        if segs: secs.append(dict(id=str(n),segs=segs,version=f'Hebrew Wikisource contributors (ידי משה על {he} רבה)',license='CC-BY-SA',source='https://he.wikisource.org/wiki/'+urllib.parse.quote(pre.rstrip('/').replace(' ','_'))))
    o.book(f'midrash-yedei-moshe-on-{he and en.lower()}-rabbah',f'Yedei Moshe on {en} Rabbah',f'ידי משה על {he} רבה','Midrash','Midrash commentary',9300,('פרשה','Parashah'),secs,
        f'Text from Hebrew Wikisource (https://he.wikisource.org), CC BY-SA 4.0. {len(secs)} of the {total} parashot are typed there. Numbers in brackets are the siman of the midrash.',None)
o.close()
