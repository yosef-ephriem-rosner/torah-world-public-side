#!/usr/bin/env python3
"""python3 scripts/offline/places.py <library folder> <out.csv>
The list for a person: places without vowels where a word MAY be a holy Name, but the letters alone do not say so. names.py leaves them as they are (docs/GOALS.md, holy names, 7).
Only addresses and the kind of doubt are written, never the word itself: sefer, chapter, "text" or the mefaresh, line, kind, how likely."""
import base64, collections, csv, glob, json, os, re, sys, zlib
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'divine_name')]
import names as N
c = lambda *x: ''.join(map(chr, x)); PRE = '[' + ''.join(sorted(N.PRE)) + ']{0,2}'
B, E = '(?<![\u05d0-\u05ea"\u05f4\'\u05f3])', '(?![\u05d0-\u05ea"\u05f4\'\u05f3])'
SHORT, ALM, ADN, TWO = c(N.ALEF, N.LAMED), N.ALMIGHTY, N.ADN, c(N.YOD, N.HE)
# words that after the short name make it the Name: "most high", "merciful", "gracious", "living", "jealous", "great", "world", "faithful" ...
AFTER = '|'.join(c(*w) for w in [(0x5e2, 0x5dc, 0x5d9, 0x5d5, 0x5df), (0x5e8, 0x5d7, 0x5d5, 0x5dd), (0x5d7, 0x5e0, 0x5d5, 0x5df), (0x5d7, 0x5d9), (0x5e7, 0x5e0, 0x5d0), (0x5e2, 0x5d5, 0x5dc, 0x5dd), (0x5de, 0x5dc, 0x5da), (0x5e0, 0x5d0, 0x5de, 0x5df), (0x5e0, 0x5e7, 0x5de, 0x5d5, 0x5ea), (0x5d0, 0x5d7, 0x5d3), (0x5d0, 0x5de, 0x5d5, 0x5e0, 0x5d4)])
KINDS = [('short name', 'likely', re.compile(B + PRE + SHORT + ' (?:' + AFTER + ')' + E)), ('short name, with the', 'likely', re.compile(B + '[' + c(0x5d5, 0x5d1, 0x5db, 0x5dc, 0x5de, 0x5e9) + ']?' + c(N.HE) + SHORT + E)),
         ('name with shin', 'possible', re.compile(B + PRE + ALM + E)), ('Adnus', 'possible', re.compile(B + PRE + ADN + E)), ('two letters', 'possible', re.compile(B + TWO + E))]        # with a letter before it, these are ordinary Aramaic and Hebrew words
QUICK = re.compile('|'.join([SHORT, ALM, ADN, TWO])); PTS = re.compile('[' + N.MARKS + ']'); TAGS = re.compile('<[^>]*>'); VOW = re.compile('[\u05b0-\u05bb\u05c7]')
def one(p):
    s = open(p, encoding='utf-8').read(); i, k, d = re.match(r'TWD\("([^"]+)","([^"]+)","(.*)"\)', s, re.S).groups(); D = json.loads(zlib.decompress(base64.b64decode(d), -15)); out = []
    def look(sec, who, line, t):
        if not QUICK.search(t): return
        t = TAGS.sub('', t)
        if len(VOW.findall(t)) * 4 > len(t): return                 # a line with vowels: names.py has decided it
        for kind, sure, rx in KINDS:
            n = sum(1 for m in rx.finditer(t))
            if n: out.append((i, sec, who, line, kind, sure, n))
    for sec, x in D.items():
        if k[0] == 't':
            for n, t in enumerate(x['s'], 1): look(sec, 'text', n, t)
        else:
            for who, l in x.items():
                for n, t in l: look(sec, who, n, t)
    return out
if __name__ == '__main__':
    fs = sorted(f for f in glob.glob(os.path.join(sys.argv[1], 'data', '*', '*.js')) if re.search(r'\.[tc]\d+\.js$', f)); rows = []
    with ProcessPoolExecutor() as ex:
        for r in ex.map(one, fs, chunksize=8): rows += r
    with open(sys.argv[2], 'w', newline='', encoding='utf-8') as f: w = csv.writer(f, lineterminator='\n'); w.writerow(['sefer', 'chapter', 'where', 'line', 'kind', 'how likely', 'times']); w.writerows(sorted(rows, key=lambda r: (r[5] != 'likely', r[4], r[0])))
    c1 = collections.Counter(); b = collections.defaultdict(set)
    for r in rows: c1[r[4], r[5]] += r[6]; b[r[4]].add(r[0])
    print(len(fs), 'files;', {f'{k} ({s})': [n, f'{len(b[k])} seforim'] for (k, s), n in c1.items()})
