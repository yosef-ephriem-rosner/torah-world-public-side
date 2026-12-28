#!/usr/bin/env python3
"""python3 scripts/offline/compare_live.py <library folder> [--seforim 10] [--each 3] [--seed 1]   Random chapters of random seforim: is every word the same as on the live site?"""
import argparse, base64, json, os, random, re, sys, time, urllib.parse, urllib.request, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import clean, en_name, rewrite, repair, undo, FIXES
SITE = 'https://torah-world.yosefrosner39.workers.dev'
ap = argparse.ArgumentParser(); ap.add_argument('dir'); ap.add_argument('--seforim', type=int, default=10); ap.add_argument('--each', type=int, default=3); ap.add_argument('--seed', type=int, default=1); a = ap.parse_args()
def live(path):
    for n in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(SITE + path, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
        except Exception: pass
        time.sleep(3 * n + 1)
    raise SystemExit('the site does not answer: ' + path)
def unpack(i, k): s = open(os.path.join(a.dir, 'data', i.split('-')[0], f'{i}.{k}.js'), encoding='utf-8').read(); return json.loads(zlib.decompress(base64.b64decode(s.split('","')[2][:-2]), -15))
def part(i, m, k, n): b = m[k + 'b']; j = next((x for x, e in enumerate(b) if n < e), None); return unpack(i, f'{k}{j}').get(m['secs'][n]) if j is not None else None
cat = json.loads(re.search(r'var TWC=(.*);\n', open(os.path.join(a.dir, 'app', 'catalog.js'), encoding='utf-8').read())[1]); R = random.Random(a.seed); by = {}
for b in cat: by.setdefault(b[3], []).append(b)
pick = [R.choice(by[c]) for c in by]; rest = [b for b in cat if b not in pick]; R.shuffle(rest); pick = (pick + rest)[:max(a.seforim, len(by))]; bad = 0
for b in pick:
    i = b[0]; s = open(os.path.join(a.dir, 'data', i.split('-')[0], i + '.m.js'), encoding='utf-8').read(); m = json.loads(s[s.index('{'):-1]); res = []
    for n in sorted(R.sample(range(len(m['secs'])), min(a.each, len(m['secs'])))):
        sec = m['secs'][n]; q = f'work={i}&sec={urllib.parse.quote(sec)}'; L = live('/api/section?' + q); t = part(i, m, 't', n)['s']; c = part(i, m, 'c', n) or {}
        T = {x['idx']: clean(x['he']) for x in L['segments']}; mine = {k + 1: x for k, x in enumerate(t) if x}; note = ''
        if T != mine and b[6] == 'd': alt = live('/api/altbase?' + q); T = {k + 1: clean(x) for k, x in enumerate(alt['segments']) if x} if alt else T; note = ' (text without Steinsaltz, as in the Haredi version)'
        P = {}
        for x in L['comments']: P.setdefault(en_name(x['who']), []).append([x['idx'], clean(x['he'])])
        out = sorted(set(P) - set(c)); same = T == mine and all(sorted(P.get(w, [])) == sorted(l) for w, l in c.items()); fixed = ''
        if not same:      # words that the builder corrects (full Names, and ordinary words changed by mistake)
            fx = FIXES.get(i, set()); cor = lambda x: repair(rewrite(undo(x)), fx) if fx else rewrite(undo(x)); same = {k: cor(x) for k, x in T.items()} == mine and all(sorted([[k, cor(x)] for k, x in P.get(w, [])]) == sorted(l) for w, l in c.items()); fixed = ' (after correcting words, see repairs.json)' if same else ''
        bad += not same
        res.append(f'{sec}: {"same" if same else "DIFFERENT"}{fixed}, {len(mine)} lines, {sum(map(len, c.values()))} comments{note}{"; left out: " + ", ".join(out) if out else ""}')
    print(i + '\n   ' + '\n   '.join(res), flush=True)
print('DIFFERENT: %d' % bad if bad else 'ALL THE SAME'); sys.exit(bool(bad))
