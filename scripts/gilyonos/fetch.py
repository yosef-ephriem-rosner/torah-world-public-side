import re,html,json,urllib.parse,urllib.request,os,time
from concurrent.futures import ThreadPoolExecutor as T
t=open('idx.html',errors='ignore').read(); t=re.sub(r'(?s)<style.*?</style>','',t)
def un(u):
  u=html.unescape(u); m=re.search(r'[?&]q=([^&]+)',u); return urllib.parse.unquote(m[1]) if 'google.com/url' in u and m else u
B=re.findall(r'(?s)<(p|li|h[1-6])\b[^>]*>(.*?)</\1>',t); G=[];cur=None
for tag,b in B:
  x=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',b))).strip(); ids=[re.search(r'/d/([\w-]{20,})|id=([\w-]{20,})',un(u)) for u in re.findall(r'href="([^"]+)"',b)]; ids=[m[1] or m[2] for m in ids if m]
  m=re.search(r'גיליון\s*(?:מס\'?\s*)?([\d]+(?:\s*[-–]\s*\d+)?)',x)
  if ids: cur={'n':m[1] if m else None,'head':x,'ids':ids,'title':'','topics':[]}; G.append(cur)
  elif cur is not None and x:
    if tag=='li': cur['topics'].append(x)
    elif not cur['title']: cur['title']=x
    else: cur['topics'].append(x)
json.dump(G,open('list.json','w'),ensure_ascii=False,indent=0); print(len(G),'entries;',sum(g['n'] is None for g in G),'without number;',len({i for g in G for i in g['ids']}),'files'); print([g['head'] for g in G if g['n'] is None][:8])
def d(i):
  p=f'pdf/{i}'
  if os.path.exists(p): return i,'have'
  for k in range(3):
    try:
      r=urllib.request.urlopen(urllib.request.Request(f'https://drive.google.com/uc?export=download&id={i}',headers={'User-Agent':'Mozilla/5.0'}),timeout=40); b=r.read()
      if b[:5]==b'%PDF-' or b[:2]==b'PK' or b[:3]==b'\xff\xd8\xff': open(p,'wb').write(b); return i,'ok'
      e='notpdf '+str(b[:60])
    except Exception as x: e=str(x)[:80]
    time.sleep(2+3*k)
  return i,e
if __name__=='__main__':
  I=list(dict.fromkeys(i for g in G for i in g['ids'])); R=[]
  with T(5) as ex:
    for r in ex.map(d,I): R.append(r); 
    json.dump(R,open('got.json','w')); import collections; print(collections.Counter(r[1][:40] for r in R).most_common(8))
