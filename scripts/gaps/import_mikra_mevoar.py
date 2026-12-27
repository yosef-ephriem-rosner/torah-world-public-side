#!/usr/bin/env python3
"""Mikra Mevoar (Rav David Kochav), from the Hebrew Wikisource dump: one book per sefer, one section per chapter, one paragraph per verse.
usage: python3 scripts/gaps/import_mikra_mevoar.py pages.json <new out dir>   (then move report-*.json and run scripts/upload_pack.py)"""
import sys,json,re,os,urllib.parse,collections
here=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[here,os.path.dirname(here)]
import import_gaps as G
from import_kaufmann import own
P=json.load(open(sys.argv[1],encoding='utf-8')); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
o=G.Out(out,'mikra-mevoar',{b['id']:b for b in G.getj(G.SITE+'catalog')['books']})
BOOKS=[('bereshit','Bereshit','בראשית'),('shemot','Shemot','שמות'),('vayikra','Vayikra','ויקרא'),('bamidbar','Bamidbar','במדבר'),('devarim','Devarim','דברים'),
 ('yehoshua','Yehoshua','יהושע'),('shoftim','Shoftim','שופטים'),('yeshayahu','Yeshayahu (chapters 40-66)','ישעיהו'),('hoshea','Hoshea','הושע'),('yoel','Yoel','יואל'),('amos','Amos','עמוס'),
 ('ovadyah','Ovadyah','עובדיה'),('yonah','Yonah','יונה'),('michah','Michah','מיכה'),('nachum','Nachum','נחום'),('chavakuk','Chavakuk','חבקוק'),('tzefaniah','Tzefaniah','צפניה'),
 ('chaggai','Chaggai','חגי'),('zechariah','Zechariah','זכריה'),('malachi','Malachi','מלאכי'),('rut','Rut','רות'),('shir-hashirim','Shir HaShirim','שיר השירים'),
 ('kohelet','Kohelet','קהלת'),('eichah','Eichah','איכה'),('esther','Esther','אסתר'),('daniel','Daniel','דניאל')]
CREDIT='https://he.wikisource.org/wiki/'+urllib.parse.quote('מקרא_מבואר')
WORDS='מקרא מבואר שייך לכולם. נא להשתמש בעבודה זו בחופשיות, ולתת לאחרים להשתמש כך בעבודתך.'
def num(h): return sum(G.G.get(c,0) for c in h)
def text(t):
    t=re.sub(r'\{\{\s*ק\s*\|([^{}|]*)\}\}',lambda m:m[1] if m[1].startswith('(') else f'({m[1]})',t)
    t=re.sub(r'\{\{[^{}]*\}\}|<[^>]*>',' ',t); t=re.sub(r"\[\[(?:[^\[\]|]*\|)?([^\[\]|]*)\]\]",r'\1',t).replace("'''",'').replace("''",'')
    return own(G.bare(re.sub(r'\s+',' ',t)))
for slug,en,he in BOOKS:
    pre=f'מקרא מבואר/פרקי בסיס/ספר {he}/'
    secs=[]
    for k in sorted((k for k in P if k.startswith(pre) and not P[k].lstrip().startswith('#')),key=lambda k:num(k[len(pre):])):
        parts=re.findall(r'<\s*קטע\s+התחלה\s*=\s*([^/>]+?)\s*/?>(.*?)<\s*קטע\s+סוף',P[k],re.S)
        heads={a[len('כותרת '):].strip():text(b) for a,b in parts if a.startswith('כותרת ')}
        verses=[(a.strip(),text(b)) for a,b in parts if not a.startswith('כותרת')]
        assert verses and all(t for _,t in verses), k
        if [num(a) for a,_ in verses]!=list(range(1,len(verses)+1)): print('verse numbers not in order:',k[len(pre)-8:])
        secs.append(dict(id=str(num(k[len(pre):])),segs=[(f'<b>{heads[a]}</b><br>' if heads.get(a) else '')+t for a,t in verses],
            version=f'Mikra Mevoar, Rav David Kochav (credit: {CREDIT}); permission as written on its page: "{WORDS}"',license='CC-BY-SA',
            source='https://he.wikisource.org/wiki/'+urllib.parse.quote(k.replace(' ','_'))))
    assert secs, he
    o.book(f'tanakh-mikra-mevoar-{slug}',f'Mikra Mevoar on {en}',f'מקרא מבואר על {he}','Tanakh','Mikra Mevoar',9300,('פרק','Chapter'),secs,
        'Text from Hebrew Wikisource ('+CREDIT+'), CC BY-SA 4.0: the plain modern Hebrew rendering by Rav David Kochav, verse by verse.','David Kochav')
o.close()
