#!/usr/bin/env python3
"""Build public/real-clear-daf.json: links to the shiur pages of Real Clear Daf (Rabbi Shmuel Wise), one page for every daf.
Permission in writing, 27.12.2026: links only, straight to his own pages; we do not host. So only page addresses are kept:
no audio addresses and no text of theirs. robots.txt (read 28.12.2026) closes only /wp-admin/. One request a second at most.

Usage: build_real_clear_daf.py FOLDER catalog.json [--check]
  FOLDER   keeps their sitemaps (fetched when missing) and checked.json
  --check  opens every page once and notes status and title (about an hour; goes on where it stopped)
The JSON holds only pages that were opened, answered 200 and have the expected title; everything else is counted as left out.
Out: {work: [masechta, page of the masechta, {daf: address after /blog/}]}"""
import sys, re, json, os, time, html, urllib.request, collections

SITE = 'https://www.realcleardaf.com/'
# their spelling in the address -> ours; the second list is what the title of a page may call the masechta
M = dict(zip('brachos shabbos eruvin pesachim shekalim yoma sukkah beitzah rosh-hashanah taanis megillah moed-katan chagiga yevamos kesubos nedarim nazir sota gittin kiddushin bava-kama bava-metziah bava-basra sanhedrin makkos shevuos avodah-zarah horiyos zevachim menachos chullin bechoros erechin temurah krisos meilah kinnim tamid middos niddah'.split(),
 'berakhot shabbat eruvin pesachim shekalim yoma sukkah beitzah rosh-hashanah taanit megillah moed-katan chagigah yevamot ketubot nedarim nazir sotah gittin kiddushin bava-kamma bava-metzia bava-batra sanhedrin makkot shevuot avodah-zarah horayot zevachim menachot chullin bekhorot arakhin temurah keritot meilah kinnim tamid middot niddah'.split()))
CAT = {'avoda-zara': 'avodah-zarah', 'maseches-chagiga': 'chagiga', 'maseches-megillah': 'megillah', 'maseches-moed-katan': 'moed-katan',
       'maseches-rosh-hashanah': 'rosh-hashanah', 'maseches-taanis': 'taanis', 'menuchos': 'menachos'}

last = 0.0
def get(url):
    global last
    time.sleep(max(0, last + 1.1 - time.time()))
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'TorahWorld-linkcheck/1.0'}), timeout=60) as r:
            return r.status, r.geturl(), r.read().decode('utf-8', 'ignore')
    except urllib.error.HTTPError as e:
        return e.code, url, ''
    except Exception as e:
        return 0, url, type(e).__name__
    finally:
        last = time.time()

def locs(folder, name):
    p = os.path.join(folder, name + '.xml')
    if not os.path.exists(p):
        st, _, body = get(SITE + name + '.xml')
        if st != 200: sys.exit(f'{name}.xml: {st}')
        open(p, 'w').write(body)
    return re.findall(r'<loc>([^<]+)</loc>', open(p).read())

def title_ok(title, their, daf):
    m = re.match(r'(.*?)\s*(\d+)\s*[-–|]\s*Real Clear Daf$', html.unescape(title).strip())
    if not m or int(m[2]) != daf: return False
    norm = lambda s: re.sub(r'h(?=$)|[^a-z]', '', re.sub(r'^(maseches|masechta)\s+', '', s.lower()).replace('ch', 'k').replace('h', ''))
    return norm(m[1]) == norm(their.replace('-', ' '))

def main():
    folder, catfile = sys.argv[1], sys.argv[2]
    os.makedirs(folder, exist_ok=True)
    cat = {b['id'] for b in json.load(open(catfile))['books']}
    dapim = collections.defaultdict(dict); odd = []; twice = 0
    for name in ('post-sitemap', 'post-sitemap2', 'post-sitemap3'):
        for u in locs(folder, name):
            m = re.fullmatch(re.escape(SITE) + r'blog/(\d{4}/\d\d/\d\d/([a-z-]+?)-(\d+)/)', u)
            if m and m[2] in M:
                if int(m[3]) in dapim[m[2]]: twice += 1; dapim[m[2]][int(m[3])] = None
                else: dapim[m[2]][int(m[3])] = m[1]
            else: odd.append(u)
    pages = {}
    for u in locs(folder, 'category-sitemap'):
        m = re.fullmatch(re.escape(SITE) + r'blog/shiurim/[a-z]+/([a-z-]+)/', u)
        if m: pages[CAT.get(m[1], m[1])] = u
    want = [pages[t] for t in dapim if t in pages] + [SITE + 'blog/' + p for d in dapim.values() for p in d.values() if p]
    cf = os.path.join(folder, 'checked.json')
    done = json.load(open(cf)) if os.path.exists(cf) else {}
    if '--check' in sys.argv:
        todo = [u for u in want if done.get(u, [0])[0] != 200]
        print(f'{len(want)} pages, {len(todo)} to open', flush=True)
        bad = 0
        for i, u in enumerate(todo, 1):
            st, final, body = get(u)
            if st in (403, 429): sys.exit(f'stopped: the site answered {st} at {u}')   # do not push against a refusal
            t = re.search(r'<title>(.*?)</title>', body, re.S)
            done[u] = [st, t[1] if t else '', int('Please login' in body), int(final != u)]
            bad = bad + 1 if st != 200 else 0
            if bad >= 10: sys.exit('stopped: ten failures in a row')
            if i % 25 == 0 or i == len(todo):
                json.dump(done, open(cf, 'w')); print(f'{i}/{len(todo)} opened, {sum(v[0] != 200 for v in done.values())} not 200', flush=True)
        json.dump(done, open(cf, 'w'))
    out = {}; left = collections.Counter(); why = []
    good = lambda u: done.get(u, [0])[0] == 200 and not done[u][3]
    for their, d in dapim.items():
        ids = [x for x in ('bavli-' + M[their], 'yerushalmi-' + M[their], 'mishnah-' + M[their]) if x in cat]
        page = pages.get(their)
        if not ids or not page or not good(page):
            left['masechta without a certain match'] += 1; left['dapim'] += len(d); why.append((their, 'masechta', ids, page)); continue
        keep = {}
        for n, p in sorted(d.items()):
            u = p and SITE + 'blog/' + p
            if u and good(u) and title_ok(done[u][1], their, n): keep[n] = p
            else: left['dapim'] += 1; why.append((their, n, u and done.get(u)))
        name = their.replace('-', ' ').title()
        out[ids[0]] = [name, page, keep]
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/real-clear-daf.json'), 'w'), separators=(',', ':'))
    print(len(out), 'masechtos,', sum(len(v[2]) for v in out.values()), 'dapim linked; left out:', dict(left), '; same daf twice:', twice)
    print('posts that are not a daf page:', len(odd), odd[:5])
    print('pages asking a visitor to log in:', sum(v[2] for v in done.values()), 'of', len(done))
    for w in why[:60]: print('  left out', w)

main()
