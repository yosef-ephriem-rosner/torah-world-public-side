#!/usr/bin/env python3
"""Step 3: import one archive.org book scan (OCR text file) into R2 format, sections of ~4 scanned pages, every section scored for OCR quality.
Usage: import_ia.py --id <identifier> --slug <english-slug> --title "English title" --he "שם" [--cat responsa] [--cat-en Responsa] [--out out]
Labels: license 'Public domain (pre-1900 print; scan from archive.org)', version 'archive.org OCR - machine read, unproofed'. Sections with quality < 0.88 are listed in manifest.unsure
and in docs/ia/unsure/<slug>.json for the Claude re-read pass (docs/OCR_AGENT.md)."""
import argparse, datetime, json, os, re, sys, urllib.parse, urllib.request
ap = argparse.ArgumentParser(); [ap.add_argument('--' + k) for k in ('id', 'slug', 'title', 'he')]; ap.add_argument('--cat', default='responsa'); ap.add_argument('--cat-en', default='Responsa'); ap.add_argument('--out', default='out'); ap.add_argument('--pages', type=int, default=4)
a = ap.parse_args(); UA = {'user-agent': 'TorahWorldBot/1.0 (nonprofit)'}
meta = json.load(urllib.request.urlopen(urllib.request.Request(f'https://archive.org/metadata/{a.id}', headers=UA), timeout=60))
files = [f['name'] for f in meta.get('files', [])]; txt = next((f for f in files if f.endswith('_djvu.txt')), None) or sys.exit('no OCR text file')
raw = urllib.request.urlopen(urllib.request.Request(f'https://archive.org/download/{a.id}/{urllib.parse.quote(txt)}' if False else f'https://archive.org/download/{a.id}/' + txt.replace(' ', '%20'), headers=UA), timeout=300).read().decode('utf-8', 'replace')
pages = [p for p in raw.split('\f')]
if len(pages) < 5:      # no page breaks in this OCR file: cut into pseudo-pages of ~45 lines
    L = [l for l in raw.split('\n')]; pages = ['\n'.join(L[i:i + 45]) for i in range(0, len(L), 45)]; a.pages = 3
H = re.compile(r'^[א-ת\'"״׳,.:;()\-–]{1,15}$')
def quality(t):
    toks = t.split(); 
    if len(toks) < 8: return 1.0
    good = sum(1 for w in toks if H.match(w) and any('א' <= c <= 'ת' for c in w)); return round(good / len(toks), 3)
bid = a.cat + '-' + a.slug; work = a.cat + '/' + a.slug; odir = os.path.join(a.out, 'sections', work); os.makedirs(odir, exist_ok=True)
secs, labels, unsure = [], {}, []
for i in range(0, len(pages), a.pages):
    chunk = pages[i:i + a.pages]; lines = [re.sub(r'\s+', ' ', l).strip() for p in chunk for l in p.split('\n')]; lines = [l for l in lines if len(l) > 2]
    if sum(len(l) for l in lines) < 80: continue
    sid = '%04d' % (len(secs) + 1); q = quality(' '.join(lines)); secs.append(sid); ver = 'archive.org OCR - machine read, may contain errors'
    fx = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'ocr_fixes', a.slug, sid + '.json')      # Claude re-read (see docs/OCR_AGENT.md) replaces the machine OCR
    if os.path.exists(fx): f = json.load(open(fx)); lines = f['segments']; q = f.get('quality', 0.97); ver = 'archive.org scan, re-read by AI (' + f.get('model', 'Claude Opus, high effort') + ', ' + str(f.get('passes', 1)) + ' pass(es)) - may still contain errors'; labels[sid] = f'עמ׳ {i + 1}–{min(i + a.pages, len(pages))}'
    if q < 0.88: unsure.append({'sec': sid, 'quality': q, 'scan_pages': [i + 1, min(i + a.pages, len(pages))]})
    json.dump({'schema': 1, 'work': work, 'sec': sid, 'book': a.title, 'kind': 'mishnah', 'quality': q,
               'others': [{'name': 'Archive.org scan (read the original pages)', 'url': f'https://archive.org/details/{a.id}/page/n{i}'}, {'name': 'Sefaria (search)', 'url': 'https://www.sefaria.org/search?q=' + urllib.parse.quote(a.he)}],
               'text': {'version': ver, 'license': 'Public Domain', 'source': f'https://archive.org/details/{a.id}', 'segments': lines}, 'commentary': []}, open(os.path.join(odir, sid + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
entry = {'id': bid, 'title': a.title + ' (OCR)', 'he': a.he, 'cat': a.cat_en, 'group': 'archive.org scans', 'order': 9100, 'type': 'mishnah', 'secs': secs, 'secWord': 'עמודים', 'secWordEn': 'Pages', 'commentaries': 0, 'base_license': 'Public Domain', 'generated': now, 'secLabels': labels}
for d in ('manifest', 'catalog'): os.makedirs(os.path.join(a.out, d), exist_ok=True)
json.dump({'id': bid, 'work': work, 'family': 'archive-org', 'book': a.title, 'catalog_entry': entry, 'sections': len(secs), 'unsure': unsure, 'base': {'version': 'archive.org OCR', 'license': 'Public Domain', 'source': f'https://archive.org/details/{a.id}'}, 'commentaries': [], 'skipped': [], 'generated': now,
           'note': 'Scan of a pre-1900 print from archive.org; text is unproofed OCR.'}, open(os.path.join(a.out, 'manifest', bid + '.json'), 'w'), ensure_ascii=False, indent=1)
json.dump({'schema': 1, 'books': [entry]}, open(os.path.join(a.out, 'catalog', 'ia-' + a.slug + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
os.makedirs(os.path.join(a.out, 'unsure'), exist_ok=True); json.dump({'id': a.id, 'book': bid, 'unsure': unsure}, open(os.path.join(a.out, 'unsure', a.slug + '.json'), 'w'), ensure_ascii=False)
print(bid, len(secs), 'sections,', len(unsure), 'unsure')
