#!/usr/bin/env python3
"""Mechanical pipeline for the leaflets "Omek HaPshat" (Machon Hilchata). No AI. Uploads nothing unless the command is `upload` or `publish` AND --yes is given.

  run.py todo                        numbers not built yet, and the files each one needs
  run.py fetch   --files DIR N...    download from the shared Drive folder with the Drive API (needs GOOGLE_API_KEY; NOT TESTED)
  run.py restore --out OUT           read the already live sections back from R2 into OUT (reads only); needed before build in a new machine
  run.py build   --files DIR --out OUT N...   calls scripts/gilyonos/build_hilchata.py (changes data/ in the repo, uploads nothing)
  run.py check   --out OUT           counts only: holy names that would still be rewritten, mail addresses, missing sections (fails on a mail address in the repository files)
  run.py simanim --out OUT           OUT/hilchata-simanim.json: siman -> leaflets that cite it
  run.py upload  --out OUT [--yes]   pictures, then section packs (index last), at most 3 requests a second
  run.py publish [--yes]             publish_catalog.py, and stops with an error if any book disappeared from /api/catalog
  files: DIR/<number>.doc|.docx and DIR/<number>.pdf"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, threading, time, urllib.parse, urllib.request
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'scripts'), os.path.join(ROOT, 'scripts', 'divine_name')]
BID, WORK, SITE = 'halakhah-omek-hapshat', 'halakhah/omek-hapshat', 'https://torah-world.yosefrosner39.workers.dev'
TOO_BIG = {171, 182, 407}      # Word or PDF over 10 MB: left out by decision (a direct download could take them)
DATA = os.path.join(ROOT, 'data', 'gilyonos', 'hilchata.json')
leaflets = lambda: json.load(open(DATA))['leaflets']
todo = lambda: [e for e in leaflets() if not e.get('built') and e['n'] not in TOO_BIG and e['pdf']]

def names_of(e):
    """(drive id, local file name) for one leaflet"""
    out = []
    if e['word']: out.append((e['word'][0]['id'], f"{e['n']}.{e['word'][0]['name'].rsplit('.', 1)[1].lower()}"))
    out.append((e['pdf'][0]['id'], f"{e['n']}.pdf"))
    return out

def r2():
    os.environ.setdefault('CLOUDFLARE_API_TOKEN', 'dummy')
    import upload_r2 as u
    u.TOKEN = u.TOKEN or 'dummy'
    call, gate, last = u.call, threading.Lock(), [0.0]
    def slow(*a, **k):
        with gate: time.sleep(max(0, last[0] + .34 - time.monotonic())); last[0] = time.monotonic()
        return call(*a, **k)
    u.call = slow
    return u, f'{u.API}/accounts/{u.account()}/r2/buckets/torah-world-data/objects/'

def fetch(a):
    key = os.environ.get('GOOGLE_API_KEY') or sys.exit('GOOGLE_API_KEY missing; or download the folder by hand and name the files <number>.doc/.pdf')
    by = {e['n']: e for e in leaflets()}; os.makedirs(a.files, exist_ok=True)
    for n in a.numbers:
        if n in TOO_BIG: print(n, 'left out (over 10 MB)'); continue
        for fid, name in names_of(by[n]):
            p = os.path.join(a.files, name)
            if os.path.exists(p): continue
            with urllib.request.urlopen(f'https://www.googleapis.com/drive/v3/files/{fid}?alt=media&key={key}', timeout=120) as r, open(p + '.part', 'wb') as f: shutil.copyfileobj(r, f)
            os.replace(p + '.part', p); time.sleep(1)

def restore(a):
    u, base = r2(); get = lambda k: u.call('GET', base + urllib.parse.quote(k, safe='/'))[1]
    idx = json.loads(get(f'packs/{BID}/index.json')); packs = [get(f'packs/{BID}/{f}') for f in idx['files']]
    d = os.path.join(a.out, 'sections', WORK); os.makedirs(d, exist_ok=True)
    for sec, (i, off, size) in idx['secs'].items(): open(os.path.join(d, sec + '.json'), 'wb').write(packs[i][off:off + size])
    print(len(idx['secs']), 'sections restored')

def build(a):
    missing = [name for n in a.numbers for _, name in names_of({e['n']: e for e in leaflets()}[n]) if not os.path.exists(os.path.join(a.files, name))]
    if missing: sys.exit(f'files missing: {missing[:10]}')
    subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'gilyonos', 'build_hilchata.py'), '--work', a.files, '--out', a.out, *map(str, a.numbers)], check=True)

def check(a):
    import names
    built = [str(e['n']) for e in leaflets() if e.get('built')]; d = os.path.join(a.out, 'sections', WORK)
    gone = [s for s in built if not os.path.exists(os.path.join(d, s + '.json'))]
    count, pat = names.NEW(), re.compile(r'[\w.+-]+@[\w-]+\.\w+')
    mail = {'repository files': 0, 'leaflet text (part of the printed leaflet)': 0}
    repo = [DATA, os.path.join(ROOT, 'data', 'catalog', 'zz-gilyonos-hilchata.json')]
    for p in [os.path.join(d, s + '.json') for s in built if s not in gone] + repo:
        t = open(p).read(); names.walk(json.loads(t), count)
        mail['repository files' if p in repo else 'leaflet text (part of the printed leaflet)'] += len(pat.findall(t))
    print('built', len(built), '| sections missing', len(gone), '| holy names still to rewrite (counts)', dict(count), '| mail addresses', mail)
    sys.exit(1 if gone or mail['repository files'] or any(count.values()) else 0)

def simanim(a):
    out = {}
    for e in leaflets():
        for place, k in (e.get('shulchan_aruch_cited') or {}).items(): out.setdefault(place, {})[str(e['n'])] = k
    p = os.path.join(a.out, 'hilchata-simanim.json'); os.makedirs(a.out, exist_ok=True)
    json.dump({'note': 'Shulchan Aruch places each leaflet itself cites ("cites this siman"); part given only where the leaflet names it.', 'places': out}, open(p, 'w'), ensure_ascii=False, indent=0)
    print(len(out), 'places ->', p)

def upload(a):
    built = [str(e['n']) for e in leaflets() if e.get('built')]
    gone = [s for s in built if not os.path.exists(os.path.join(a.out, 'sections', WORK, s + '.json'))]
    if gone: sys.exit(f'{len(gone)} sections missing in OUT: run restore first (the pack index replaces the whole book)')
    if not a.yes: return print('dry run:', len(built), 'sections would be packed, pictures in', os.path.join(a.out, 'img'), '(add --yes)')
    env = {**os.environ, 'CLOUDFLARE_API_TOKEN': os.environ.get('CLOUDFLARE_API_TOKEN', 'dummy')}
    subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'gilyonos', 'upload_img.py'), a.out], check=True, env=env)
    r2()      # throttles upload_r2.call before upload_pack imports it
    import upload_r2 as u
    os.environ.setdefault('CLOUDFLARE_API_TOKEN', 'dummy')
    with tempfile.TemporaryDirectory() as t:
        for d in ('sections', 'scans', 'manifest'): shutil.copytree(os.path.join(a.out, d), os.path.join(t, d))
        import upload_pack
        upload_pack.call = u.call
        sys.argv = ['upload_pack', t, '--threads', '1']; upload_pack.main()

def publish(a):
    if not a.yes: return print('dry run: would run scripts/publish_catalog.py (add --yes)')
    books = lambda: {b['id']: b for b in json.load(urllib.request.urlopen(urllib.request.Request(SITE + '/api/catalog', headers={'User-Agent': 'torah-world-importer'}), timeout=120))['books']}
    before = books()
    if len(json.load(open(os.path.join(ROOT, 'data', 'catalog', 'zz-gilyonos-hilchata.json')))['books'][0]['secs']) < len(before.get(BID, {}).get('secs', [])): sys.exit('this checkout lists fewer leaflets than are live: update it first')
    subprocess.run([sys.executable, 'scripts/publish_catalog.py'], cwd=ROOT, check=True); time.sleep(5); after = books()
    gone = sorted(set(before) - set(after)); print('books', len(before), len(after), 'gone', gone, 'leaflets', len(after[BID]['secs']))
    if gone: sys.exit(1)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('command', choices=['todo', 'fetch', 'restore', 'build', 'check', 'simanim', 'upload', 'publish']); ap.add_argument('numbers', nargs='*', type=int)
    ap.add_argument('--files'); ap.add_argument('--out'); ap.add_argument('--yes', action='store_true'); a = ap.parse_args()
    for need, cmds in (('files', ('fetch', 'build')), ('out', ('restore', 'build', 'check', 'simanim', 'upload'))):
        if a.command in cmds and not getattr(a, need): ap.error(f'--{need} is needed')
    if a.files: a.files = os.path.abspath(a.files)
    if a.out: a.out = os.path.abspath(a.out)
    if a.command == 'todo':
        T = todo(); print(len(T), 'to build:', *sorted((e['n'] for e in T), reverse=True))
        for e in sorted(T, key=lambda e: -e['n']): print(e['n'], *(f'{name}={fid}' for fid, name in names_of(e)))
    else: globals()[a.command](a)

if __name__ == '__main__': main()
