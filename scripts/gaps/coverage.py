"""Which live seforim hold less text than Sefaria has in all its Hebrew versions together ("merged")? Needs Sefaria-Export books.json in the current folder."""
import csv,json,urllib.request,re
from multiprocessing import Pool
use={r['book_id']:r for r in csv.DictReader(open('/home/user/torah-world-public-side/docs/ledger/ledger.csv',encoding='utf-8')) if r['role']=='base'}
d=json.load(open('books.json')); d=d.get('books',d); by={}
for x in d:
  if x['language']=='Hebrew': by.setdefault(x['title'],{})[x['versionTitle'].strip()]=x['json_url']
T=[(i,r['book'],r['version'].strip()) for i,r in use.items() if r['version'].strip() in by.get(r['book'],{}) and len(by[r['book']])>2]
def leaves(t,p=()):
  if isinstance(t,str):
    if t.strip(): yield p,len(re.sub('<[^>]+>',' ',t).split())
  else:
    for k,v in (t.items() if isinstance(t,dict) else enumerate(t or [])): yield from leaves(v,p+(k,))
def get(u):
  for _ in range(3):
    try: return dict(leaves(json.load(urllib.request.urlopen(u,timeout=40))['text']))
    except Exception as e: err=e
  raise err
def one(a):
  i,b,v=a
  try:
    c=get(by[b][v]); m=get(by[b]['merged']); miss={k:n for k,n in m.items() if k not in c}
    return i,b,v,sum(c.values()),sum(miss.values()),len(miss)
  except Exception as e: return i,b,v,0,-1,str(e)[:60]
if __name__=='__main__':
  with Pool(24) as p: R=p.map(one,T,chunksize=1)
  json.dump(R,open('coverage.json','w')); bad=[r for r in R if r[4]<0]; print(len(T),'compared; failed',len(bad),bad[:4])
  for r in sorted((r for r in R if r[4]>300 or (r[4]>0.03*r[3]>0)),key=lambda r:-r[4]): print(r[0],'|',r[2][:30],'| has',r[3],'| missing',r[4],'words in',r[5])
