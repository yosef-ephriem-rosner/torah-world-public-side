"""Paragraphs of a leaflet's docx in reading order: body with its text boxes, then header text boxes that are content. Nothing is rewritten here."""
import zipfile,re,collections,html
from lxml import etree
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
MC='{http://schemas.openxmlformats.org/markup-compatibility/2006}'
SYM={('wingdings','F076'):'❖',('wingdings','76'):'❖'}
ALEFS='אבגדהוזחטיכלמנסעפצקרשת'
def heb(n):
    out=''
    for v,c in ((400,'ת'),(300,'ש'),(200,'ר'),(100,'ק'),(90,'צ'),(80,'פ'),(70,'ע'),(60,'ס'),(50,'נ'),(40,'מ'),(30,'ל'),(20,'כ'),(10,'י'),(9,'ט'),(8,'ח'),(7,'ז'),(6,'ו'),(5,'ה'),(4,'ד'),(3,'ג'),(2,'ב'),(1,'א')):
        while n>=v: out+=c; n-=v
    return out.replace('יה','טו').replace('יו','טז')
def val(e,path):
    x=e.find(path) if e is not None else None
    return None if x is None else x.get(W+'val')
class Doc:
    def __init__(s,path):
        z=zipfile.ZipFile(path); names=z.namelist()
        x=lambda p: etree.fromstring(z.read(p)) if p in names else None
        s.parts={p:x(p) for p in names if re.match(r'word/(document|header\d|footnotes|endnotes)\.xml$',p)}
        for root in s.parts.values():
            for f in root.iter(MC+'Fallback'): f.getparent().remove(f)
        st=x('word/styles.xml'); s.styles={}
        if st is not None:
            for y in st.findall(W+'style'):
                s.styles[y.get(W+'styleId')]=dict(name=val(y,W+'name') or '',base=val(y,W+'basedOn'),b=y.find(W+'rPr/'+W+'b') is not None or y.find(W+'rPr/'+W+'bCs') is not None,
                    num=val(y,W+'pPr/'+W+'numPr/'+W+'numId'),lvl=val(y,W+'pPr/'+W+'numPr/'+W+'ilvl'))
        nb=x('word/numbering.xml'); s.abs={}; s.num={}
        if nb is not None:
            for a in nb.findall(W+'abstractNum'):
                s.abs[a.get(W+'abstractNumId')]={l.get(W+'ilvl'):(val(l,W+'numFmt'),val(l,W+'lvlText') or '',int(val(l,W+'start') or 1)) for l in a.findall(W+'lvl')}
            for n in nb.findall(W+'num'): s.num[n.get(W+'numId')]=val(n,W+'abstractNumId')
        s.count={}; s.stats=collections.Counter()
    def chain(s,sid):
        seen=set()
        while sid in s.styles and sid not in seen:
            seen.add(sid); yield s.styles[sid]; sid=s.styles[sid]['base']
    def label(s,p,sid):
        nid=val(p,W+'pPr/'+W+'numPr/'+W+'numId'); lvl=val(p,W+'pPr/'+W+'numPr/'+W+'ilvl')
        if nid is None:
            for st in s.chain(sid):
                if st['num']: nid=st['num']; lvl=lvl or st['lvl']; break
        lvl=lvl or '0'
        if not nid or nid=='0' or s.num.get(nid) not in s.abs: return ''
        levels=s.abs[s.num[nid]]
        if lvl not in levels: return ''
        key=s.num[nid]; c=s.count.setdefault(key,{})
        c[lvl]=c.get(lvl,levels[lvl][2]-1)+1
        for k in list(c):
            if int(k)>int(lvl): del c[k]
        fmt,txt,_=levels[lvl]
        if fmt=='bullet': return '•'
        def one(m):
            l=str(int(m[1])-1); f=levels.get(l,(fmt,'',1))[0]; n=c.get(l,1)
            if f=='hebrew1' or f=='hebrew2': return heb(n)
            if f=='decimal': return str(n)
            s.stats['numbering format '+str(f)]+=1; return str(n)
        return re.sub(r'%(\d)',one,txt)
    def para(s,p):
        sid=val(p,W+'pPr/'+W+'pStyle'); pbold=any(st['b'] for st in s.chain(sid))
        runs=[]
        for r in p.iter(W+'r'):
            q=r.getparent()
            while q is not None and q.tag!=W+'p': q=q.getparent()
            if q is not p: continue                    # a run of a text box inside this paragraph
            rp=r.find(W+'rPr')
            def on(tag):
                e=rp.find(W+tag) if rp is not None else None
                return None if e is None else e.get(W+'val') not in ('0','false','none')
            if on('vanish'): s.stats['hidden runs']+=1; continue
            t=''
            for e in r:
                if e.tag==W+'t': t+=e.text or ''
                elif e.tag in (W+'tab',W+'br',W+'cr'): t+=' '
                elif e.tag==W+'noBreakHyphen': t+='-'
                elif e.tag==W+'sym':
                    k=((e.get(W+'font') or '').lower(),(e.get(W+'char') or '').upper())
                    if k in SYM: t+=SYM[k]
                    else: s.stats['unmapped symbol %s %s'%k]+=1
                elif e.tag in (W+'footnoteReference',W+'endnoteReference'): s.stats['footnote refs']+=1; t+='\x00%s\x00'%e.get(W+'id')
            if not t: continue
            b=on('bCs'); 
            if b is None: b=on('b')
            if b is None: b=pbold
            runs.append((bool(b),bool(on('u')),t))
        merged=[]
        for b,u,t in runs:
            if merged and (merged[-1][0],merged[-1][1])==(b,u): merged[-1][2]+=t
            elif merged and not t.strip(): merged[-1][2]+=t
            else: merged.append([b,u,t])
        plain=re.sub(r'\s+',' ',''.join(t for _,_,t in merged)).strip()
        if not plain: return None
        heading=any(st['name'].lower().startswith('heading') for st in s.chain(sid))
        out=''
        for b,u,t in merged:
            t=html.escape(t,quote=False)
            if t.strip():
                if u: t='<u>'+t+'</u>'
                if b and not heading: t='<b>'+t+'</b>'
            out+=t
        out=re.sub(r'\s+',' ',out).strip()
        lab=s.label(p,sid)
        if lab: out=lab+' '+out; plain=lab+' '+plain
        if heading: out='<b>'+out+'</b>'
        return dict(html=out,plain=plain,head=heading,style=sid)
    def box(s,root,part):
        "paragraphs under root; the paragraphs of a text box follow the paragraph that holds it"
        out=[]
        def walk(e,inbox):
            for c in e:
                if c.tag==W+'p':
                    r=s.para(c)
                    if r: r['part']=part; r['box']=inbox; out.append(r)
                    walk(c,inbox)
                elif c.tag==W+'txbxContent': walk(c,True)
                else: walk(c,inbox)
        walk(root,False); return out
    def paragraphs(s):
        body=s.box(s.parts['word/document.xml'],'body')
        for p in sorted(k for k in s.parts if 'header' in k):
            hs=s.box(s.parts[p],'header')
            if sum(len(x['plain']) for x in hs)>600: body+=hs       # older leaflets keep a whole side column in the header
            elif hs: s.stats['header lines left out (masthead)']+=len(hs)
        notes={}
        for p in ('word/footnotes.xml','word/endnotes.xml'):
            if p in s.parts:
                for f in s.parts[p]:
                    if f.get(W+'type'): continue
                    notes[f.get(W+'id')]=' '.join(x['html'] for x in s.box(f,'note'))
        return body,{k:v for k,v in notes.items() if v}
