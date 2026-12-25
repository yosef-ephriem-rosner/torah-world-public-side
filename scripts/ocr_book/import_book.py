#!/usr/bin/env python3
"""Turns the finished OCR pages of a sefer into a real book on the site: text by the sefer's own divisions, the printed notes placed on the words they belong to, page photos beside each section.

  python3 scripts/ocr_book/import_book.py <slug> --ocr <dir with pages/n<k>.txt> [--lines <data/ocr_train/<slug>.lines.jsonl>] --out <dir>
Writes files only (sections/, manifest/, catalog/zz-ocr.json is merged with what is live, scans/). Then: scripts/upload_pack.py <out>, links.py, and the search index.
How each sefer is divided is written in books.py. Holy names were rewritten in the readings already; they are rewritten and checked once more here."""
import argparse, datetime, json, os, sys, urllib.error, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'divine_name'), os.path.join(HERE, '..', 'scans')]
import names, books  # noqa: E402
import build as B    # noqa: E402  R2 reader
def live_books():
    try: return json.loads(urllib.request.urlopen(urllib.request.Request(B.BASE + 'catalog/zz-ocr.json', headers={'Authorization': 'Bearer ' + os.environ.get('CLOUDFLARE_API_TOKEN', 'dummy')}), timeout=60).read())['books']
    except urllib.error.HTTPError as e:
        if e.code == 404: return []
        raise

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('slug'); ap.add_argument('--ocr', required=True); ap.add_argument('--lines', default=''); ap.add_argument('--out', required=True); ap.add_argument('--partial', action='store_true'); a = ap.parse_args()
    bk = books.BOOKS[a.slug]; x = next(b for b in json.load(open(os.path.join(HERE, '..', '..', 'data', 'scans', 'photo_books.json'), encoding='utf-8'))['books'] if b['id'] == bk['id']); bid = x['id']; work = bid.replace('-', '/', 1)
    secs, warn = bk['parse'](a.ocr, a.lines); src = f"https://archive.org/details/{x['archive_id']}"; ver = f"{x['print']}, read from the photos by computer; may contain errors"
    scan = json.loads(B.r2('GET', f'scans/{bid}.json')); byleaf = {p[0]['page_url'].split('/page/n')[1].split('/')[0]: p[0] for p in scan['pages'].values()} if 'leaves' not in scan else scan['leaves']
    od = os.path.join(a.out, 'sections', *work.split('/')); os.makedirs(od, exist_ok=True); labels, pages, words, nn = {}, {}, 0, 0
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    for s in secs:
        seg = [names.rewrite(t)[0] for t in s['segs']]; notes = {str(i): [names.rewrite(t)[0] for t in v] for i, v in sorted(s['notes'].items())}
        words += sum(len(t.split()) for t in seg); nn += sum(map(len, notes.values()))
        com = [{'who': bk['notes_who'], 'title': bk['notes_title'], 'version': x['print'], 'license': 'Public Domain', 'source': src, 'seg': notes}] if notes else []
        json.dump({'schema': 1, 'work': work, 'sec': s['id'], 'book': x['title'], 'kind': 'mishnah', 'text': {'version': ver, 'license': 'Public Domain', 'source': src, 'segments': seg}, 'commentary': com}, open(os.path.join(od, s['id'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        labels[s['id']] = s['label']; pages[s['id']] = [byleaf[str(k)] for k in s['pages'] if str(k) in byleaf]
        miss = [k for k in s['pages'] if str(k) not in byleaf]
        if miss: warn.append(f"{s['id']}: no photo of leaf {miss}")
    used = {k for s in secs for k in map(str, s['pages'])}; left = [k for k in byleaf if k not in used]
    entry = {'id': bid, 'title': x['title'], 'he': x['he'], 'cat': x['cat'], 'group': x['group'], 'order': 9300, 'type': 'mishnah', 'secs': [s['id'] for s in secs], 'secWord': bk['secWord'][0], 'secWordEn': bk['secWord'][1], 'secLabels': labels, 'commentaries': 1 if nn else 0,
             'base_license': 'Public Domain', 'author': x['author'], 'generated': now}
    for d in ('manifest', 'catalog', 'scans'): os.makedirs(os.path.join(a.out, d), exist_ok=True)
    w = lambda p, o: json.dump(o, open(os.path.join(a.out, p), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    w(f'manifest/{bid}.json', {'id': bid, 'work': work, 'family': 'ocr', 'book': x['title'], 'catalog_entry': entry, 'sections': len(secs), 'base': {'version': ver, 'license': 'Public Domain', 'source': src}, 'commentaries': [bk['notes_who']] if nn else [], 'generated': now})
    w(f'scans/{bid}.json', {'schema': 1, 'work': bid, 'sources': scan['sources'], 'pages': pages, 'leaves': byleaf})       # leaves: every photo by its page number, for a later run
    live = live_books(); w('catalog/zz-ocr.json', {'schema': 1, 'books': [b for b in live if b['id'] != bid] + [entry]})
    c = names.NEW()
    for r, _, fs in os.walk(a.out):
        for f in fs: names.walk(json.load(open(os.path.join(r, f), encoding='utf-8')), c)
    print(f"{bid}: {len(secs)} sections, {words} words, {nn} notes; photos not used: {left}; holy names left: {sum(c.values())}"); [print('  !', m) for m in warn]
    sys.exit(1 if sum(c.values()) else 0)
if __name__ == '__main__': main()
