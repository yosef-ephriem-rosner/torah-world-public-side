"""Does the mechanical part of importer5 (Rabbi Yitzhak Grossman's shiurim) with no AI. Changes files in this checkout only:
never commits, pushes, deploys or uploads anything.
Usage: python3 scripts/replacement/importer5/run.py CACHE_DIR [--refresh] [--heads]
  CACHE_DIR  outside the repository; records already there are not asked for again
  --refresh  read the list of items and the feeds again (finds new shiurim)
  --heads    HEAD request on 30 sound files"""
import collections, glob, json, os, random, subprocess, sys, time, urllib.parse, urllib.request
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')); os.chdir(ROOT)
C = os.path.abspath(sys.argv[1]); os.makedirs(C, exist_ok=True)
def run(*a): subprocess.run(a, check=True)
if '--refresh' in sys.argv:
    for f in ('search.json', 'catalog.json', 'reading-responsa.xml', 'parashah-explorations.xml'):
        if os.path.exists(f'{C}/{f}'): os.replace(f'{C}/{f}', f'{C}/{f}.old')
if not os.path.exists(C + '/catalog.json'):      # first, so that a refusal shows before the long part; the site refuses Python's own name
    b = urllib.request.urlopen(urllib.request.Request('https://torah-world.yosefrosner39.workers.dev/api/catalog', headers={'User-Agent': 'tw-importer5'}), timeout=120).read(); json.loads(b)
    open(C + '/catalog.json', 'wb').write(b)
run(sys.executable, 'scripts/shiurim/fetch_yitzhak.py', C)
run(sys.executable, 'scripts/shiurim/build_yitzhak.py', C, C + '/catalog.json')
for f in ('public/yg.js', 'public/shiurim-dl.js', 'public/app.js', 'public/sw.js'): run('node', '--check', f)
x = json.load(open('public/yg/all.json'))
assert len(x) == len({(r[1], r[2]) for r in x}), 'a recording stands twice'
assert all(r[5].startswith('BY') for r in x), 'a license that is not Creative Commons'
for p in glob.glob('public/yg/*.json') + ['docs/shiurim/yitzhak_grossman.json']:
    assert '@' not in open(p).read(), 'an @ (mail address?) in ' + p
if '--heads' in sys.argv:
    bad = []
    for r in random.sample(x, min(30, len(x))):
        time.sleep(1.2)
        try: urllib.request.urlopen(urllib.request.Request(f'https://archive.org/download/{r[1]}/{urllib.parse.quote(r[2])}', method='HEAD'), timeout=60)
        except Exception as e:
            if getattr(e, 'code', 0) in (403, 429): sys.exit('blocked: %s' % e.code)
            bad.append((r[1], str(e)))
    print('sound files that did not answer:', bad or 'none')
# for a person: titles with no place that may still name one (new spelling of a parashah or masechta)
odd = collections.Counter(r[0].split(':')[0] for r in x if not r[8] and r[7] == 'other' and ':' in r[0])
print('title openings with no place, more than twice:', [k for k, n in odd.items() if n > 2])
subprocess.run(['git', 'status', '--short', 'public', 'docs/shiurim'])
