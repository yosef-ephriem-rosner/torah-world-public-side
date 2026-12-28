#!/usr/bin/env python3
"""Cleaning of book-specific templates before import_wikisource_scan.py with wikisource_partial.json: reads pages.json, writes pages2.json in the current folder.
After the build: contents pages and empty front matter were removed by hand, and each catalog entry got a "partial" note {he,en}."""
import json,re,collections
P=json.load(open('pages.json')); C=collections.Counter()
roots=('מגלה צפונות','מאה שערים','תשובות חכמי צרפת','קונטרס הספיקות','ספר המנהיג','עשרה מאמרות')
def mine(k): return any(k==r or k.startswith(r+'/') or k.startswith(r+' ') for r in roots)
for k,v in P.items():
    if not mine(k): continue
    v=re.sub(r'\{\{\s*עשרה מאמרות\s*\|[^{}]*\}\}','',v)
    v=re.sub(r'\{\{\s*הערה\s*\|[^{}]*ויקיעורך[^{}]*\}\}','',v)
    v=re.sub(r'\{\{\s*ממ\s*\|([^{}|]*)\|([^{}|]*)\}\}',r'(\1, \2)',v)
    v=re.sub(r'\{\{\s*גמט(?: דגש)?\s*\|([^{}|]*)\}\}',r'\1',v)
    v=re.sub(r'\{\{\s*מצ\s*\|[^{}|]*\|[^{}|]*\|[^{}|]*\|([^{}|]*)\}\}',r'\1',v)
    for _ in range(4):
        v=re.sub(r'\{\{\s*ממ\s*\|([^{}|]*)\|([^{}|]*)\|([^{}|]*)\}\}',r'(\1 \2, \3)',v)
        v=re.sub(r'\{\{\s*(?:מצ|צמפ)\s*\|([^{}|]*)\|([^{}|]*)\|([^{}|]*)\}\}',r'\3 (\1, \2)',v)
        v=re.sub(r'\{\{\s*הפניה לפסוק\s*\|([^{}|]*)\|([^{}|]*)\}\}',r'\1, \2',v)
        v=re.sub(r'\{\{\s*דה מפרש\s*\|([^{}|]*)\}\}',r"'''\1'''",v)
    P[k]=v
    for m in re.finditer(r'\{\{\s*([^|{}\n]{1,30}?)\s*[|}]',v): C[(k.split('/')[0].split(' ')[0],m[1])]+=1
json.dump(P,open('pages2.json','w'),ensure_ascii=False)
for x,c in C.most_common(30): print(x,c)
