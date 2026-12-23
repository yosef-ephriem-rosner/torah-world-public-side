#!/usr/bin/env python3
"""Split a finished folder into ordinary zip files below a size limit; unzipping all of them in one place gives the whole folder: split_zip.py DIR OUTPREFIX [MB]"""
import os, sys, zipfile
D, P, MAX = sys.argv[1].rstrip('/'), sys.argv[2], float(sys.argv[3] if len(sys.argv) > 3 else 470) * 1e6
fs = sorted(os.path.join(r, f) for r, _, x in os.walk(D) for f in x); parts, size = [[]], 0
for f in fs:
    s = os.path.getsize(f) + 300
    if size + s > MAX: parts.append([]); size = 0
    parts[-1].append(f); size += s
for i, l in enumerate(parts, 1):
    n = f'{P}-part{i}of{len(parts)}.zip'
    with zipfile.ZipFile(n, 'w', zipfile.ZIP_STORED) as z:
        for f in l: z.write(f, os.path.relpath(f, os.path.dirname(D)))
    print(n, len(l), 'files', os.path.getsize(n) // 1000000, 'MB')
