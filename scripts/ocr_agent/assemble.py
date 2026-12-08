# assemble.py <bookdir> <slug> <archive_id> <repo> <sec,sec,...>
# needs pages/n<k>.txt and pages_meta.json {"<k>": {"quality":..,"passes":..,"print":..}}
import json, sys, os
d, slug, aid, repo, secs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5].split(',')
spec = json.load(open(f'{d}/spec.json')); meta = json.load(open(f'{d}/pages_meta.json'))
MAP = json.load(open(f'{d}/map.json')) if os.path.exists(f'{d}/map.json') else None
MODEL = os.environ.get('OCR_MODEL_LABEL', 'Claude Opus (high effort)')
def page(k):
    t = open(f'{d}/pages/n{k}.txt', encoding='utf-8').read().split('\n')
    return [l.strip() for l in t if l.strip()]
os.makedirs(f'{repo}/data/ocr_fixes/{slug}', exist_ok=True); os.makedirs(f'{repo}/data/ocr_train', exist_ok=True)
tr = f'{repo}/data/ocr_train/{slug}.jsonl'
for s in secs:
    seg, qs = [], []
    for k, part in spec[s]:
        L = page(k); m = meta[str(k)]
        n = L.count('|SPLIT|')
        if n > 1:
            # several sections start on this page: segment j = text after the j-th |SPLIT| (needs map.json)
            if MAP is None: sys.exit(f'{s}: page {k} has {n} |SPLIT| lines but no map.json')
            bnd = sorted(x['from'][1] for x in MAP['secs'] if x['from'][0] == k and x['from'][1] > 0)
            if len(bnd) != n: sys.exit(f'{s}: page {k} has {n} |SPLIT| lines, map.json has {len(bnd)} boundaries')
            me = next(x for x in MAP['secs'] if x['sec'] == s)
            j0 = bnd.index(me['from'][1]) + 1 if me['from'][0] == k and me['from'][1] > 0 else 0
            j1 = sum(1 for b in bnd if b <= me['to'][1]) if me['to'][0] == k else n
            segs, cur = [], []
            for x in L:
                if x == '|SPLIT|': segs.append(cur); cur = []
                else: cur.append(x)
            segs.append(cur)
            sel = [x for j in range(j0, j1 + 1) for x in segs[j]]
        elif n == 1:
            i = L.index('|SPLIT|')
            sel = L[:i] if part == 'pre' else L[i+1:] if part == 'post' else [x for x in L if x != '|SPLIT|']
        else:
            if part == 'post': sys.exit(f'{s}: page {k} needs |SPLIT|')
            sel = L
        seg += sel; qs += [m['quality']] * max(1, len(sel))
    q = round(sum(qs) / len(qs), 3); passes = min(meta[str(k)]['passes'] for k, _ in spec[s])
    json.dump({'segments': seg, 'quality': q, 'passes': passes, 'model': MODEL}, open(f'{repo}/data/ocr_fixes/{slug}/{s}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(s, len(seg), 'lines q', q, 'passes', passes)

# rebuild training file from every transcribed page
with open(tr, 'w', encoding='utf-8') as f:
    for k in sorted(meta, key=int):
        full = '\n'.join(x for x in page(int(k)) if x != '|SPLIT|')
        if full:
            m = meta[k]; f.write(json.dumps({'archive_id': aid, 'page': int(k), 'image_url': f'https://archive.org/download/{aid}/page/n{k}_w1500.jpg', 'text': full, 'quality': m['quality'], 'passes': m['passes'], 'print': m.get('print', 'square')}, ensure_ascii=False) + '\n')
