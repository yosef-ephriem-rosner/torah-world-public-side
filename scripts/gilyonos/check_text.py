import json,os,subprocess,re,collections
from concurrent.futures import ThreadPoolExecutor as T
G=json.load(open('list.json')); I=list(dict.fromkeys(i for g in G for i in g['ids'] if os.path.exists('pdf/'+i)))
def a(i):
  t=subprocess.run(['pdftotext','pdf/'+i,'-'],capture_output=True,text=True).stdout; pg=t.count('\f'); W=re.findall('[א-ת]+',t); fin=sum(w[0] in 'םןץףך' for w in W); one=sum(len(w)==1 for w in W)
  return i,dict(size=os.path.getsize('pdf/'+i),pages=pg,words=len(W),badfinal=round(fin/max(1,len(W)),3),single=round(one/max(1,len(W)),3))
with T(4) as e: R=dict(e.map(a,I))
json.dump(R,open('an.json','w')); print(len(R),'files',sum(r['pages'] for r in R.values()),'pages',sum(r['words'] for r in R.values()),'words',sum(r['size'] for r in R.values())//10**6,'MB')
print('little text',[ (i,r) for i,r in R.items() if r['words']<150*max(1,r['pages'])][:12],sum(r['words']<150*max(1,r['pages']) for r in R.values()))
print('garbled',sum(r['badfinal']>.02 for r in R.values()),'many single letters',sum(r['single']>.12 for r in R.values()))
