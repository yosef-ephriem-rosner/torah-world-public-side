#!/usr/bin/env python3
"""Second Gemara text for readers who choose a version without Steinsaltz material (public/profile.js).

The site's Bavli text is the William Davidson (Steinsaltz) vocalized edition. Sefaria's "Wikisource Talmud Bavli" (CC-BY-SA) has the same line numbers.
Writes <out>/altbase/<book>.json = {schema, version, license, source, secs: {"2a": ["line 1", ...]}} for every amud whose line count equals the site's and whose
words agree (>= 60 %); other amudim are listed in the report and stay without an alternative (the site then hides the text and says so, never swaps silently).
  python3 scripts/altbase.py build --out DIR      python3 scripts/altbase.py upload --out DIR   (needs CLOUDFLARE_API_TOKEN)"""
import argparse, json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, 'divine_name')]
import names  # noqa: E402
LIVE = 'https://torah-world.yosefrosner39.workers.dev'; BOOKS = 'https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/books.json'
def get(u, tries=6):
    for i in range(tries):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'TorahWorldBot/1.0 (nonprofit)'}), timeout=60).read())
        except Exception:
            if i == tries - 1: raise
            time.sleep(1.5 ** i)
ws = lambda t: re.findall(r'[א-ת]{2,}', re.sub(r'[֑-ׇ]|<[^>]*>', '', t))
clean = lambda t: names.rewrite(re.sub(r'\s+', ' ', re.sub(r'<(?!/?(?:b|i|small|big|strong|em)>)[^>]*>', '', t)).strip())[0]
def build(b, url, out):
    d = get(url); lic = d.get('license'); assert lic in ('CC-BY-SA', 'Public Domain', 'CC0', 'CC-BY'), lic; T = d['text']; secs, bad = {}, []
    def one(s):
        i = (int(s[:-1]) - 1) * 2 + (s[-1] == 'b'); L = T[i] if i < len(T) else []
        live = [x['he'] for x in get(f"{LIVE}/api/section?work={b['id']}&sec={s}")['segments']]; L = [clean(x) for x in L]
        if len(L) != len(live): return s, None, f'{len(L)} lines, site {len(live)}'
        a, c = ws(' '.join(L)), ws(' '.join(live)); r = len(set(a) & set(c)) / max(1, min(len(set(a)), len(set(c))))
        lines = [len(set(ws(x)) & set(ws(y))) / max(1, min(len(set(ws(x))), len(set(ws(y))))) for x, y in zip(L, live) if len(ws(y)) > 5]
        if r < .6 or (lines and sum(v < .3 for v in lines) > len(lines) * .1): return s, None, f'words agree {r:.2f}'
        return s, L, None
    with ThreadPoolExecutor(4) as ex:
        for s, L, e in ex.map(one, b['secs']):
            if e: bad.append([s, e])
            else: secs[s] = L
    json.dump({'schema': 1, 'version': 'Wikisource Talmud Bavli', 'license': lic, 'source': d.get('versionSource') or 'https://he.wikisource.org', 'secs': secs}, open(f"{out}/altbase/{b['id']}.json", 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return b['id'], len(secs), len(b['secs']), bad
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--out', required=True); ap.add_argument('--only', default=''); a = ap.parse_args(); os.makedirs(a.out + '/altbase', exist_ok=True)
    if a.cmd == 'upload':
        import upload_r2 as U
        base = f'{U.API}/accounts/{U.account()}/r2/buckets/torah-world-data/objects/altbase/'
        for f in sorted(os.listdir(a.out + '/altbase')): U.call('PUT', base + urllib.parse.quote(f), open(f'{a.out}/altbase/{f}', 'rb').read(), 'application/json; charset=utf-8')
        return print('uploaded', len(os.listdir(a.out + '/altbase')))
    C = [b for b in get(LIVE + '/api/catalog')['books'] if b['type'] == 'daf' and (not a.only or b['id'] in a.only.split(','))]; V = {v['title']: v['json_url'] for v in get(BOOKS)['books'] if v['versionTitle'] == 'Wikisource Talmud Bavli' and v['language'] == 'Hebrew'}
    rep = []
    for b in C:
        if b['title'] not in V: rep.append([b['id'], 0, len(b['secs']), [['*', 'no such version']]]); continue
        rep.append(build(b, V[b['title']], a.out)); print(rep[-1][0], rep[-1][1], '/', rep[-1][2], rep[-1][3][:3], flush=True)
    json.dump(rep, open(a.out + '/altbase_report.json', 'w'), ensure_ascii=False); print('TOTAL', sum(r[1] for r in rep), '/', sum(r[2] for r in rep))
if __name__ == '__main__': main()
