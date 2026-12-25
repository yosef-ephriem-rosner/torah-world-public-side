#!/usr/bin/env python3
"""Puts a sefer on the site as PHOTOS ONLY, before its text has been read. One section = one printed page.

  python3 scripts/scans/photo_book.py --work <dir> [rank ...]        ranks of data/scans/photo_books.json; nothing given = all
Needs pillow, numpy; CLOUDFLARE_API_TOKEN. Can be run again: photos already online are skipped.
Writes img/<book>/n<leaf>.webp, scans/<book>.json, packs/<book>/*, manifest/<book>.json; the list catalog/zz-photos.json is written after every book, so a
sefer appears only when all its photos are there. When the text is ready the real book takes the same id: remove its entry from photo_books.json ("done": true) and run again."""
import argparse, datetime, http.client, io, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
from common import UA
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import upload_r2 as U
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); LIST = os.path.join(ROOT, 'data', 'scans', 'photo_books.json')
def put(key, data, ctype='application/json; charset=utf-8'): U.call('PUT', f'{U.API}/accounts/{U.account()}/r2/buckets/torah-world-data/objects/{key}', data, ctype)
js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode()

def leaves(spec):
    out = []
    for part in spec.split(','):
        a, _, b = part.partition('-'); a, b = int(a), int(b or a); out += list(range(a, b + 1)) if b >= a else list(range(a, b - 1, -1))
    return out

def current():
    try: return json.loads(urllib.request.urlopen(urllib.request.Request(B.BASE + 'catalog/zz-photos.json', headers={'Authorization': 'Bearer ' + os.environ.get('CLOUDFLARE_API_TOKEN', 'dummy')}), timeout=60).read()).get('books', [])
    except urllib.error.HTTPError as e:
        if e.code == 404: return []
        raise

def book(x, work):
    bid, ia = x['id'], x['archive_id']; L = leaves(x['leaves']); url = lambda k: f'https://archive.org/details/{ia}/page/n{k}/mode/1up'
    old = {p[0]['img']: p[0] for p in json.loads(B.r2('GET', f'scans/{bid}.json') or b'{}').get('pages', {}).values()}; log = os.path.join(work, bid + '.done.json'); done = json.load(open(log)) if os.path.exists(log) else {}
    def one(k):
        key = f'img/{bid}/n{k}.webp'
        if key in old: return k, old[key]
        if str(k) in done: return k, done[str(k)]
        for i, w in enumerate((2100, 1800, 2400, *range(2090, 1500, -30))):   # archive.org sometimes keeps a cut-off copy of one size; another width works
            q = urllib.request.Request(f'https://archive.org/download/{ia}/page/n{k}_w{w}.jpg', headers={'User-Agent': UA})
            try: im = Image.open(io.BytesIO(urllib.request.urlopen(q, timeout=120).read())).convert('RGB'); break
            except (OSError, http.client.HTTPException):
                if i == 22: print('no complete photo of leaf', k, flush=True); raise
                time.sleep(2 + min(i, 6))
        im = B.finish(im); B.r2('PUT', key, B.encode(im), 'image/webp'); v = {'src': 0, 'img': key, 'w': im.width, 'h': im.height, 'page_url': url(k)}; done[str(k)] = v
        if len(done) % 25 == 0: json.dump(dict(done), open(log, 'w'))
        return k, v
    with ThreadPoolExecutor(4) as ex: P = dict(ex.map(one, L))
    json.dump(done, open(log, 'w')); src = f'https://archive.org/details/{ia}'; secs = [str(i + 1) for i in range(len(L))]; now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    B.r2('PUT', f'scans/{bid}.json', js({'schema': 1, 'work': bid, 'sources': [{'name': x['print'], 'license': 'Public Domain', 'url': src}], 'pages': {s: [P[k]] for s, k in zip(secs, L)}}), 'application/json; charset=utf-8')
    buf, idx = bytearray(), {}                                          # the text of a page is only a line that says so
    for s in secs:
        d = js({'schema': 1, 'work': bid.replace('-', '/', 1), 'sec': s, 'book': x['title'], 'kind': 'mishnah', 'text': {'version': x['print'] + ' (photos only)', 'license': 'Public Domain', 'source': src, 'segments': ['צילום בלבד. הטקסט בהכנה.']}, 'commentary': []}); idx[s] = [0, len(buf), len(d)]; buf += d
    name = time.strftime('%Y%m%d%H%M%S', time.gmtime()) + '-0.bin'; put(f'packs/{bid}/{name}', bytes(buf), 'application/octet-stream'); put(f'packs/{bid}/index.json', js({'v': 1, 'files': [name], 'secs': idx}))
    e = {'id': bid, 'title': x['title'], 'he': x['he'], 'cat': x['cat'], 'group': x['group'], 'order': 9300, 'type': 'mishnah', 'secs': secs, 'secWord': 'עמוד', 'secWordEn': 'Page', 'commentaries': 0, 'base_license': 'Public Domain', 'author': x['author'], 'photo': 1, 'generated': now}
    put(f'manifest/{bid}.json', js({'id': bid, 'family': 'photos', 'book': x['title'], 'catalog_entry': e, 'sections': len(secs), 'base': {'version': x['print'], 'license': 'Public Domain', 'source': src}, 'generated': now})); return e

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--work', required=True); ap.add_argument('--list-only', action='store_true', help='only write the list again (after "done" was set on a sefer)'); ap.add_argument('rank', nargs='*', type=int); a = ap.parse_args(); os.makedirs(a.work, exist_ok=True)
    A = json.load(open(LIST, encoding='utf-8'))['books']; keep = {x['id'] for x in A if not x.get('done')}; live = {b['id']: b for b in current() if b['id'] in keep}
    if a.list_only: put('catalog/zz-photos.json', js({'schema': 1, 'books': list(live.values())})); print('list:', len(live)); sys.exit()
    for x in A:
        if x.get('done') or (a.rank and x['rank'] not in a.rank): continue
        t = time.time(); live[x['id']] = book(x, a.work); put('catalog/zz-photos.json', js({'schema': 1, 'books': list(live.values())})); print(x['rank'], x['id'], len(live[x['id']]['secs']), 'pages', round(time.time() - t), 's', flush=True)
    print('done')
