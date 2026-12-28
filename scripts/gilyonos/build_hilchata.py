#!/usr/bin/env python3
"""Leaflets "Omek HaPshat" of Machon Hilchata: their PDF pages, unchanged, are the first view ("orig": 1); the text of their Word files stands behind them for search. No OCR.
  build_hilchata.py --work DIR --out OUT [numbers...]   DIR holds <number>.doc|.docx and <number>.pdf (from the shared Drive folder; data/gilyonos/hilchata.json has the file ids).
Writes OUT/img/..., OUT/scans/, OUT/sections/, OUT/manifest/, OUT/catalog/; adds writers and Shulchan Aruch places to data/gilyonos/hilchata.json. Upload: upload_img.py, then scripts/upload_pack.py."""
import argparse, datetime, io, json, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path[:0] = [HERE, os.path.join(ROOT, 'scripts', 'divine_name')]
import names, hilchata_docx
BID, WORK = 'halakhah-omek-hapshat', 'halakhah/omek-hapshat'
SITE = 'https://hilchata.co.il'
LIC = dict(version='Gilyonos "Omek HaPshat" of Machon Hilchata: text from their Word files, pages from their PDF files', license='By written permission of Machon Hilchata (28 December 2026), shown without any change', source=SITE)
BIDI = re.compile('[\u200e\u200f\u202a-\u202e\u2066-\u2069\ufeff]')
def run(*a): return subprocess.run(a, capture_output=True, text=True).stdout
def writers(pdf):
    """only what the leaflet itself signs: the name under the closing words of the editor's column"""
    lines = [l.strip() for l in BIDI.sub('', run('pdftotext', pdf, '-')).split('\n') if l.strip()]
    out = [lines[i + 1] for i, l in enumerate(lines[:-1]) if l == 'בברכת התורה' and re.fullmatch('[א-ת\'"״׳ .]{6,40}', lines[i + 1])]
    return [{'name': n, 'role': 'דבר העורך'} for n in dict.fromkeys(out)]
SA = re.compile('(?:שו["\'״]{1,2}ע|שולחן ערוך)\\s*\\(?\\s*(?:(או["\'״]{1,2}ח|אורח חיים|יו["\'״]{1,2}ד|יורה דעה|אבן העזר|אה["\'״]{1,2}ע|חו["\'״]{1,2}מ|חושן משפט)\\s*)?סימן\\s+([א-ת]{1,4}(?:["\'״]{1,2}[א-ת])?)(?![א-ת])')
def one(a):
    work, n, out = a; pdf = f'{work}/{n}.pdf'
    doc = f'{work}/{n}.docx'
    if not os.path.exists(doc):
        d = f'{out}/_docx'; doc = f'{d}/{n}.docx'
        if not os.path.exists(doc): subprocess.run(['soffice', f'-env:UserInstallation=file:///tmp/lo-{os.getpid()}', '--headless', '--convert-to', 'docx', '--outdir', d, f'{work}/{n}.doc'], capture_output=True, timeout=300, check=True)
    D = hilchata_docx.Doc(doc); ps, notes = D.paragraphs()
    pages = int(re.search(r'Pages:\s+(\d+)', run('pdfinfo', pdf))[1]); img = []
    for k in range(1, pages + 1):
        f = f'{out}/img/{BID}/{n}-{k}.webp'
        if not os.path.exists(f):
            b = subprocess.run(['pdftoppm', '-r', '200', '-scale-to-x', '1400', '-scale-to-y', '-1', '-f', str(k), '-l', str(k), '-png', pdf], capture_output=True).stdout
            Image.open(io.BytesIO(b)).convert('RGB').save(f, 'WEBP', quality=62, method=3)
        w, h = Image.open(f).size; img.append([os.path.relpath(f, out), w, h])
    order = []
    def mark(t): return re.sub('\x00(\\w+)\x00', lambda m: (order.append(m[1]) if m[1] not in order else None) or f'<sup>{order.index(m[1]) + 1}</sup>', t)
    body = [mark(p['html']) for p in ps]
    body += [f'{i + 1}. {notes[k]}' for i, k in enumerate(order) if k in notes]
    plain = re.sub('<[^>]+>', '', '\n'.join(body))
    sa = {}
    for m in SA.finditer(plain): sa[' '.join(x for x in m.groups() if x)] = sa.get(' '.join(x for x in m.groups() if x), 0) + 1
    return n, img, body, writers(pdf), sa, dict(D.stats), len(order)
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--work', required=True); ap.add_argument('--out', required=True); ap.add_argument('numbers', nargs='*', type=int); a = ap.parse_args()
    path = os.path.join(ROOT, 'data', 'gilyonos', 'hilchata.json'); L = json.load(open(path)); by = {e['n']: e for e in L['leaflets']}
    nums = sorted(a.numbers or [n for n in by if os.path.exists(f'{a.work}/{n}.pdf')])
    for d in (f'img/{BID}', 'scans', 'manifest', 'catalog', '_docx', 'sections/' + WORK): os.makedirs(f'{a.out}/{d}', exist_ok=True)
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(one, [(a.work, n, a.out) for n in nums]))
    secs, lab, pages, count = [], {}, {}, names.NEW()
    for n, img, body, who, sa, stats, nnotes in R:
        e = by[n]; s = str(n); secs.append(s)
        lab[s] = names.rewrite(f"{n} · {e['title']}")[0][:110]
        head = [f'<b>{e["title"]}</b>', ' · '.join(x for x in (f'עומק הפשט, גיליון {n}', e['parsha'], e['year'], 'מכון הילכתא') if x)]
        if who: head.append(' · '.join(f'{w["role"]}: {w["name"]}' for w in who))
        segs = names.walk(head + body, count)
        assert all(names.verify(x, y) for x, y in zip(head + body, segs)), f'{n}: the names tool changed more than letters'
        e['writers'] = names.walk(who, names.NEW()); e['shulchan_aruch_cited'] = names.walk(sa, names.NEW()); e['built'] = True
        pdf_id = e['pdf'][0]['id']
        pages[s] = [{'img': p, 'w': w, 'h': h, 'page_url': f'https://drive.google.com/file/d/{pdf_id}/view', 'src': 0} for p, w, h in img]
        json.dump({'schema': 1, 'work': WORK, 'sec': s, 'book': 'Omek HaPshat', 'kind': 'mishnah', 'text': {**LIC, 'segments': segs}, 'commentary': []}, open(f'{a.out}/sections/{WORK}/{s}.json', 'w'), ensure_ascii=False)
        print(f'{n}: {len(img)} pages, {len(body)} paragraphs, {sum(map(len, body))} chars, {nnotes} footnotes, writer named: {bool(who)}, SA places cited: {sum(sa.values())}, {stats}')
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    entry = dict(id=BID, title='Omek HaPshat (gilyonos, Machon Hilchata)', he='עומק הפשט - גיליונות מכון הילכתא', cat='Halakhah', group='Contemporary Halakhah', order=9501, type='mishnah', secs=secs, secLabels=lab, secWord='גיליון', secWordEn='Gilyon', commentaries=0, base_license=LIC['license'], author='Machon Hilchata', orig=1, generated=now)
    json.dump({'schema': 1, 'books': [entry]}, open(f'{a.out}/catalog/zz-gilyonos-hilchata.json', 'w'), ensure_ascii=False)
    json.dump(dict(id=BID, work=WORK, book=entry['title'], catalog_entry=entry, sections=len(secs), base=LIC, commentaries=[], skipped=[], generated=now, note='Written permission of Machon Hilchata, 28 December 2026: everything appears without any change, with the name of the machon, the names of the writers and a link to them.'), open(f'{a.out}/manifest/{BID}.json', 'w'), ensure_ascii=False, indent=1)
    json.dump({'work': BID, 'pages': pages, 'sources': [{'name': 'מכון הילכתא', 'license': LIC['license'], 'url': SITE}]}, open(f'{a.out}/scans/{BID}.json', 'w'), ensure_ascii=False)
    json.dump(L, open(path, 'w'), ensure_ascii=False, indent=0)
    print(len(secs), 'leaflets,', sum(map(len, pages.values())), 'pages; holy-name changes (counts):', count)
if __name__ == '__main__': main()
