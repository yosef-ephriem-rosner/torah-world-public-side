# Trial: differences between two editions, without AI. Usage: edition_diff_trial.py catalog.json (saved from /api/catalog)
import json,re,difflib,urllib.request,time
from concurrent.futures import ThreadPoolExecutor as T
U='https://torah-world.yosefrosner39.workers.dev/api/section?work=%s&sec=%s'
def get(w,s):
    try:
        j=json.load(urllib.request.urlopen(urllib.request.Request(U%(w,s),headers={'User-Agent':'Mozilla/5.0'}),timeout=30));return ' '.join(x.get('he') or '' for x in j['segments'])
    except Exception as e: return ''
def words(t):
    t=re.sub(r'<[^>]+>|\([^)]*\)|\[[^\]]*\]',' ',t);t=re.sub('[\u0591-\u05bd\u05bf-\u05c7]','',t).replace('־',' ')
    return re.findall('[א-ת"״\'׳]+',t)
F=str.maketrans('םןץףך','מנצפכ')
def norm(w): w=re.sub('["״\'׳]','',w).translate(F);w=re.sub('[וי]','',w);return re.sub('נ$','מ',w)
b={x['id']:x for x in json.load(open(__import__('sys').argv[1]))['books']}
for a,c in (('mishnah-berakhot','mishnah-kaufmann-berakhot'),('tosefta-berakhot','tosefta-beeri-berakhot')):
    print(a,b.get(a,{}).get('secs',[])[:12],'|',b.get(c,{}).get('secs',[])[:12])
    ss=[s for s in b[a]['secs'] if s in b[c]['secs']]
    with T(6) as ex: A=list(ex.map(lambda s:get(a,s),ss));C=list(ex.map(lambda s:get(c,s),ss))
    t=time.time();raw=real=n=0;ex_=[]
    for s,x,y in zip(ss,A,C):
        x,y=words(x),words(y);n+=len(x)
        raw+=sum(o[0]!='equal' for o in difflib.SequenceMatcher(None,x,y,False).get_opcodes())
        for o,i,j,k,l in difflib.SequenceMatcher(None,[norm(w) for w in x],[norm(w) for w in y],False).get_opcodes():
            if o!='equal' and ''.join(map(norm,x[i:j]))!=''.join(map(norm,y[k:l])): real+=1;ex_.append((s,' '.join(x[i:j])[:45],' '.join(y[k:l])[:45]))
    print(len(ss),'chapters',n,'words; all differences',raw,'; after filter',real,'; sec',round(time.time()-t,2))
    for e in ex_[5:len(ex_):max(1,len(ex_)//10)]: print('  ',e)
