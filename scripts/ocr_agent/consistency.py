# consistency.py <bookdir> [--min-freq 3] [--json out.json]
#   Book-level check for errors BOTH readers share (ocr/WORKFLOW.md section 4). Reads <bookdir>/pages/n*.txt and lists:
#   1. rare words (occur once) that are one confusable-letter swap away from a word that occurs >= min-freq times
#      (ד/ר, ב/כ, ה/ח/ת, ו/ז/י, ג/נ, ט/מ, ס/ם/פ, ן/ו); each hit = a snippet to check with the decider.
#   2. number sequences that break ascending order inside a line of an index (e.g. 3/8, 5/6 confusions).
#   Output: one line per hit "page | word | suspected | freq"; with --json also a machine-readable list.
import sys, os, re, glob, json, collections

CONF = [set('דר'), set('בכ'), set('החת'), set('וזי'), set('גנ'), set('טמ'), set('סםפ'), set('ןו'), set('38'), set('56')]
SW = {}
for g in CONF:
    for c in g: SW.setdefault(c, set()).update(g - {c})

def words(t): return re.findall(r'[א-ת׳״]+', t)

def main(d, minf=3, out=None):
    pages = {}
    for f in glob.glob(os.path.join(d, 'pages', 'n*.txt')):
        k = int(re.search(r'n(\d+)\.txt$', f).group(1)); pages[k] = open(f, encoding='utf-8').read()
    freq = collections.Counter(w for t in pages.values() for w in words(t))
    hits = []
    for k in sorted(pages):
        for w in set(words(pages[k])):
            if freq[w] != 1 or len(w) < 3: continue
            for i, c in enumerate(w):
                for r in SW.get(c, ()):
                    v = w[:i] + r + w[i + 1:]
                    if freq.get(v, 0) >= minf: hits.append({'page': k, 'word': w, 'suspect': v, 'freq': freq[v], 'kind': 'letter'})
        for li, line in enumerate(pages[k].split('\n')):
            nums = [int(x) for x in re.findall(r'\b\d{1,4}\b', line)]
            for a, b in zip(nums, nums[1:]):
                if b < a and len(nums) >= 3: hits.append({'page': k, 'line': li, 'word': f'{a} {b}', 'suspect': 'not ascending', 'freq': 0, 'kind': 'number'})
    for h in hits: print(f"n{h['page']} | {h['word']} | {h['suspect']} | {h['freq']}")
    print(len(hits), 'hits in', len(pages), 'pages')
    if out: json.dump(hits, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return hits

if __name__ == '__main__':
    a = sys.argv[1:]; minf, out = 3, None
    if '--min-freq' in a: i = a.index('--min-freq'); minf = int(a[i + 1]); del a[i:i + 2]
    if '--json' in a: i = a.index('--json'); out = a[i + 1]; del a[i:i + 2]
    main(a[0], minf, out)
