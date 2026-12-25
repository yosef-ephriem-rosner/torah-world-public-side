#!/usr/bin/env python3
"""Links for OCR'd seforim, both directions: pasuk references printed in the text (checked against the verse), pieces taken from the Yalkut Shimoni, and references in the notes to Devarim Rabbah.
  links.py <import out dir> --cache <dir> --work <dir> [--publish]
Without --publish it only counts. Publishing writes linkpacks/<this sefer>/links.* anew and MERGES into linkpacks/<target>/linksin.* (read first; a failed read stops the run, so no link of another sefer can be lost)."""
import argparse, collections, datetime, glob, json, os, re, sys, urllib.error, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'links'), os.path.join(HERE, '..', 'scans'), os.path.join(HERE, '..')]
import cites, live  # noqa: E402
from books import num  # noqa: E402
BASE = 'https://api.cloudflare.com/client/v4/accounts/a0f797077a0c7924e2be43c9d174ecb1/r2/buckets/torah-world-data/objects/'
def r2get(key):
    for i in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(BASE + key, headers={'Authorization': 'Bearer ' + os.environ.get('CLOUDFLARE_API_TOKEN', 'dummy')}), timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if i == 4: raise
        except OSError:
            if i == 4: raise
def pack_docs(book, kind):
    ix = r2get(f'linkpacks/{book}/{kind}.index.json')
    if ix is None: return {}
    ix = json.loads(ix); F = [r2get(f'linkpacks/{book}/{f}') for f in ix['files']]; assert all(f is not None for f in F), book
    return {s: json.loads(F[fi][a:a + n]) for s, (fi, a, n) in ix['secs'].items()}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--cache', required=True); ap.add_argument('--work', required=True); ap.add_argument('--publish', action='store_true'); a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True); now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'); cat = {b['id']: b for b in json.loads(live.fetch('/api/catalog'))['books']}
    T = {}
    for (w, s), d in live.sections([(b, s) for b in sorted(set(cites.B.values())) for s in cat[b]['secs']], a.cache).items():
        V = [''] * max(x['idx'] for x in d['segments'])
        for x in d['segments']: V[x['idx'] - 1] = x['he']
        T[(w, s)] = V
    mine = [os.path.basename(p)[:-5] for p in glob.glob(os.path.join(a.out, 'manifest', '*.json'))]; books = {b['id']: b for f in glob.glob(os.path.join(a.out, 'catalog', '*.json')) for b in json.load(open(f, encoding='utf-8'))['books'] if b['id'] in mine}
    fwd = {b: collections.defaultdict(list) for b in books}; stat = collections.Counter(); YAL = 'midrash-yalkut-shimoni-on-torah'
    def add(b, s, fr, to, typ, conf, note):
        L = fwd[b][s]
        if any(l['from']['idx'] == fr['idx'] and l['to'] == to for l in L): return
        L.append({'from': fr, 'to': to, 'type': typ, 'source': 'string-match', 'confidence': conf, 'note': note, 'review': 'unreviewed'}); stat[to['work']] += 1
    for b, bk in books.items():
        D = {s: json.load(open(os.path.join(a.out, 'sections', *b.split('-', 1), s + '.json'), encoding='utf-8')) for s in bk['secs']}; st = (None, None, None); rem = {}
        for s in bk['secs']:
            for i, x in enumerate(D[s]['text']['segments'], 1):
                G, _, st = cites.find(x, st, T)
                for g in G: add(b, s, {'idx': i, 'ws': g['ws'], 'we': g['we']}, {'work': g['work'], 'sec': g['sec'], 'idx': g['idx']}, 'quotation', min(0.97, 0.7 + 0.05 * g['words']), f"printed reference ({g['cite']}); {g['words']} words agree")
                m = re.match(r'(?:\(\S{1,3}\) )*\((?:ילקוט )?[^()]{0,14}רמז ([א-ת״׳]+)\)', x)
                if m and str(num(re.sub('[״׳]', '', m[1]))) in cat[YAL]['secs']: rem[(s, i)] = str(num(re.sub('[״׳]', '', m[1])))
            for c in D[s].get('commentary') or []:
                for i, N in c['seg'].items():
                    for n in N:
                        for m in re.finditer(r'(?:דב״ר|דברים רבה)(?: שם)? פ(?:רשה )?[״׳]?([א-ת]{1,2})׳? אות ([א-ת״׳]+)', n):
                            p, o = num(m[1]), num(re.sub('[״׳]', '', m[2]))
                            if str(p) in cat['midrash-devarim-rabbah']['secs']: rem[(s, int(i), p, o)] = None
        Y = live.sections(sorted({(YAL, r) for r in rem.values() if r}), a.cache); DR = live.sections([('midrash-devarim-rabbah', str(i)) for i in range(1, 12)], a.cache)
        for k, r in rem.items():
            if r:                                                    # the piece itself is looked up in that siman: the segment that shares most words with it
                W = {cites.bare(w) for x in D[k[0]]['text']['segments'] for w in live.strip(x).split()} - {''}; best = max(Y[(YAL, r)]['segments'], key=lambda x: len(W & {cites.bare(w) for w in live.strip(x['he']).split()})); n = len(W & {cites.bare(w) for w in live.strip(best['he']).split()}); share = n / max(1, len(W))
                if share >= .4: add(b, k[0], {'idx': k[1]}, {'work': YAL, 'sec': r, 'idx': best['idx']}, 'parallel', round(min(.97, .6 + share * .4), 2), f'taken from Yalkut Shimoni {r}; {round(share * 100)}% of the words agree')
                else: stat['yalkut left out'] += 1
            else:
                if k[3] <= len(DR[('midrash-devarim-rabbah', str(k[2]))]['segments']): add(b, k[0], {'idx': k[1]}, {'work': 'midrash-devarim-rabbah', 'sec': str(k[2]), 'idx': k[3]}, 'parallel', .85, 'reference in the printed notes')
    inv = collections.defaultdict(lambda: collections.defaultdict(list))
    for b in fwd:
        for s, L in fwd[b].items():
            for l in L: inv[l['to']['work']][l['to']['sec']].append({**l, 'from': {'work': b, 'sec': s, **l['from']}})
    print('links:', sum(stat.values()), dict(stat.most_common())); json.dump(fwd, open(os.path.join(a.work, 'links.json'), 'w'), ensure_ascii=False, indent=0)
    if not a.publish: return
    from pack_links import pack
    def write(kind, book, docs):
        root = os.path.join(a.work, 'pack')
        for s, d in docs.items(): fn = os.path.join(root, kind, book, s + '.json'); os.makedirs(os.path.dirname(fn), exist_ok=True); json.dump(d, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        assert pack({book: list(docs)}, root, root, kinds=(kind,)), book
    for b in fwd: write('links', b, {s: {'schema': 1, 'work': b, 'sec': s, 'generated': now, 'links': sorted(L, key=lambda l: (l['from']['idx'], l['from'].get('ws', -1)))} for s, L in fwd[b].items()})
    for t, S in sorted(inv.items()):
        docs = pack_docs(t, 'linksin'); n0 = sum(len(d['links']) for d in docs.values())
        for d in docs.values(): d['links'] = [l for l in d['links'] if l['from'].get('work') not in fwd]
        n1 = sum(len(d['links']) for d in docs.values())
        for s, L in S.items(): d = docs.setdefault(s, {'schema': 1, 'work': t, 'sec': s, 'generated': now, 'links': []}); d['links'] += L; d['generated'] = now
        order = {s: i for i, s in enumerate(cat[t]['secs'])}; write('linksin', t, dict(sorted(docs.items(), key=lambda kv: order.get(kv[0], 9e9)))); print(t, 'incoming:', n0, '->', sum(len(d['links']) for d in docs.values()), '(others kept:', n1, ')', flush=True)
if __name__ == '__main__': main()
