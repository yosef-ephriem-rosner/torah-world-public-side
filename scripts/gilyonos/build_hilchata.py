#!/usr/bin/env python3
"""Leaflets "Omek HaPshat" of Machon Hilchata: their PDF pages, unchanged, are the first view ("orig": 1); the text of their Word files stands behind them for search. No OCR.
  build_hilchata.py --work DIR --out OUT numbers...   (groups add up: OUT/sections keeps the earlier ones and data/gilyonos/hilchata.json their pictures; catalog, scans and manifest list all)
DIR holds <number>.doc|.docx and <number>.pdf (from the shared Drive folder; data/gilyonos/hilchata.json has the file ids).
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
NOTE = '<i><bdi dir="ltr">Text from the Word file of the machon; the printed pages above decide.</bdi><br>הטקסט מקובץ הוורד של המכון; הדפים המודפסים שלמעלה הם הקובעים.</i>'
letters = lambda t: re.sub('[^א-ת]', '', t)
def tokens(t): return [w for w in map(letters, t.split()) if w]
class Haystack:
    """letters only, no spaces: a run of words is "there" if its letters stand together in one of the texts"""
    def __init__(s, texts): s.b = [letters(t) for t in texts]
    def covered(s, words):
        """a word is there if it stands in a run of three neighbouring words that is there, or of two with 8 letters or more (narrow columns beside pictures break longer runs)"""
        ok = [False] * len(words)
        for k, least in ((min(3, len(words)), 0), (2, 8)):
            for i in range(len(words) - k + 1):
                r = ''.join(words[i:i + k])
                if len(r) >= least and any(r in b for b in s.b): ok[i:i + k] = [True] * k
        return ok
    def missing(s, words, skip=()): return sum(not o and i not in skip for i, o in enumerate(s.covered(words)))
def pdf_texts(pdf): return [BIDI.sub('', run('pdftotext', *o, pdf, '-')) for o in ([], ['-raw'], ['-layout'])]
def pdf_only(pdf, word_text):
    """what stands on the pages and not in the Word file (editor's column, side boxes, back page), from the PDF's own text layer. For search only.
    Kept only where the layer is clean: lines with vowel signs come out broken and are left; a block with many single letters or final letters in the wrong place is left.
    The order of words is measured on the part that both have: under 90% of neighbouring pairs in the Word order, and nothing of this leaflet is taken."""
    t = run('pdftotext', pdf, '-')
    t = BIDI.sub('', re.sub('\u202a([^\u202c\n]*)\u202c', lambda m: ' '.join(reversed(m[1].split(' '))), t))
    have = Haystack([word_text]); w = tokens(word_text); pairs = set(zip(w, w[1:])); vocab = set(w); good = total = 0; out = []
    for block in re.split(r'\n\s*\n|\f', t):
        lines = [l.strip() for l in block.split('\n') if l.strip() and not re.search('[\u0591-\u05c7]|@|\\d{2,3}-?\\d{6,7}', l)]
        x = re.sub(r'\s+', ' ', ' '.join(lines)); ws = tokens(x)
        if len(ws) < 8: continue
        share = 1 - have.missing(ws) / len(ws)
        if share >= .8:
            for a, b in zip(ws, ws[1:]):
                if a in vocab and b in vocab: total += 1; good += (a, b) in pairs
        if share > .3: continue
        if sum(len(q) == 1 for q in ws) > .12 * len(ws) or sum(bool(re.search('[ךםןףץ].|^[ךםןףץ]', q)) for q in ws) > .03 * len(ws): continue
        out.append(re.sub(r'\s+([.,:;?!])', r'\1', x))
    order = good / total if total else 0
    return (out if order >= .9 else []), order
def one(a):
    work, n, out = a; pdf = f'{work}/{n}.pdf'
    doc = f'{work}/{n}.docx'
    if not os.path.exists(doc) and os.path.exists(f'{work}/{n}.doc'):
        d = f'{out}/_docx'; doc = f'{d}/{n}.docx'
        if not os.path.exists(doc): subprocess.run(['soffice', f'-env:UserInstallation=file:///tmp/lo-{os.getpid()}', '--headless', '--convert-to', 'docx', '--outdir', d, f'{work}/{n}.doc'], capture_output=True, timeout=300, check=True)
    D = hilchata_docx.Doc(doc) if os.path.exists(doc) else None; ps, notes = D.paragraphs() if D else ([], {})
    pages = int(re.search(r'Pages:\s+(\d+)', run('pdfinfo', pdf))[1]); img = []
    for k in range(1, pages + 1):
        f = f'{out}/img/{BID}/{n}-{k}.webp'
        if not os.path.exists(f):
            b = subprocess.run(['pdftoppm', '-r', '200', '-scale-to-x', '1400', '-scale-to-y', '-1', '-f', str(k), '-l', str(k), '-png', pdf], capture_output=True).stdout
            Image.open(io.BytesIO(b)).convert('RGB').save(f, 'WEBP', quality=62, method=3)
        w, h = Image.open(f).size; img.append([os.path.relpath(f, out), w, h])
    hay = Haystack(pdf_texts(pdf)); kept, left, miss, total = [], [], 0, 0
    for i, p in enumerate(ps):
        lab_free = re.sub(r'^([א-ת]{1,3}|\d+)\. ', '', p['plain']); ws = tokens(lab_free)
        if not ws: kept.append(p); continue
        pointed = {j for j, q in enumerate(q for q in lab_free.split() if letters(q)) if re.search('[\u05b0-\u05bc]', q)}      # the layer breaks pointed words: not counted
        m = hay.missing(ws, pointed); miss += m; total += len(ws)
        if m > max(1, round(.03 * len(ws))): left.append(i)
        else: kept.append(p)
    pct = round(100 * miss / max(1, total), 1) if D else None
    order = []
    def mark(t): return re.sub('\x00(\\w+)\x00', lambda m: (order.append(m[1]) if m[1] not in order else None) or f'<sup>{order.index(m[1]) + 1}</sup>', t)
    body = [mark(p['html']) for p in kept]
    body += [f'{i + 1}. {notes[k]}' for i, k in enumerate(order) if k in notes]
    extra, score = pdf_only(pdf, ' '.join(p['plain'] for p in ps)) if D else ([], 0)
    info = dict(left=left, pct=pct, pictures_only=not D or pct > 5, extra=[x.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;') for x in extra], order=round(score, 3))
    if info['pictures_only']: body = []
    plain = re.sub('<[^>]+>', '', '\n'.join(body))
    sa = {}
    for m in SA.finditer(plain): sa[' '.join(x for x in m.groups() if x)] = sa.get(' '.join(x for x in m.groups() if x), 0) + 1
    return n, img, body, writers(pdf), sa, dict(D.stats) if D else {}, len(order), info
def safe(a):
    try: return one(a)
    except Exception as e: return a[1], None, f'{type(e).__name__}: {str(e)[:200]}'
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--work', required=True); ap.add_argument('--out', required=True); ap.add_argument('numbers', nargs='*', type=int); a = ap.parse_args()
    path = os.path.join(ROOT, 'data', 'gilyonos', 'hilchata.json'); L = json.load(open(path)); by = {e['n']: e for e in L['leaflets']}
    nums = sorted(a.numbers or [n for n in by if os.path.exists(f'{a.work}/{n}.pdf')])
    for d in (f'img/{BID}', 'scans', 'manifest', 'catalog', '_docx', 'sections/' + WORK): os.makedirs(f'{a.out}/{d}', exist_ok=True)
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(safe, [(a.work, n, a.out) for n in nums]))
    count = names.NEW(); failed = [(r[0], r[2]) for r in R if r[1] is None]
    for n, img, body, who, sa, stats, nnotes, info in (r for r in R if r[1] is not None):
        e = by[n]; s = str(n)
        head = [f'<b>{e["title"]}</b>', ' · '.join(x for x in (f'עומק הפשט, גיליון {n}', e['parsha'], e['year'], 'מכון הילכתא') if x)]
        if who: head.append(' · '.join(f'{w["role"]}: {w["name"]}' for w in who))
        src = head + ([NOTE] if body else []) + body + [f'<span class="pdfonly">{x}</span>' for x in info['extra']]
        segs = names.walk(src, count)
        assert all(names.verify(x, y) for x, y in zip(src, segs)), f'{n}: the names tool changed more than letters'
        e['writers'] = names.walk(who, names.NEW()); e['shulchan_aruch_cited'] = names.walk(sa, names.NEW()); e['built'] = True; e['paragraphs_left_out'] = info['left']; e['words_not_in_pdf_percent'] = info['pct']; e['pictures_only'] = info['pictures_only']
        e['pictures'] = [[w, h] for _, w, h in img]
        json.dump({'schema': 1, 'work': WORK, 'sec': s, 'book': 'Omek HaPshat', 'kind': 'mishnah', 'text': {**LIC, 'segments': segs}, 'commentary': []}, open(f'{a.out}/sections/{WORK}/{s}.json', 'w'), ensure_ascii=False)
        print(f'{n}: {len(img)} pages, {len(body)} paragraphs, {sum(map(len, body))} chars, {nnotes} footnotes, writer named: {bool(who)}, SA places cited: {sum(sa.values())}, {stats} | not in PDF {info["pct"]}%, left out {info["left"]}, PDF-only blocks {len(info["extra"])}, word order {info["order"]}')
    built = sorted((e for e in L['leaflets'] if e.get('built')), key=lambda e: e['n']); secs = [str(e['n']) for e in built]
    lab = {str(e['n']): names.rewrite(f"{e['n']} · {e['title']}")[0][:110] for e in built}
    pages = {str(e['n']): [{'img': f"img/{BID}/{e['n']}-{k}.webp", 'w': w, 'h': h, 'page_url': f"https://drive.google.com/file/d/{e['pdf'][0]['id']}/view", 'src': 0} for k, (w, h) in enumerate(e['pictures'], 1)] for e in built}
    missing = [s for s in secs if not os.path.exists(f'{a.out}/sections/{WORK}/{s}.json')]
    assert not missing, f'sections of earlier groups are not in OUT (build them again): {missing[:20]}'
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    entry = dict(id=BID, title='Omek HaPshat', he='עומק הפשט', cat='Halakhah', group='Contemporary Halakhah', order=9501, type='mishnah', secs=secs, secLabels=lab, secWord='גיליון', secWordEn='Gilyon', commentaries=0, base_license=LIC['license'], author='Machon Hilchata', orig=1, generated=now)
    json.dump({'schema': 1, 'books': [entry]}, open(f'{a.out}/catalog/zz-gilyonos-hilchata.json', 'w'), ensure_ascii=False)
    json.dump(dict(id=BID, work=WORK, book=entry['title'], catalog_entry=entry, sections=len(secs), base=LIC, commentaries=[], skipped=[], generated=now, note='Written permission of Machon Hilchata, 28 December 2026: everything appears without any change, with the name of the machon, the names of the writers and a link to them.'), open(f'{a.out}/manifest/{BID}.json', 'w'), ensure_ascii=False, indent=1)
    json.dump({'work': BID, 'pages': pages, 'sources': [{'name': 'מכון הילכתא', 'license': LIC['license'], 'url': SITE}]}, open(f'{a.out}/scans/{BID}.json', 'w'), ensure_ascii=False)
    json.dump(L, open(path, 'w'), ensure_ascii=False, indent=0)
    cat = os.path.join(ROOT, 'data', 'catalog', 'zz-gilyonos-hilchata.json'); json.dump({'schema': 1, 'books': [entry]}, open(cat, 'w'), ensure_ascii=False)
    print(len(secs), 'leaflets in all,', sum(map(len, pages.values())), 'pages; holy-name changes in this group (counts):', count)
    print('FAILED:', failed)
if __name__ == '__main__': main()
