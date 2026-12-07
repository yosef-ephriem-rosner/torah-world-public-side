# map import_ia.py sections (45-line pseudo-pages) to scan pages via djvu.xml
import sys, re, json, html
txt, xml, outp = sys.argv[1:4]
raw = open(txt, encoding='utf-8', errors='replace').read()
X = open(xml, encoding='utf-8', errors='replace').read()
pages = []
for obj in re.findall(r'<OBJECT.*?</OBJECT>', X, re.S):
    ls = []
    for ln in re.findall(r'<LINE>(.*?)</LINE>', obj, re.S):
        w = [html.unescape(x) for x in re.findall(r'<WORD[^>]*>(.*?)</WORD>', ln, re.S)]
        ls.append(' '.join(w))
    pages.append(ls)
norm = lambda s: re.sub(r'\s+', '', s)
flat = [(pi, li, norm(t)) for pi, ls in enumerate(pages) for li, t in enumerate(ls)]
L = raw.split('\n'); owner = [None]*len(L); j = 0
for k, l in enumerate(L):
    n = norm(l)
    if not n: continue
    for jj in range(j, min(j+40, len(flat))):
        if flat[jj][2] == n: owner[k] = (flat[jj][0], flat[jj][1]); j = jj+1; break
prevf=[None]*len(L); nextf=[None]*len(L); last=(0,0)
for k in range(len(L)):
    if owner[k] is not None: last=owner[k]
    prevf[k]=last
last=None
for k in range(len(L)-1,-1,-1):
    if owner[k] is not None: last=owner[k]
    nextf[k]=last or prevf[k]
PS = 45; per = 3; secs = []
pp = [L[i:i+PS] for i in range(0, len(L), PS)]
for i in range(0, len(pp), per):
    s = i*PS; e = min((i+per)*PS, len(L))
    lines = [re.sub(r'\s+', ' ', l).strip() for l in L[s:e]]
    if sum(len(l) for l in lines if len(l) > 2) < 80: continue
    st = nextf[s]; en = prevf[e-1]
    secs.append({'sec': '%04d' % (len(secs)+1), 'from': st, 'to': en})
json.dump({'npages': len(pages), 'lines_per_page': [len(p) for p in pages], 'secs': secs}, open(outp, 'w'))
print(len(secs), 'matched', sum(1 for o in owner if o), 'of', len(L))
for s in secs: print(s['sec'], s['from'], s['to'])
