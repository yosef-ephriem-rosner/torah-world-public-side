# splitpos.py <bookdir> <djvu.xml> <imgdir> <k> [--write]
#   Finds where |SPLIT| belongs on transcribed page pages/n<k>.txt: for every section that starts on page k at djvu line
#   a > 0 (map.json "from"), it takes the position of djvu line a on the scan (word boxes; geometry is usable even when
#   the djvu TEXT is garbage), finds the printed row there (snippets.rows_from_ink) and the transcribed line aligned to
#   that row. Prints the line index and text; with --write inserts the |SPLIT| lines (existing ones are replaced).
import sys, os, re, json
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import snippets as SN  # noqa: E402

def djvu_line_box(xml, k, a):
    X = open(xml, encoding='utf-8', errors='replace').read()
    obj = re.findall(r'<OBJECT.*?</OBJECT>', X, re.S)[k]
    ln = re.findall(r'<LINE>(.*?)</LINE>', obj, re.S)[a]
    B = [tuple(map(int, m.groups())) for m in re.finditer(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)', ln)]
    w = int(re.search(r'<OBJECT[^>]*width="(\d+)"', obj).group(1))  # djvu page width (scan px)
    return min(b[0] for b in B), min(b[3] for b in B), max(b[2] for b in B), max(b[1] for b in B), w

def main(d, xml, imgdir, k, write=False):
    M = json.load(open(os.path.join(d, 'map.json')))
    starts = sorted(x['from'][1] for x in M['secs'] if x['from'][0] == k and x['from'][1] > 0)
    pf = os.path.join(d, 'pages', f'n{k}.txt')
    L = [l.strip() for l in open(pf, encoding='utf-8') if l.strip() and l.strip() != '|SPLIT|']
    if not starts: print(f'n{k}: no split'); return []
    rows, hs = SN.rows_from_ink(Image.open(os.path.join(imgdir, f'n{k}.jpg')).convert('L'))
    am = SN.align(rows, L)
    idx = []
    for a in starts:
        x0, y0, x1, y1, w = djvu_line_box(xml, k, a)
        f = Image.open(os.path.join(imgdir, f'n{k}.jpg')).size[0] / w  # image may be enlarged (run.py prep: 927 -> 3360 px)
        x0, y0, x1, y1 = x0 * f, y0 * f, x1 * f, y1 * f; cy = (y0 + y1) / 2; cx = (x0 + x1) / 2
        def dist(r):
            R = rows[r]; ry0 = min(b[1] for b in R); ry1 = max(b[3] for b in R); rx0 = min(b[0] for b in R); rx1 = max(b[2] for b in R)
            return (0 if ry0 <= cy <= ry1 else min(abs(cy - ry0), abs(cy - ry1))) + (0 if rx0 - 50 <= cx <= rx1 + 50 else 5000)
        r = min(range(len(rows)), key=dist)
        cand = [i for i, x in enumerate(am) if x == r]
        i = cand[0] if cand else min(range(len(L)), key=lambda i: abs(am[i] - r))
        idx.append(i); print(f'n{k}: djvu line {a} -> row {r} -> before text line {i}: {L[i][:70]}')
    if write:
        out = []
        for i, l in enumerate(L):
            if i in idx: out.append('|SPLIT|')
            out.append(l)
        open(pf, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    return idx

if __name__ == '__main__':
    a = sys.argv[1:]; w = '--write' in a; a = [x for x in a if x != '--write']
    main(a[0], a[1], a[2], int(a[3]), w)
