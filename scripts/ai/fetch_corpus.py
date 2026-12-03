import sys,json,os,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,'.')
from api import g
from concurrent.futures import ThreadPoolExecutor
c=json.load(open('catalog.json'))['books']
sel=[b for b in c if any(b['id'].startswith(p) or b['cat']==p for p in sys.argv[1:])] if len(sys.argv)>1 else [b for b in c if b['cat'] in('Tanakh','Mishnah','Talmud') or b['id'].startswith(('halakhah-mishneh-torah','halakhah-shulchan-arukh','halakhah-tur'))]
os.makedirs('corpus',exist_ok=True)
jobs=[(b['id'],s) for b in sel for s in b['secs']]
print(len(jobs),flush=True)
def one(j):
    w,s=j; fn=f'corpus/{w}__{s}.json'
    if os.path.exists(fn): return
    try:
        d=g('/api/section',work=w,sec=s)
        json.dump({'work':w,'sec':s,'segs':[[x['idx'],x['he']] for x in d['segments']]},open(fn,'w'),ensure_ascii=False)
    except Exception as e: print('ERR',j,str(e)[:80],flush=True)
with ThreadPoolExecutor(10) as ex:
    for i,_ in enumerate(ex.map(one,jobs)):
        if i%500==0: print(i,flush=True)
print('done')
