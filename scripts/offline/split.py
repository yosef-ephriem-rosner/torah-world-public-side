#!/usr/bin/env python3
"""python3 scripts/offline/split.py <library.zip> <parts>   Several ZIP files that are extracted to the same place; the page says which one is missing."""
import hashlib, os, sys, zipfile
src, N = sys.argv[1], int(sys.argv[2]); z = zipfile.ZipFile(src)
top = z.namelist()[0].split('/')[0]
first = lambda i: 0 if i.filename.count('/') == 1 or i.filename.split('/')[1] in ('app', 'licenses') else 1  # the page itself is in part 1
L = sorted((i for i in z.infolist() if i.filename != top + '/app/parts.js'), key=first); total = sum(i.compress_size for i in L); got = 0; parts = [[] for _ in range(N)]
for i in L: parts[min(N - 1, got * N // total)].append(i); got += i.compress_size
for n, p in enumerate(parts, 1):
    out = src[:-4] + f'-{n}of{N}.zip'
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as o:
        for i in p: o.writestr(i, z.read(i), compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
        o.writestr(f'{top}/app/part{n}.js', '//\n')
        if n == 1: o.writestr(f'{top}/app/parts.js', f'var TWPARTS={N};\n')
    print(os.path.basename(out), len(p), 'files', round(os.path.getsize(out) / 1e6, 1), 'MB', hashlib.sha256(open(out, 'rb').read()).hexdigest())
