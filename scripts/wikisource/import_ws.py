#!/usr/bin/env python3
"""Import works from Hebrew Wikisource (text CC BY-SA 4.0, by Wikisource contributors) into the site's R2 format.
Usage: import_ws.py --work <id> [--out out] [--limit N]   (config: scripts/wikisource/works.json; run in GitHub Actions: Wikimedia blocks the Claude sandbox)
One section per Wikisource page (sorted naturally, Hebrew numerals read as numbers). Every section stores its own page URL as source, plus 'others': links to
other sites where the same work can be found, for comparison (links only; nothing copied). Rule for adding more works/sites: docs/OPEN_SOURCES_PLAN.md."""
import argparse, datetime, json, os, re, sys, time, urllib.parse, urllib.request
API = 'https://he.wikisource.org/w/api.php'
UA = 'TorahWorldBot/1.0 (free non-commercial Torah site; https://github.com/yosef-ephriem-rosner/torah-world-public-side)'
LICENSE = 'CC-BY-SA'
def get(**p):
    p['format'] = 'json'; u = API + '?' + urllib.parse.urlencode(p)
    for i in range(5):
        try: time.sleep(0.3); return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'user-agent': UA}), timeout=90))
        except Exception as e: time.sleep(2 * (i + 1)); err = e
    raise RuntimeError(err)
G = {c: i + 1 for i, c in enumerate('אבגדהוזחט')}; G.update({c: 10 * (i + 1) for i, c in enumerate('יכלמנסעפצ')}); G.update({c: 100 * (i + 1) for i, c in enumerate('קרשת')}); G.update({'ך': 20, 'ם': 40, 'ן': 50, 'ף': 80, 'ץ': 90})
def gem(w):
    w = w.replace("'", '').replace('"', '').replace('׳', '').replace('״', '')
    return sum(G[c] for c in w) if w and len(w) <= 4 and all(c in G for c in w) else None
def natkey(t):
    out = []
    for tok in re.split(r'[\s/]+', t):
        g = gem(tok); out.append((0, g, '') if g is not None else ((0, int(tok), '') if tok.isdigit() else (1, 0, tok)))
    return out
def clean(w):
    w = re.sub(r'<!--.*?-->', '', w, flags=re.S); w = re.sub(r'<noinclude>.*?</noinclude>', '', w, flags=re.S); w = re.sub(r'<ref[^>]*>.*?</ref>', '', w, flags=re.S)
    w = re.sub(r'</?(?:includeonly|onlyinclude|nowiki|poem|center|small|big|span|div|br|sup|sub|b|i)[^>]*>', '', w)
    for _ in range(6): w = re.sub(r'\{\{[^{}]*\}\}', '', w)
    w = re.sub(r'<[^<>\n]*/>', '', w)                                   # self-closing section tags like <קטע התחלה=א/>
    w = re.sub(r'</?(?:קטע|section|pages|ref|references|gallery|templatestyles|noinclude)[^<>\n]*>', '', w)
    w = re.sub(r'^[ :*#;]+', '', w, flags=re.M)                          # indent/list markers
    w = re.sub(r'^\s*\*?\s*ראו גם:?\s*$', '', w, flags=re.M)
    w = re.sub(r'\[\[(?:קטגוריה|Category|קובץ|File):[^\]]*\]\]', '', w)
    w = re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]', r'\1', w); w = re.sub(r'\[\[([^\]]*)\]\]', r'\1', w); w = re.sub(r'\[https?://\S+ ([^\]]*)\]', r'\1', w)
    w = re.sub(r"'{2,}", '', w); w = re.sub(r'^=+\s*(.*?)\s*=+\s*$', r'\1', w, flags=re.M)
    return [l.strip() for l in w.split('\n') if len(l.strip()) > 1]
def others(w):
    q = urllib.parse.quote(w['he'])
    return [{'name': 'Sefaria (search)', 'url': 'https://www.sefaria.org/search?q=' + q + '&tab=text'},
            {'name': 'Hebrew Wikisource', 'url': 'https://he.wikisource.org/w/index.php?search=' + q},
            {'name': 'Internet Archive (scans, other editions)', 'url': 'https://archive.org/search?query=' + q},
            {'name': 'HebrewBooks (scans)', 'url': 'https://hebrewbooks.org/'}] + w.get('others', [])
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--work', required=True); ap.add_argument('--out', default='out'); ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args(); w = next(x for x in json.load(open(os.path.join(os.path.dirname(__file__), 'works.json'))) if x['id'] == a.work)
    titles = []
    if w.get('category'):
        cont = {}
        while True:
            r = get(action='query', list='categorymembers', cmtitle='קטגוריה:' + w['category'], cmlimit=500, cmnamespace=0, cmtype='page', **cont); titles += [x['title'] for x in r['query']['categorymembers']]
            if 'continue' not in r: break
            cont = r['continue']
    for pre in ([] if w.get('category') else w['prefix']):
        cont = {}
        while True:
            r = get(action='query', list='allpages', apprefix=pre, aplimit=500, apnamespace=0, **cont); titles += [x['title'] for x in r['query']['allpages']]
            if 'continue' not in r: break
            cont = r['continue']
    titles = sorted(set(titles), key=natkey)
    if a.limit: titles = titles[:a.limit]
    print(w['id'], len(titles), 'pages')
    bid = w['cat'] + '-' + w['id']; work = w['cat'] + '/' + w['id']; odir = os.path.join(a.out, 'sections', work); os.makedirs(odir, exist_ok=True)
    secs, labels, oth = [], {}, others(w)
    for i in range(0, len(titles), 40):
        chunk = titles[i:i + 40]; r = get(action='query', prop='revisions', rvprop='content', rvslots='main', titles='|'.join(chunk))
        pages = {p['title']: p for p in r['query']['pages'].values()}
        for t in chunk:
            p = pages.get(t) or {}; rv = (p.get('revisions') or [{}])[0].get('slots', {}).get('main', {}).get('*') or ''
            if re.match(r'\s*#(?:redirect|הפניה)', rv, re.I): continue
            segs = clean(rv)
            if sum(len(s) for s in segs) < 25: continue
            sid = '%04d' % (len(secs) + 1); secs.append(sid); lab = t
            for pre in w['prefix'] + [w['he'] + ' ']:
                if t.startswith(pre): lab = t[len(pre):]; break
            labels[sid] = lab.strip(' /') or t
            doc = {'schema': 1, 'work': work, 'sec': sid, 'book': w['title'], 'kind': 'mishnah', 'others': oth,
                   'text': {'version': 'Hebrew Wikisource contributors (' + t + ')', 'license': LICENSE, 'source': 'https://he.wikisource.org/wiki/' + urllib.parse.quote(t.replace(' ', '_')), 'segments': segs}, 'commentary': []}
            json.dump(doc, open(os.path.join(odir, sid + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
        print(i, len(secs), flush=True)
    if not secs: sys.exit('no sections')
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    entry = {'id': bid, 'title': w['title'], 'he': w['he'], 'cat': w['cat_en'], 'group': w['group'], 'order': 9000, 'type': 'mishnah', 'secs': secs, 'secWord': w['sw'][0], 'secWordEn': w['sw'][1], 'commentaries': 0, 'base_license': LICENSE, 'generated': now, 'secLabels': labels}
    for d, n in (('manifest', bid + '.json'), ('catalog', 'ws-' + w['id'] + '.json')):
        os.makedirs(os.path.join(a.out, d), exist_ok=True)
    json.dump({'id': bid, 'work': work, 'family': 'wikisource', 'book': w['title'], 'catalog_entry': entry, 'sections': len(secs), 'base': {'version': 'Hebrew Wikisource contributors', 'license': LICENSE, 'source': 'https://he.wikisource.org/wiki/' + urllib.parse.quote(w['prefix'][0].rstrip('/ ').replace(' ', '_'))}, 'commentaries': [], 'skipped': [], 'generated': now,
               'note': 'Text from Hebrew Wikisource (https://he.wikisource.org), CC BY-SA 4.0, by Wikisource contributors (see each page history). Adapted copies must keep this license.'}, open(os.path.join(a.out, 'manifest', bid + '.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump({'schema': 1, 'books': [entry]}, open(os.path.join(a.out, 'catalog', 'ws-' + w['id'] + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print('done', bid, len(secs))
if __name__ == "__main__": main()
