# lines.py <img> [out_prefix i,j,...] : finds printed text lines by horizontal ink projection.
#   without indexes: prints the number of lines and their y ranges.
#   with indexes:    saves one crop per listed line (0-based, header = line 0) as <out_prefix>_<i>.jpg, 2000 px wide,
#                    plus a little context above/below. Use it to check a disputed word on line i.
import sys
from PIL import Image
im = Image.open(sys.argv[1]); g = im.convert('L'); w, h = g.size
s = 4 if w > 1500 else 1
sm = g.resize((w // s, h // s)); W, H = sm.size; px = sm.load()
x0, x1 = int(W * 0.04), int(W * 0.96)
ink = [sum(1 for x in range(x0, x1) if px[x, y] < 120) for y in range(H)]
thr = max(2, int((x1 - x0) * 0.004))
bands, y = [], 0
while y < H:
    if ink[y] > thr:
        a = y
        while y < H and ink[y] > thr: y += 1
        if y - a >= max(2, H // 400): bands.append([a, y])
    y += 1
merged = []
for b in bands:  # join bands split by a small gap (diacritics, dots)
    if merged and b[0] - merged[-1][1] <= max(1, H // 900): merged[-1][1] = b[1]
    else: merged.append(b)
lines = [(a * s, b * s) for a, b in merged]
if len(sys.argv) < 4:
    print(len(lines), 'lines'); [print(i, a, b) for i, (a, b) in enumerate(lines)]
else:
    for i in map(int, sys.argv[3].split(',')):
        a, b = lines[i]; pad = (b - a) // 2
        c = im.crop((0, max(0, a - pad), w, min(h, b + pad)))
        c = c.resize((2000, int(2000 * c.size[1] / c.size[0])))
        c.save(f'{sys.argv[2]}_{i}.jpg', quality=90)
