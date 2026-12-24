#!/usr/bin/env python3
"""Upload the English layer as ONE pack per book instead of one file per section (17,212 requests -> about 1,300).

  CLOUDFLARE_API_TOKEN=... python3 scripts/pack_en.py <dir with en/<book>/<sec>.json> [--threads 4] [--only book,book]
R2 keys: enpacks/<book>/<hash>.bin (all sections one after another) and enpacks/<book>/index.json = {schema, file, secs: {"<sec>": [offset, length]}}.
The index is written after its bin, so a reader never sees an index without data. The Worker reads the pack first, then en/<book>/<sec>.json.
Every file passes the holy-name scan (scripts/divine_name) right before upload; one hit stops that book. Re-runs skip books already done (packed.json)."""
import argparse, hashlib, json, os, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, 'divine_name')]
import names, names_en, upload_r2 as U  # noqa: E402

def pack(d, book):
    blob, secs = bytearray(), {}
    for f in sorted(os.listdir(os.path.join(d, 'en', book))):
        if not f.endswith('.json'): continue
        raw = open(os.path.join(d, 'en', book, f), 'rb').read(); doc = json.loads(raw)
        for v in doc['versions']:
            for t in [v['title'], *v['seg'].values()]:
                if names_en.scan(t) or names.rewrite(t)[0] != t: raise ValueError(f'holy name found in {book} {f}')
        secs[f[:-5]] = [len(blob), len(raw)]; blob += raw
    return bytes(blob), secs

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('dir'); ap.add_argument('--threads', type=int, default=4); ap.add_argument('--only', default='')
    a = ap.parse_args(); base = f'{U.API}/accounts/{U.account()}/r2/buckets/torah-world-data/objects/'
    done_f = os.path.join(a.dir, 'packed.json'); done = json.load(open(done_f)) if os.path.exists(done_f) else {}
    books = [b for b in sorted(os.listdir(os.path.join(a.dir, 'en'))) if os.path.isdir(os.path.join(a.dir, 'en', b)) and (not a.only or b in a.only.split(','))]; bad = []
    def one(b):
        try:
            blob, secs = pack(a.dir, b); h = hashlib.sha256(blob).hexdigest()[:12]
            if done.get(b) == h: return
            U.call('PUT', base + urllib.parse.quote(f'enpacks/{b}/{h}.bin'), blob, 'application/octet-stream')
            U.call('PUT', base + urllib.parse.quote(f'enpacks/{b}/index.json'), json.dumps({'schema': 1, 'file': h + '.bin', 'secs': secs}, separators=(',', ':')).encode(), 'application/json')
            done[b] = h
        except Exception as e: bad.append((b, str(e)[:200]))
    with ThreadPoolExecutor(a.threads) as ex: list(ex.map(one, books))
    json.dump(done, open(done_f, 'w')); print(f'{len(done)} books packed, {len(bad)} failed', bad[:8]); sys.exit(1 if bad else 0)
if __name__ == '__main__': main()
