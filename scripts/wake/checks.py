#!/usr/bin/env python3
"""checks.py [search] [phone] [titles]: script checks, no AI. Prints a JSON list of faults as jobs ([] = all right).
Without names all run. A check that cannot run (site not reachable, no browser) says so on stderr and gives no job."""
import glob, hashlib, html, json, os, re, subprocess, sys, time, urllib.parse, urllib.request
ROOT = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip()
SITE = 'https://torah-world.yosefrosner39.workers.dev'
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
EXACT_MIN, VARIANT_MIN = float(os.environ.get('WAKE_EXACT_MIN', '0.85')), float(os.environ.get('WAKE_VARIANT_MIN', '0.55'))
job = lambda kind, key, text, level: {'id': f'check-{kind}-{hashlib.sha1(key.encode()).hexdigest()[:8]}', 'job': text, 'kind': 'fix', 'level': level}

def titles(root=ROOT):
    bad = []
    for f in sorted(glob.glob(os.path.join(root, 'data/catalog/*gilyonos*.json'))):
        def walk(x):
            if isinstance(x, dict):
                for k, v in x.items():
                    if k == 'secLabels' and isinstance(v, dict): bad.extend(f'{os.path.basename(f)}: {s}' for s, l in v.items() if not l.strip() or l.rstrip().endswith('·'))
                    else: walk(v)
            elif isinstance(x, list):
                for v in x: walk(v)
        walk(json.load(open(f, encoding='utf-8')))
    if not bad: return []
    return [job('titles', ' '.join(bad), 'These leaflets have no title in the list:\n' + '\n'.join(bad[:20]) + '\nTake each title from the printed page of the leaflet (never invent one) and put it in data/gilyonos/ and data/catalog/ in the same form as the neighbours. Right when python3 scripts/wake/checks.py titles prints [].', 'simple')]

def get(path):
    for attempt in (1, 2, 3):
        time.sleep(float(os.environ.get('WAKE_PAUSE', '1')) * attempt)
        try: return json.load(urllib.request.urlopen(urllib.request.Request(SITE + path, headers={'User-Agent': UA}), timeout=60))
        except OSError:
            if attempt == 3: raise

def plain(s):
    s = re.sub(r'<[^>]+>', ' ', html.unescape(s)).replace('\u05be', ' ')
    s = re.sub(r'[\u0591-\u05c7]', '', s)
    return ' '.join(re.sub(r'[^\u05d0-\u05ea ]', ' ', s).split())

def variant(p, k):
    w = p.split()
    for i, x in enumerate(w):                                   # drop a vav or yod inside a word
        m = re.search(r'(?<=.)[\u05d5\u05d9](?=.)', x)
        if m and k % 2 == 0: w[i] = x[:m.start()] + x[m.end():]; return ' '.join(w)
    i = max(range(len(w)), key=lambda n: len(w[n])); x = w[i]; j = len(x) // 2   # else one letter wrong
    w[i] = x[:j] + ('\u05de' if x[j] != '\u05de' else '\u05e0') + x[j + 1:]; return ' '.join(w)

def phrases(books):
    groups = [lambda b: b['cat'] == 'Tanakh' and b.get('group') in ('Torah', 'Prophets', 'Writings'),
              lambda b: b['cat'] == 'Mishnah' and b.get('group', '').startswith('Seder'),
              lambda b: b['cat'] == 'Talmud' and b.get('group', '').startswith('Seder'),
              lambda b: b.get('group') == 'Shulchan Arukh', lambda b: b.get('group') == 'Mishneh Torah',
              lambda b: b.get('group') == 'Midrash Rabbah']
    for g in groups:
        l = sorted((b for b in books if g(b)), key=lambda b: b['id'])
        for k in range(10): 
            if l: b = l[k * 7 % len(l)]; yield b['id'], b['secs'][(k * 13 + 2) % len(b['secs'])], 3 + k % 3

def search():
    ex, va, misses, n = [], [], [], 0
    for work, sec, size in phrases(get('/api/catalog')['books']):
        segs = get('/api/section?' + urllib.parse.urlencode({'work': work, 'sec': sec})).get('segments', [])
        words = next((w for w in (plain(s.get('he', '')).split() for s in segs) if len(w) >= size + 3), None)
        if not words: continue
        p = ' '.join(words[2:2 + size]); n += 1; odd = n % 3 == 0; q = variant(p, n // 3) if odd else p
        found = any(p in plain(r.get('he', '')) or (r.get('work'), str(r.get('sec'))) == (work, str(sec)) for r in get('/api/search?q=' + urllib.parse.quote(q)).get('text', []))
        (va if odd else ex).append(found)
        if not found: misses.append(f'{"changed" if odd else "exact"} "{q}" ({work} {sec})')
    if not ex or not va: raise RuntimeError('no phrases could be taken')
    e, v = sum(ex) / len(ex), sum(va) / len(va); print(f'search: exact {sum(ex)}/{len(ex)}, changed {sum(va)}/{len(va)}', file=sys.stderr)
    low = [name for name, x, m in (('exact', e, EXACT_MIN), ('changed', v, VARIANT_MIN)) if x < m]
    if not low: return []
    return [job('search', ' '.join(low) + time.strftime('%Y-%m'), f'The search misses too much. On the first page: {sum(ex)} of {len(ex)} exact phrases (needed {EXACT_MIN:.0%}), {sum(va)} of {len(va)} phrases written differently (needed {VARIANT_MIN:.0%}). Misses:\n' + '\n'.join(misses[:15]) + '\nFind the most frequent cause in worker/search.js or scripts/build_search_index.py and make the smallest repair. Do not change scripts/wake/.', 'repair')]

def phone():
    r = subprocess.run(['node', os.path.join(ROOT, 'scripts/wake/phone.js'), SITE], capture_output=True, text=True, timeout=600)
    if r.returncode: raise RuntimeError(r.stderr.strip()[-300:])
    faults = json.loads(r.stdout)
    if not faults: return []
    key = ' '.join(sorted({re.sub(r'\d+', '', f) for f in faults}))
    return [job('phone', key, 'A script opened the live site at 390 px and found:\n' + '\n'.join(faults[:20]) + '\nRepair in public/ the faults that hinder reading, at most three, and test them locally with Playwright. Name the others in the report.', 'repair')]

def run(names):
    out = []
    for n in names:
        try: out += {'search': search, 'phone': phone, 'titles': titles}[n]()
        except Exception as e: print(f'{n}: could not check: {type(e).__name__}: {e}', file=sys.stderr)
    return out
if __name__ == '__main__': print(json.dumps(run(sys.argv[1:] or ['titles', 'search', 'phone']), ensure_ascii=False, indent=1))
