"""Lists the archive.org account of Rabbi Yitzhak Grossman (creator exactly "Yitzhak") and reads each item's record, one request a second.
Also reads his two podcast feeds, to prove that the account is his. The uploading account is a mail address: only a hash of it is written.
Usage: python3 fetch_yitzhak.py CACHE_DIR ; goes on where it stopped; stops on 403 or 429."""
import hashlib, json, os, sys, time, urllib.parse, urllib.request
D = sys.argv[1]; os.makedirs(D + '/meta', exist_ok=True)
def get(u):
    for k in range(3):
        time.sleep(1.1)
        try: return urllib.request.urlopen(u, timeout=60).read()
        except Exception as e:
            if getattr(e, 'code', 0) in (403, 429): sys.exit('blocked: %s' % e.code)
            time.sleep(10)
    return None
if not os.path.exists(D + '/search.json'):
    q = [('q', 'creator:"Yitzhak" AND mediatype:audio'), ('rows', 3000), ('output', 'json')] + [('fl[]', f) for f in ('identifier', 'title', 'date', 'licenseurl', 'description', 'creator')]
    open(D + '/search.json', 'wb').write(get('https://archive.org/advancedsearch.php?' + urllib.parse.urlencode(q)))
for f in ('reading-responsa', 'parashah-explorations'):
    if not os.path.exists(f'{D}/{f}.xml'): open(f'{D}/{f}.xml', 'wb').write(get('https://feeds.transistor.fm/' + f))
ids = [x['identifier'] for x in json.load(open(D + '/search.json'))['response']['docs'] if x.get('creator') == 'Yitzhak']
for i in ids:
    p = f'{D}/meta/{i}.json'
    if os.path.exists(p): continue
    b = get('https://archive.org/metadata/' + i); d = json.loads(b) if b else {}
    if 'metadata' not in d: print('no record:', i); continue
    m = d['metadata']; u = m.pop('uploader', '')
    keep = {k: m.get(k) for k in ('title', 'date', 'licenseurl', 'creator')}; keep['uploader_hash'] = hashlib.sha256(u.lower().encode()).hexdigest()[:12]
    json.dump({'m': keep, 'f': [{k: f.get(k) for k in ('name', 'format', 'size', 'length', 'source', 'md5', 'private')} for f in d['files']], 'dark': d.get('is_dark', False)}, open(p, 'w'))
print(len(ids), 'items listed')
