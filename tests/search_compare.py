import json,random,re,urllib.request,urllib.parse,collections
from concurrent.futures import ThreadPoolExecutor
Q=json.load(open('tests/search_eval_queries.json')); random.seed(3); by=collections.defaultdict(list)
for q in Q: by[q['type'].split('-')[0]].append(q)
pick=[q for k,v in by.items() for q in random.sample(v,min(len(v),7 if k in('multiword','phrase','exact') else 3))]
F=str.maketrans('ךםןףץ','כמנפצ'); W=lambda h:re.sub(r'[^א-ת]+',' ',re.sub(r'<[^>]*>|[֑-ׇ]','',h)).translate(F).split()
def rank(base,q):
    try: r=json.load(urllib.request.urlopen(urllib.request.Request(base+'/api/search?limit=10&q='+urllib.parse.quote(q['q']),headers={'User-Agent':'Mozilla/5.0'}),timeout=60))['text']
    except Exception as e: return 'E'
    must=[m.translate(F) for m in q['must']]
    for i,h in enumerate(r):
        if f"{h['work']}/{h['sec']}/{h['idx']}" in q['expect'] or (must and all(m in W(h['he']) for m in must)): return i+1
    return 0
with ThreadPoolExecutor(6) as ex:
    a=list(ex.map(lambda q:rank('https://torah-world.yosefrosner39.workers.dev',q),pick)); b=list(ex.map(lambda q:rank('http://localhost:8798',q),pick))
h=lambda x,k:sum(1 for i in x if isinstance(i,int) and 0<i<=k); print(len(pick),'questions | live hit@3',h(a,3),'@10',h(a,10),'err',a.count('E'),'| new hit@3',h(b,3),'@10',h(b,10),'err',b.count('E'))
for q,x,y in zip(pick,a,b):
    if x!=y: print(q['type'],q['q'],'live',x,'new',y)
