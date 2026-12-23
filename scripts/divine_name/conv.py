import re,json
M='[\u0591-\u05c7]*'   # any points/trope between letters
NAME=re.compile('י'+M+'ה'+M+'ו'+M+'ה'+M)
TROPE=re.compile('[\u0591-\u05af]')
def sub(m):
    return 'ד'+''.join(TROPE.findall(m.group(0)))+"'"
def conv(s):
    return NAME.sub(sub,s)
VERS='Miqra according to the Masorah - divine name written as ד\' (derived copy)'
def convert_file(d):
    n=0
    segs=d['text']['segments']
    def walk(x):
        nonlocal n
        if isinstance(x,str):
            y=conv(x);n+=len(NAME.findall(x));return y
        if isinstance(x,list):return [walk(i) for i in x]
        return x
    d['text']['segments']=walk(segs)
    t=d['text'];t['original_version']=t.get('version');t['version']=VERS
    t['modification']='Derived from the original version: every occurrence of the four-letter divine name was replaced by ד\' (cantillation mark kept on the ד); all other words are unchanged. The unmodified text is kept under sections/_dont-use/.'
    return n
