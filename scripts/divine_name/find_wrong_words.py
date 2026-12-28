"""Read only: finds ordinary words that an older holy-names run changed by mistake (kuf in the name Shmuel, "asks", "throws" and the like).
Reads the copy that scripts/offline/fetch.py made. Usage: find_wrong_words.py CACHE repairs.json OUT.jsonl ; prints counts only."""
import json,re,sys,os,collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import names as N
CACHE=sys.argv[1]   # the folder of scripts/offline/fetch.py: no network here
def ls(p): return [os.path.relpath(os.path.join(d,f),CACHE) for d,_,fs in os.walk(os.path.join(CACHE,p)) for f in fs if not f.endswith(('.none','.part'))]
obj=lambda k:open(os.path.join(CACHE,k),'rb').read()
K,AL,D,LM,Y='\u05e7','\u05d0','\u05d3','\u05dc','\u05d9'
LET=re.compile('[\u05d0-\u05ea]'); TAG=re.compile('<[^>]*>'); W=re.compile('[^\\s\u05be]+')
P='[\u05d5\u05d1\u05d4\u05db\u05dc\u05de\u05e9\u05d3]{0,4}'
NAMES=re.compile('^'+P+'(\u05e9\u05de\u05d5|\u05d9\u05e9\u05e8|\u05d1\u05e6\u05dc|\u05e8\u05e4|\u05d2\u05d1\u05e8\u05d9|\u05de\u05d9\u05db|\u05d3\u05e0\u05d9|\u05d9\u05d7\u05d6\u05e7|\u05d9\u05e9\u05de\u05e2|\u05e0\u05ea\u05e0|\u05d0\u05d5\u05e8\u05d9|\u05d9\u05d5|\u05d4\u05d5)'+K+LM+'$')   # Shmu-, Yisra-, Betzal-, ... + kuf lamed
SHORT=re.compile('^'+P+K+LM+'$'); ALM=re.compile('^'+P+'\u05e9'+K+Y+'$')
FX={}
for b,*k in json.load(open(sys.argv[2]))['words']: FX.setdefault(b,set()).add(tuple(k))
def strings(x,path=''):
    if isinstance(x,str): yield path,x
    elif isinstance(x,list):
        for i,v in enumerate(x): yield from strings(v,f'{path}/{i}')
    elif isinstance(x,dict):
        for k,v in x.items(): yield from strings(v,f'{path}/{k}')
def look(work,sec,d):
    o=[]
    for f in ('text','commentary'):
        for path,s in strings(d.get(f),f):
            if K+'' not in s: continue
            t=TAG.sub(lambda m:' ' if m[0].startswith('<br') else '',s); w=[(''.join(LET.findall(m[0])),m[0]) for m in W.finditer(t)]; w=[x for x in w if x[0]]
            for n,(k,x) in enumerate(w):
                kind=None
                if NAMES.match(k): kind='name'
                elif SHORT.match(k):
                    i=x.rindex(K); after=re.match('[\u0591-\u05c7]*',x[i+1:])[0]
                    if '\u05b5' in after and N.rewrite(x[:i]+AL+x[i+1:])[1]['short']==0: kind='short'
                elif ALM.match(k):
                    i=x.rindex(K)
                    if N.VOWEL.search(x) and N.rewrite(x[:i]+D+x[i+1:])[1]['almighty']==0: kind='alm'
                tri=(w[n-1][0] if n else '',k,w[n+1][0] if n+1<len(w) else '')
                if tri in FX.get(work,()): kind=(kind or '')+'+fix'
                if kind: o.append([work,sec,path,kind,tri[0],k,tri[2],x])
    return o
def pack(b):
    ix=json.loads(obj(f'packs/{b}/index.json')); o=[]; by={}
    for sec,(f,a,l) in ix['secs'].items(): by.setdefault(f,[]).append((sec,a,l))
    for f,v in by.items():
        data=obj(f'packs/{b}/'+ix['files'][f])
        for sec,a,l in v: o+=look(b,sec,json.loads(data[a:a+l]))
    return o
def single(k):
    p=k[len('sections/'):-5].split('/'); return look(p[0]+'-'+p[1],'/'.join(p[2:]),json.loads(obj(k)))
def safe(j):
    try: return j[0](j[1])
    except Exception as e: return [['ERR',j[1],repr(e)[:80]]]
if __name__=='__main__':
    ks=ls('packs/'); jobs=[(pack,k.split('/')[1]) for k in ks if k.endswith('/index.json')]
    sk=[k for k in ls('sections/') if k.endswith('.json') and not k.startswith('sections/_dont-use')]; jobs+=[(single,k) for k in sk]
    print(len(jobs)-len(sk),'packs',len(sk),'files',flush=True); c=collections.Counter(); n=0
    with open(sys.argv[3],'w') as fo, ThreadPoolExecutor(10) as ex:
        for r in ex.map(safe,jobs):
            n+=1
            for h in r: fo.write(json.dumps(h,ensure_ascii=False)+'\n'); c[h[3] if h[0]!='ERR' else 'ERR']+=1
            if n%500==0: print(n,dict(c),flush=True)
    print('end',n,dict(c))
