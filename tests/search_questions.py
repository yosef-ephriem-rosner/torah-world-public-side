import json,urllib.request,urllib.parse,re,sys
from concurrent.futures import ThreadPoolExecutor
L=sys.argv[1] if len(sys.argv)>1 else 'https://torah-world.yosefrosner39.workers.dev'
Q=['השבת אבדה ברוב עכו״ם','השבת אבידה ברוב גוים','הסגת גבול בחנות','יורד לאומנות חברו','מלבין פני חבירו ברבים','ספק ברכות להקל','מצוה הבאה בעבירה','תשלומין לתפילה שהחסיר','נר חנוכה על הפתח מבחוץ','בישול אחר בישול בלח','returning a lost object','why do we light candles on shabbat','פיקוח נפש דוחה שבת','אין שליח לדבר עבירה']
def f(q):
    try:
        r=json.load(urllib.request.urlopen(urllib.request.Request(L+'/api/search?limit=5&q='+urllib.parse.quote(q),headers={'User-Agent':'Mozilla/5.0'}),timeout=40))
        return q,[(x['work'][:38],x['sec'],len(set(re.findall(r'<mark[^>]*>([^<]*)',x['he']))),round(x.get('score') or 0)) for x in r['text'][:4]],{k:v for k,v in (r.get('meta') or {}).items() if k in('idea','relaxed','missing','ms','df')}
    except Exception as e: return q,str(e)[:90],''
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(f,Q): print(r[0],'|',r[1],'|',str(r[2])[:160])
