"""Base texts for align.py, read through our own public site (not the rate-limited storage API). Existing files are kept.

  python3 scripts/tie/fetch_base.py <catalog.json from /api/catalog> <out dir>"""
import json,os,sys,time,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
O=sys.argv[2].rstrip('/')+'/'; os.makedirs(O,exist_ok=True); U='https://torah-world.yosefrosner39.workers.dev/api/section?'
B=json.load(open(sys.argv[1]))['books']; W=[]
for b in B:
    g=b['group']
    if '-dicta-' in b['id'] or os.path.exists(O+b['id']+'.json'): continue
    if (b['cat'] in('Talmud','Yerushalmi','Mishnah') and g.startswith('Seder')) or g in('Mishneh Torah','Shulchan Arukh') or (b['cat']=='Tanakh' and g in('Torah','Prophets','Writings')): W.append(b)
W.sort(key=lambda b:({'Talmud':0,'Halakhah':1,'Yerushalmi':2,'Mishnah':3}.get(b['cat'],4)))
print(len(W),sum(len(b['secs']) for b in W),flush=True)
def one(a):
    b,s=a
    for i in range(6):
        try:
            j=json.loads(urllib.request.urlopen(urllib.request.Request(U+urllib.parse.urlencode({'work':b['id'],'sec':s}),headers={'User-Agent':'TorahWorldBot/1.0 (nonprofit)'}),timeout=60).read()); break
        except Exception as e:
            time.sleep(2**i)
    else: return s,None
    c={}
    for x in j.get('comments') or []:
        if (b['type']=='daf' or b['group']=='Torah') and x['who'] in('Rashi','Tosafot','Rashbam','Ran'): c.setdefault(x['who'],{}).setdefault(str(x['idx']),[]).append(x['he'])
    return s,{'t':[x['he'] for x in j['segments']],'c':c}
with ThreadPoolExecutor(6) as ex:
    for b in W:
        r=dict(ex.map(one,[(b,s) for s in b['secs']])); m=[s for s in r if r[s] is None]
        json.dump({k:v for k,v in r.items() if v},open(O+b['id']+'.json','w'),ensure_ascii=False); print(b['id'],len(r),'missing',m[:5],flush=True)
print('ALL DONE')
