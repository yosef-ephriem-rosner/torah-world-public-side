# linecut.py: boxes of the printed lines of a one-column page when the NUMBER of lines is known (we have the finished text).
# The page's ink is added up row by row; the N-1 cuts between N lines are placed where there is least ink, with a soft wish for even spacing
# (dynamic programming). Much surer than finding lines blindly: old print often has lines that touch, which blind finding joins into one.
import numpy as np
from PIL import Image

def boxes(img, n, step=2):
    """-> [(x0,y0,x1,y1)] * n in image pixels and a 0..1 score per line (1 = clean white gap above and below), or None"""
    g = np.asarray(img.convert('L').resize((img.width // step, img.height // step)), float); bg = np.median(g); ink = g < bg - 60
    h, w = ink.shape; e = int(w * .03); ink[:, :e] = ink[:, -e:] = False; ink[ink.sum(1) > w * .75] = False
    cols = np.where(np.convolve(ink.sum(0), np.ones(9), 'same') > h * .03)[0]; rows = np.where(np.convolve(ink.sum(1), np.ones(5), 'same') > w * .02)[0]
    if n < 1 or not len(cols) or not len(rows): return None
    x0, x1, y0, y1 = cols[0], cols[-1], rows[0], rows[-1]; p = ink[y0:y1 + 1, x0:x1 + 1].sum(1).astype(float); H = len(p); pitch = H / n
    if n == 1: return [(int(x0 * step), int(y0 * step), int(x1 * step), int(y1 * step))], [1.0]
    p = p / (np.percentile(p, 90) + 1); lo, hi = max(3, int(pitch * .45)), int(pitch * 2.2) + 1
    best = np.full((n + 1, H + 1), 1e9); prev = np.zeros((n + 1, H + 1), int); best[0, 0] = 0; d = np.arange(lo, hi); pen = 1.2 * (np.log(d / pitch)) ** 2; cutc = np.append(p, 0.0)
    for k in range(1, n + 1):
        for y in range(lo, H + 1):
            if k == n and y != H: continue
            a = y - d; ok = a >= 0
            if not ok.any(): continue
            c = best[k - 1, a[ok]] + pen[ok]; i = int(c.argmin())
            if c[i] < 1e8: best[k, y] = c[i] + (cutc[y] * 2 if y < H else 0); prev[k, y] = a[ok][i]
    if best[n, H] > 1e8: return None
    cuts = [H]
    for k in range(n, 0, -1): cuts.append(int(prev[k, cuts[-1]]))
    cuts = cuts[::-1]; B, S = [], []
    for a, b in zip(cuts, cuts[1:]):
        band = ink[y0 + a:y0 + b, x0:x1 + 1]; xs = np.where(band.sum(0) > 0)[0]
        l, r = (xs[0], xs[-1]) if len(xs) else (0, x1 - x0); top = p[a] if a else 0; bot = p[b] if b < H else 0
        px, py = int(w * .012), 2   # a little air, so that no edge of a letter is cut
        B.append((int(max(0, x0 + l - px) * step), int(max(0, y0 + a - py) * step), int(min(w, x0 + r + 1 + px) * step), int(min(h, y0 + b + py) * step))); S.append(round(float(max(0, 1 - max(top, bot) * 1.5)), 2))
    return B, S
