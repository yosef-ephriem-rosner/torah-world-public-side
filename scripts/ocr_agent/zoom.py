# zoom.py <img> <out> y0 y1 [x0 x1]  (fractions) -> crop resized to 2000 wide
import sys
from PIL import Image
im = Image.open(sys.argv[1]); w, h = im.size; a = list(map(float, sys.argv[3:]))
x0, x1 = (a[2], a[3]) if len(a) > 2 else (0.05, 0.97)
c = im.crop((int(w*x0), int(h*a[0]), int(w*x1), int(h*a[1]))); c.resize((2000, int(2000*c.size[1]/c.size[0]))).save(sys.argv[2])
