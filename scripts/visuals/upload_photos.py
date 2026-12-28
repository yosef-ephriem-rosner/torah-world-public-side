#!/usr/bin/env python3
"""Photos of the visuals: public/visuals/img/*.jpg are the sources; the site is one Worker file and too small for them, so webp copies go to R2 (img/visuals-photos/<name>.webp,
served by the Worker's /img/ route) and the data points there. Writes only new keys; run again after new photos. Usage: upload_photos.py [--dry]"""
import glob, io, json, os, re, sys, hashlib, urllib.request, urllib.error
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'); A = 'https://api.cloudflare.com/client/v4'; H = {'Authorization': 'Bearer ' + os.environ.get('CLOUDFLARE_API_TOKEN', 'proxy')}
def call(m, u, d=None): return urllib.request.urlopen(urllib.request.Request(u, data=d, method=m, headers={**H, **({'Content-Type': 'image/webp'} if d else {})}), timeout=90).read()
dry = '--dry' in sys.argv; base = None if dry else f"{A}/accounts/{json.loads(call('GET', A + '/accounts'))['result'][0]['id']}/r2/buckets/torah-world-data/objects/"
tot = n = 0
for f in sorted(glob.glob(R + '/public/visuals/img/*.jpg')):
    name = os.path.basename(f)[:-4]; assert re.fullmatch(r'[0-9A-Za-z._-]{1,35}', name), name
    b = io.BytesIO(); Image.open(f).convert('RGB').save(b, 'WEBP', quality=82, method=6); b = b.getvalue(); tot += len(b); n += 1
    if not dry:
        r = json.loads(call('PUT', base + f'img/visuals-photos/{name}.webp', b)); assert r['result']['etag'] == hashlib.md5(b).hexdigest(), name
for f in glob.glob(R + '/public/visuals/*.json'):
    s = open(f, encoding='utf-8').read(); t = re.sub(r'/visuals/img/([\w.-]+)\.jpg', r'/img/visuals-photos/\1.webp', s)
    if t != s: open(f, 'w', encoding='utf-8').write(t)
print(n, 'photos,', tot // 1024, 'KB', '(nothing written to R2)' if dry else 'uploaded')
