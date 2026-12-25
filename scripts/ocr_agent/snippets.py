# snippets.py <merged.txt> <page.jpg> <djvu.xml> <k> <outdir> [--rows 1] [--letter 30]
#   For every dispute ⟦A‖B⟧ in the merged page, crops the printed spot from the page image and writes
#   <outdir>/sheet<j>.jpg (numbered snippets, each <= 1030 px wide, sheet <= ~1.15 MP) and <outdir>/snippets.json
#   [{id, line, a, b, ctx, sheet, box}] for the decider.
# How the spot is found: printed rows and words are found by ink projection (column-aware: a gutter free of ink in
# most rows means two columns, right column read first; merged bands are split at the line pitch), the rows are aligned to the transcribed lines by
# word counts (dynamic programming), and the disputed word is located by its word index in the line (or its character
# offset when the counts differ). Each crop shows the row +-1 row, so an off-by-one alignment still shows the word.
# Fallback when ink rows are far too few: djvu.xml WORD boxes grouped into rows.
import sys, re, os, json, statistics as st
from PIL import Image, ImageDraw

D_RE = re.compile(r'⟦(.*?)‖(.*?)⟧')

def djvu_words(xml, k):
    X = open(xml, encoding='utf-8', errors='replace').read()
    obj = re.findall(r'<OBJECT.*?</OBJECT>', X, re.S)[k]
    pw = int(re.search(r'width="(\d+)"', obj).group(1)); ph = int(re.search(r'height="(\d+)"', obj).group(1))
    W = []
    for m in re.finditer(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)', obj):
        x0, y1, x1, y0 = map(int, m.groups()); W.append((x0, y0, x1, y1))
    return W, pw, ph

def rows_from_words(W, pw):
    if not W: return [], 50
    hs = st.median(b[3] - b[1] for b in W)
    xs = [0] * 100
    for b in W:
        for i in range(int(b[0] / pw * 100), int(b[2] / pw * 100) + 1): xs[min(i, 99)] += 1
    lo = min(b[0] for b in W) / pw * 100; hi = max(b[2] for b in W) / pw * 100
    mid = [i for i in range(int(lo + (hi - lo) * .3), int(lo + (hi - lo) * .7)) if xs[i] <= max(2, len(W) * 0.01)]
    cols = [W]
    if mid:
        gap = (mid[len(mid) // 2] + .5) * pw / 100
        R = [b for b in W if b[0] > gap]; L = [b for b in W if b[2] < gap]; S = [b for b in W if b[0] <= gap <= b[2]]
        top = [b for b in S if b[3] < min([x[1] for x in R + L] or [1e9]) + hs]  # full-width header rows
        cols = [top, R, L]
    out = []
    for C in cols:
        rs = []
        for b in sorted(C, key=lambda b: (b[1] + b[3]) / 2):
            c = (b[1] + b[3]) / 2
            if rs and abs(c - rs[-1]['c']) < hs * 0.6:
                rs[-1]['w'].append(b); rs[-1]['c'] = st.mean((x[1] + x[3]) / 2 for x in rs[-1]['w'])
            else: rs.append({'c': c, 'w': [b]})
        out += [sorted(r['w'], key=lambda b: -b[2]) for r in rs]  # right to left
    return out, hs

def rows_from_ink(img, s=2):
    g = img.convert('L'); w, h = g.size
    sm = g.resize((w // s, h // s)); W, H = sm.size; px = sm.load()
    B = [[1 if px[x, y] < 140 else 0 for x in range(W)] for y in range(H)]
    # black scan borders (solid dark columns/rows, e.g. Leket Yosher n30) are not ink: blank them
    for x in [x for x in range(W) if sum(B[y][x] for y in range(H)) > H * .5]:
        for y in range(H): B[y][x] = 0
    for y in [y for y in range(H) if sum(B[y]) > W * .5]: B[y] = [0] * W
    def bands(x0, x1, y0, y1):
        ink = [sum(B[y][x0:x1]) for y in range(y0, y1)]
        thr = max(1, (x1 - x0) * .003); out = []; y = 0
        while y < len(ink):
            if ink[y] > thr:
                a = y
                while y < len(ink) and ink[y] > thr: y += 1
                if y - a >= 3: out.append([a + y0, y + y0])
            y += 1
        # join tiny bands (dots, accents) to neighbours
        if not out: return []
        hts = sorted(b[1] - b[0] for b in out); pitch = hts[int(len(hts) * .75)]
        res = []
        for b in out:  # tiny bands (dots, accents, lamed tops) join the nearer neighbour
            if res and (b[1] - b[0] < pitch * .45 or res[-1][1] - res[-1][0] < pitch * .45) and b[0] - res[-1][1] < pitch * .4: res[-1][1] = b[1]
            else: res.append(b)
        hts = sorted(b[1] - b[0] for b in res); pitch = hts[len(hts) // 2]
        fin = []
        for a, b in res:  # split merged lines at projection minima
            n = round((b - a) / pitch)
            if n >= 2 and (b - a) > 1.7 * pitch:
                cuts = [a]
                for i in range(1, n):
                    c = a + (b - a) * i // n; win = range(max(a + 2, c - pitch // 3), min(b - 2, c + pitch // 3))
                    cuts.append(min(win, key=lambda y: ink[y - y0]) if len(win) else c)
                cuts.append(b); fin += [[cuts[i], cuts[i + 1]] for i in range(n)]
            else: fin.append([a, b])
        return fin
    # text area
    colink = [sum(B[y][x] for y in range(H)) for x in range(W)]
    xs = [x for x in range(W) if colink[x] > H * .01]; X0, X1 = (xs[0], xs[-1] + 1) if xs else (0, W)
    rows = bands(X0, X1, 0, H)
    # gutter: a middle x-range free of ink in most rows
    def free(x, a, b): return sum(B[y][x] for y in range(a, b)) == 0
    mid = range(X0 + (X1 - X0) * 3 // 10, X0 + (X1 - X0) * 7 // 10)
    out = []
    gut = None
    def both(x, a, b): return any(B[y][x0] for y in range(a, b) for x0 in range(X0, x - 10, 3)) and any(B[y][x1] for y in range(a, b) for x1 in range(x + 10, X1, 3))
    cnt = {x: sum(1 for a, b in rows if free(x, a, b) and both(x, a, b)) for x in mid[::4]}
    if cnt:
        bx = max(cnt, key=cnt.get)
        if cnt[bx] > len(rows) * .6: gut = bx
    if gut is None:
        out = [(X0, a, X1, b) for a, b in rows]
    else:
        two = [r for r in rows if free(gut, *r)]; ytop = two[0][0] if two else H
        head = [(X0, a, X1, b) for a, b in rows if b <= ytop]
        ybot = H
        R = bands(gut, X1, ytop, ybot); L = bands(X0, gut, ytop, ybot)
        out = head + [(gut, a, X1, b) for a, b in R] + [(X0, a, gut, b) for a, b in L]
    res = []
    for x0, a, x1, b in out:  # words: split the row at vertical gaps
        cols = [sum(B[y][x] for y in range(a, b)) for x in range(x0, x1)]
        hgt = b - a; gapmin = max(3, hgt * .22); ws = []; x = 0
        while x < len(cols):
            if cols[x]:
                st_ = x; gap = 0
                while x < len(cols) and (cols[x] or gap < gapmin):
                    gap = gap + 1 if not cols[x] else 0; x += 1
                ws.append((x0 + st_, a, x0 + x - gap, b))
            x += 1
        res.append([(p[0] * s, p[1] * s, p[2] * s, p[3] * s) for p in sorted(ws, key=lambda p: -p[2])])
    return [r for r in res if r], st.median([(b - a) * s for _, a, _, b in out])

def align(rows, tlines):
    """DP alignment of rows to text lines by word counts; returns row index per text line."""
    n, m = len(tlines), len(rows)
    tc = [len(l.split()) for l in tlines]; rc = [len(r) for r in rows]
    INF = 1e9; dp = [[INF] * (m + 1) for _ in range(n + 1)]; bk = {}
    dp[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if dp[i][j] >= INF: continue
            if i < n and j < m:
                c = dp[i][j] + abs(tc[i] - rc[j]) / max(tc[i], rc[j], 1)
                if c < dp[i + 1][j + 1]: dp[i + 1][j + 1] = c; bk[(i + 1, j + 1)] = (i, j)
            if j < m and dp[i][j] + 0.8 < dp[i][j + 1]: dp[i][j + 1] = dp[i][j] + 0.8; bk[(i, j + 1)] = (i, j)  # skip row
            if i < n and dp[i][j] + 0.8 < dp[i + 1][j]: dp[i + 1][j] = dp[i][j] + 0.8; bk[(i + 1, j)] = (i, j)  # line w/o row
    i, j, res = n, m, [None] * n
    while (i, j) in bk:
        pi, pj = bk[(i, j)]
        if pi == i - 1 and pj == j - 1: res[pi] = pj
        i, j = pi, pj
    last = 0  # fill unaligned lines with neighbour rows
    for i in range(n):
        if res[i] is None: res[i] = min(m - 1, last + 1) if i else 0
        last = res[i]
    return res

def disputes(merged):
    L = [l.rstrip('\n') for l in open(merged, encoding='utf-8') if l.strip()]
    out = []
    for li, l in enumerate(L):
        plain = D_RE.sub(lambda m: m.group(1) or m.group(2), l)
        for m in D_RE.finditer(l):
            pre = D_RE.sub(lambda x: x.group(1) or x.group(2), l[:m.start()])
            wi = len(pre.split()); nw = max(1, len((m.group(1) or m.group(2)).split()))
            out.append({'line': li, 'a': m.group(1), 'b': m.group(2), 'ctx': l, 'wi': wi, 'nw': nw,
                        'cf': len(pre) / max(1, len(plain)), 'cl': len(m.group(1) or m.group(2)) / max(1, len(plain))})
    return L, out

def main(merged, img_p, xml, k, outdir, nrows=1, letter=30):
    os.makedirs(outdir, exist_ok=True)
    img = Image.open(img_p).convert('L')
    L, DS = disputes(merged)
    tlines = [D_RE.sub(lambda m: m.group(1) or m.group(2), l) for l in L]
    rows, hs = rows_from_ink(img)  # primary: own ink analysis (djvu word boxes proved unreliable on Leket Yosher)
    if len(rows) < len(tlines) * 0.6 and xml and os.path.exists(xml):
        W, pw, ph = djvu_words(xml, k)
        rows, hs = rows_from_words(W, pw)
        sx, sy = img.size[0] / pw, img.size[1] / ph
        rows = [[(b[0] * sx, b[1] * sy, b[2] * sx, b[3] * sy) for b in r] for r in rows]; hs *= sy
    amap = align(rows, tlines)
    scale = min(2.5, max(0.5, letter / (hs * 0.6)))  # row height ~ letter height / 0.6
    crops = []
    for n, d in enumerate(DS):
        r = amap[d['line']]; row = rows[r]
        rx0 = min(b[0] for b in row); rx1 = max(b[2] for b in row)
        if len(row) == len(tlines[d['line']].split()) and d['wi'] < len(row):
            ws = row[d['wi']:d['wi'] + d['nw']]; cx0 = min(b[0] for b in ws); cx1 = max(b[2] for b in ws)
        else:  # RTL: character offset from the right edge
            cx1 = rx1 - (rx1 - rx0) * d['cf']; cx0 = cx1 - (rx1 - rx0) * max(d['cl'], .03)
        half = 960 / scale / 2; c = (cx0 + cx1) / 2
        x0 = max(0, min(c - half, rx1 - 2 * half)) if rx1 - rx0 > 2 * half else rx0 - 20
        x1 = min(img.size[0], x0 + 2 * half) if rx1 - rx0 > 2 * half else rx1 + 20
        lo = max(0, r - nrows); hi = min(len(rows) - 1, r + nrows)
        y0 = min(b[1] for b in rows[lo]) - hs * .3; y1 = max(b[3] for b in rows[hi]) + hs * .3
        L, T = int(max(0, x0)), int(max(0, y0)); cr = img.crop((min(L, img.size[0] - 2), min(T, img.size[1] - 2), max(L + 2, int(x1)), max(T + 2, int(min(img.size[1], y1)))))
        cr = cr.resize((max(1, int(cr.size[0] * scale)), max(1, int(cr.size[1] * scale))))
        # underline mark below the estimated word position on the middle row
        dr = ImageDraw.Draw(cr); my = (max(b[3] for b in row) + hs * .15 - max(0, y0)) * scale
        dr.line([((cx0 - x0) * scale, my), ((cx1 - x0) * scale, my)], fill=150, width=3)
        d.update({'id': n + 1, 'row': r, 'box': [int(x0), int(y0), int(x1), int(y1)]}); crops.append(cr)
    sheets, groups, cur = [], [], []  # sheets <= ~1.15 MP and long edge <= 1568 px, so the model sees them unscaled
    for i, c in enumerate(crops):
        if cur and sum(crops[x].size[1] + 12 for x in cur) + c.size[1] + 12 > 1150: groups.append(cur); cur = []
        cur.append(i)
    if cur: groups.append(cur)
    for g in groups:
        j = g[0]; grp = [crops[x] for x in g]; Wd = max(c.size[0] for c in grp) + 70; Ht = sum(c.size[1] + 12 for c in grp)
        sh = Image.new('L', (Wd, Ht), 255); dr = ImageDraw.Draw(sh); y = 0
        for i, c in enumerate(grp):
            sh.paste(c, (70, y)); dr.text((8, y + c.size[1] // 2 - 6), f'#{j + i + 1}', fill=0); dr.line([(0, y + c.size[1] + 6), (Wd, y + c.size[1] + 6)], fill=0, width=2)
            y += c.size[1] + 12
        name = f'sheet{len(sheets) + 1}.jpg'; sh.save(os.path.join(outdir, name), quality=88); sheets.append(name)
        for x in g: DS[x]['sheet'] = name
    for d in DS:
        for x in ('wi', 'nw', 'cf', 'cl'): d.pop(x)
    json.dump({'page': k, 'rows': len(rows), 'lines': len(tlines), 'scale': round(scale, 2), 'snippets': DS},
              open(os.path.join(outdir, 'snippets.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'n{k}: {len(DS)} snippets on {len(sheets)} sheets; rows {len(rows)} / lines {len(tlines)}; scale {scale:.2f}')
    return DS

if __name__ == '__main__':
    a = sys.argv[1:]
    opt = {'--rows': 1, '--letter': 30}
    for o in list(opt):
        if o in a: i = a.index(o); opt[o] = int(a[i + 1]); del a[i:i + 2]
    main(a[0], a[1], a[2], int(a[3]), a[4], opt['--rows'], opt['--letter'])
