#!/usr/bin/env python3
"""Importer 4 without AI: leaflets "Omek HaPshat" of Machon Hilchata, by their written permission (docs/HANDOFF.md).
  python3 scripts/replacement/importer4/run.py --work DIR [numbers...]             download and build the leaflets that are not live yet; uploads nothing and leaves data/ as it was
  python3 scripts/replacement/importer4/run.py --work DIR [numbers...] --publish   the same, then add them to the live sefer (needs CLOUDFLARE_API_TOKEN)
The files come from the machon's shared Drive folder by their open links (data/gilyonos/hilchata.json holds ids and sizes); the machon's own site is not opened.
Needs pdftotext, pdftoppm, soffice, lxml, pillow. A person reads DIR/samples.txt before --publish.
--publish first takes the live sections back from R2, so that the new index holds all of them; it stops when one is missing."""
import argparse, json, os, re, shutil, subprocess, sys, time, urllib.request
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')); os.chdir(ROOT); sys.path.insert(0, 'scripts')
DATA, CAT = 'data/gilyonos/hilchata.json', 'data/catalog/zz-gilyonos-hilchata.json'
BID, WORK = 'halakhah-omek-hapshat', 'halakhah/omek-hapshat'
MAGIC = {'pdf': b'%PDF', 'docx': b'PK', 'doc': b'\xd0\xcf\x11\xe0'}


def download(rec, path, ext):
    """-> '' or what is wrong"""
    if os.path.exists(path) and (not rec['bytes'] or os.path.getsize(path) == rec['bytes']): return ''
    why = ''
    for wait in (0, 10, 30):
        time.sleep(wait or 1)
        try: b = urllib.request.urlopen(urllib.request.Request('https://drive.usercontent.google.com/download?export=download&confirm=t&id=' + rec['id'], headers={'User-Agent': 'Mozilla/5.0 (torah-world importer)'}), timeout=180).read()
        except Exception as e:
            why = f'{type(e).__name__} {getattr(e, "code", "")}'.strip()
            if getattr(e, 'code', 0) in (401, 403, 404): return why
            continue
        if not b.startswith(MAGIC[ext]) and not (ext == 'doc' and b[:5] in (b'{\\rtf', b'PK\x03\x04\x14')): return 'not a ' + ext + ' file (a web page came instead)'
        if rec['bytes'] and len(b) != rec['bytes']: why = f'{len(b)} bytes, expected {rec["bytes"]}'; continue
        open(path, 'wb').write(b); return ''
    return why


def live_sections(out):
    import upload_r2 as u
    base = f'{u.API}/accounts/{u.account()}/r2/buckets/torah-world-data/objects/packs/{BID}/'
    ix = json.loads(u.call('GET', base + 'index.json')[1]); files = [u.call('GET', base + f)[1] for f in ix['files']]; d = f'{out}/sections/{WORK}'; os.makedirs(d, exist_ok=True)
    for s, (f, a, n) in ix['secs'].items(): b = files[f][a:a + n]; json.loads(b); open(f'{d}/{s}.json', 'wb').write(b)
    return set(ix['secs'])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--work', required=True); ap.add_argument('--publish', action='store_true'); ap.add_argument('numbers', nargs='*', type=int); a = ap.parse_args()
    if a.publish and not os.environ.get('CLOUDFLARE_API_TOKEN'): sys.exit('CLOUDFLARE_API_TOKEN missing: nothing was done')
    src, out = os.path.join(a.work, 'files'), os.path.join(a.work, 'out'); os.makedirs(src, exist_ok=True); keep = {p: open(p, encoding='utf-8').read() for p in (DATA, CAT)}
    L = json.loads(keep[DATA]); by = {e['n']: e for e in L['leaflets']}; nums = a.numbers or [n for n, e in by.items() if not e.get('built')]; ready, bad = [], {}
    for n in nums:
        e = by[n]; w = []
        for kind in ('pdf', 'word'):
            if e[kind]: r = e[kind][0]; ext = r['name'].rpartition('.')[2].lower(); why = download(r, f'{src}/{n}.{ext}', ext); w += [f'{kind}: {why}'] if why else []
            elif kind == 'pdf': w.append('no PDF in the list')
        if w: bad[n] = '; '.join(w)
        else: ready.append(n)
    print(f'{len(nums)} to do, {len(ready)} downloaded, not downloaded: {bad or "none"}', flush=True)
    if not ready: sys.exit(1)
    done = False
    try:
        if a.publish:
            live = live_sections(out); lost = {str(n) for n, e in by.items() if e.get('built')} - live
            if lost: sys.exit(f'the live index lacks {sorted(lost)[:20]}: nothing was uploaded')
        else:
            for e in L['leaflets']: e.pop('built', None)                    # only the new ones, so that the old sections are not needed
            json.dump(L, open(DATA, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        r = subprocess.run([sys.executable, 'scripts/gilyonos/build_hilchata.py', '--work', src, '--out', out, *map(str, ready)], capture_output=True, text=True); print(r.stdout[-9000:], r.stderr[-1500:], flush=True)
        if r.returncode: sys.exit('the build stopped: nothing was uploaded')
        now = {e['n']: e for e in json.load(open(DATA, encoding='utf-8'))['leaflets']}; failed = [n for n in ready if not now[n].get('built')]
        with open(f'{a.work}/samples.txt', 'w', encoding='utf-8') as f:
            for n in ready:
                if n in failed: continue
                t = json.load(open(f'{out}/sections/{WORK}/{n}.json', encoding='utf-8'))['text']['segments']; e = now[n]
                f.write(f'===== {n}: {len(e["pictures"])} pages, {len(t)} paragraphs, pictures only: {e["pictures_only"]}, words not in the PDF: {e["words_not_in_pdf_percent"]}%\n' + '\n'.join(re.sub('<[^>]+>', '', x)[:300] for x in t[:5]) + '\n')
        print(f'built {len(ready) - len(failed)}, failed {failed or "none"}, pictures only {[n for n in ready if now[n].get("pictures_only")] or "none"}')
        if a.publish:
            if failed: sys.exit('one leaflet failed: nothing was uploaded; name the others by number')
            stage = f'{a.work}/stage'; shutil.rmtree(stage, ignore_errors=True)
            for d in ('sections', 'scans', 'manifest'): shutil.copytree(f'{out}/{d}', f'{stage}/{d}')
            for c in (['scripts/gilyonos/upload_img.py', out], ['scripts/upload_pack.py', stage], ['scripts/publish_catalog.py']): subprocess.run([sys.executable, *c], check=True)
            assert live | set(map(str, ready)) == live_sections(f'{a.work}/after'), 'the live index is not what it should be'
            done = True; print('live now:', len(live | set(map(str, ready))), 'leaflets. Still to run: the workflows "Build search index" and "License ledger"')
    finally:
        if not done:
            for p, s in keep.items(): open(p, 'w', encoding='utf-8').write(s)
    sys.exit(1 if bad or failed else 0)


if __name__ == '__main__': main()
