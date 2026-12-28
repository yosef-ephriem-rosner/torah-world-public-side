#!/usr/bin/env python3
"""python3 scripts/offline/pack.py <library folder>   Puts the newest reader files (scripts/offline/reader) into a built library, looks again for a full holy Name in them, and writes <folder>.zip. The texts are not touched."""
import base64, hashlib, os, re, shutil, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as b
o = sys.argv[1].rstrip('/'); A = os.path.join(b.HERE, 'reader'); F = os.path.join(b.ROOT, 'public', 'fonts'); b64 = lambda f: 'data:font/woff2;base64,' + base64.b64encode(open(os.path.join(F, f), 'rb').read()).decode()
for f in ('app.js', 'inflate.js', 'about.js', 'addons.js'): shutil.copy(os.path.join(A, f), os.path.join(o, 'app', f))
for f in ('index.html', 'READ-ME.txt'): shutil.copy(os.path.join(A, f), o)
open(os.path.join(o, 'app', 'style.css'), 'w', encoding='utf-8', newline='\n').write(re.sub(r'url\(([\w-]+\.woff2)\)', lambda m: f'url({b64(m[1])})', open(os.path.join(A, 'style.css'), encoding='utf-8').read()))
bad = [x for d in (o, os.path.join(o, 'app')) for f in os.listdir(d) if f.endswith(('.js', '.html', '.txt', '.css')) for x in b.check_file(os.path.join(d, f))]
if bad: sys.exit(f'STOP, full Name in {len(bad)} files: ' + ', '.join(os.path.basename(x[0]) for x in bad))
n = 0
with zipfile.ZipFile(o + '.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as Z:
    for d, _, fs in os.walk(o):
        for f in sorted(fs): p = os.path.join(d, f); Z.write(p, os.path.join(os.path.basename(o), os.path.relpath(p, o))); n += 1
print(os.path.basename(o) + '.zip', n, 'files', round(os.path.getsize(o + '.zip') / 1e6, 1), 'MB', hashlib.sha256(open(o + '.zip', 'rb').read()).hexdigest())
