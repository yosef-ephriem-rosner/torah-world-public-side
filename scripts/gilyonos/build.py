#!/usr/bin/env python3
"""Leaflets (gilyonos) that come as PDF: the original pages are the default view, the text stands behind them for search and for whoever wants it ("orig": 1 in the catalog, public/extras.js).
  build.py --work DIR --out OUT     DIR has list.json and pdf/ (fetch.py). Writes OUT/img/<book>/<file>-<page>.webp, OUT/scans/<book>.json, sections, manifest, catalog/zz-gilyonos.json.
Upload: images with scripts/gilyonos/upload_img.py, the rest with scripts/upload_pack.py. Gilyonos without a text layer get a line that says so ("pending" in the report) until they are read."""
import argparse, datetime, io, json, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'divine_name')); import names
BID, WORK = 'halakhah-azamra-lishmecha', 'halakhah/azamra-lishmecha'
LIC = dict(version='Gilyonos "Azamra LeShimcha", text taken from the original PDF files', license="By written permission of the beis hora'ah (25 December 2026)", source='https://groups.google.com/g/azamera717')
BIDI = re.compile('[\u200e\u200f\u202a-\u202e\u2066-\u2069\ufeff]')
def text(p):
    t = subprocess.run(['pdftotext', p, '-'], capture_output=True, text=True).stdout; out = []
    t = re.sub('\u202a([^\u202c\n]*)\u202c', lambda m: ' '.join(reversed(m[1].split(' '))), t); t = BIDI.sub('', t)      # points and numbers stand in their own left-to-right runs, spaces reversed
    for page in t.split('\f'):
        for par in re.split(r'\n\s*\n', page):
            cur = ''
            for l in par.split('\n'):
                l = re.sub(r'\s+', ' ', l).strip()
                if not l: continue
                if cur and re.match(r"[א-ת]{1,3}['׳]?\s?\.\s", l): out.append(cur); cur = l
                else: cur = (cur + ' ' + l).strip()
            if cur: out.append(cur)
    out = [re.sub(r'\s+([.,:;?!])', r'\1', x) for x in out if len(re.findall('[א-ת]', x)) > 1 and not re.fullmatch(r'אזמרה לשמך\s*\|?\s*\d*', x)]
    return [names.rewrite(x.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))[0] for x in out]
def one(a):
    src, i, out = a; p = f'{src}/pdf/{i}'; n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', p], capture_output=True, text=True).stdout)[1]); im = []
    for k in range(1, n + 1):
        f = f'{out}/img/{BID}/{i[:14].lower().replace("_", "-")}-{k}.webp'
        if not os.path.exists(f):
            b = subprocess.run(['pdftoppm', '-r', '200', '-scale-to-x', '1400', '-scale-to-y', '-1', '-f', str(k), '-l', str(k), '-png', p], capture_output=True).stdout
            Image.open(io.BytesIO(b)).convert('RGB').save(f, 'WEBP', quality=62, method=3)
        w, h = Image.open(f).size; im.append([os.path.relpath(f, out), w, h])
    return i, im, text(p)
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--work', required=True); ap.add_argument('--out', required=True); a = ap.parse_args(); G = json.load(open(a.work + '/list.json'))
    for d in (f'img/{BID}', 'scans', 'manifest', 'catalog', 'sections/' + WORK): os.makedirs(f'{a.out}/{d}', exist_ok=True)
    I = list(dict.fromkeys(i for g in G for i in g['ids'])); 
    with ProcessPoolExecutor(4) as ex: D = {i: (im, t) for i, im, t in ex.map(one, [(a.work, i, a.out) for i in I], chunksize=2)}
    secs, lab, pages, pend, used, seen = [], {}, {}, [], set(), set()
    for g in G:
        ids = [i for i in dict.fromkeys(g['ids']) if i not in seen]
        if not ids: continue
        seen.update(ids); base = re.sub(r'\s', '', g['n'] or '') or 'm%02d' % (len(secs) + 1); s = base; k = 2
        while s in used: s = f'{base}-{k}'; k += 1
        used.add(s); secs.append(s); head = re.sub(r'\s*\(.*?\)\s*', ' ', g['head']).strip(); lab[s] = names.rewrite(' · '.join(x for x in (head, g['title']) if x))[0][:110]
        seg = ['<b>' + names.rewrite(x)[0] + '</b>' for x in [lab[s]]] + ([names.rewrite('הנושאים: ' + ' · '.join(g['topics']))[0]] if g['topics'] else [])
        body = [x for i in ids for x in D[i][1]]
        if sum(len(x) for x in body) < 400: pend.append(s); body = ['הטקסט של גיליון זה עדיין לא הופק. ראו את הדפים המקוריים.']
        pages[s] = [{'img': p, 'w': w, 'h': h, 'page_url': 'https://drive.google.com/file/d/' + i + '/view', 'src': 0} for i in ids for p, w, h in D[i][0]]
        json.dump({'schema': 1, 'work': WORK, 'sec': s, 'book': 'Azamra LeShimcha', 'kind': 'mishnah', 'text': {**LIC, 'segments': seg + body}, 'commentary': []}, open(f'{a.out}/sections/{WORK}/{s}.json', 'w'), ensure_ascii=False)
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    e = dict(id=BID, title='Azamra LeShimcha (gilyonos)', he='אזמרה לשמך - גיליונות', cat='Halakhah', group='Contemporary Halakhah', order=9500, type='mishnah', secs=secs, secLabels=lab, secWord='גיליון', secWordEn='Gilyon', commentaries=0, base_license=LIC['license'], author='Rav Amram Fried', orig=1, generated=now)
    json.dump({'schema': 1, 'books': [e]}, open(a.out + '/catalog/zz-gilyonos.json', 'w'), ensure_ascii=False)
    json.dump(dict(id=BID, work=WORK, book=e['title'], catalog_entry=e, sections=len(secs), base=LIC, commentaries=[], skipped=[], generated=now, note="The beis hora'ah of Rav Amram Fried answered the owner of the site in writing on 25 December 2026 that the gilyonos may be taken from its site. Shown unchanged, with the name of the Rav and of the leaflet."), open(f'{a.out}/manifest/{BID}.json', 'w'), ensure_ascii=False, indent=1)
    json.dump({'work': BID, 'pages': pages, 'sources': [{'name': 'אזמרה לשמך', 'license': LIC['license'], 'url': LIC['source']}]}, open(f'{a.out}/scans/{BID}.json', 'w'), ensure_ascii=False)
    print(len(secs), 'gilyonos,', sum(map(len, pages.values())), 'pages; without text:', len(pend), pend)
if __name__ == '__main__': main()
