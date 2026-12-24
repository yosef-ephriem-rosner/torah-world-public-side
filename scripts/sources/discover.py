#!/usr/bin/env python3
"""Find websites, repositories and datasets that may hold seforim, check their license evidence, and update docs/sources/registry.json.
It only looks and records: it never imports a text, contacts anyone or logs in.
  python3 scripts/sources/discover.py [--only github,hf,...] [--max-sites 40] [--minutes 20] [--seeds file]"""
import argparse, datetime, os, re, sys, time, urllib.parse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import check_license as C, net, registry
HERE = os.path.dirname(os.path.abspath(__file__)); T0 = time.time()
REL = [(re.compile(p, re.I), w) for p, w in [
    (r'talmud|mishna|gemara|\bmishneh|\btorah?\b|\btora\b|midrash|rambam|maimonid|\bresponsa\b|rabbinic|sefaria|halach|halakh|tosefta|yerushalmi|\btanak?h\b|targum|zohar|shulchan|shulhan|seforim|sefarim|chazal|geni[sz]ah?|siddur|תלמוד|משנה|גמרא|תורה|מדרש|רמב|הלכה|ספרי קודש|תנ["״]?ך|שו["״]ת|סידור|זוהר', 3),
    (r'judaica|hebraica|hebrai[ck]|hebrew (?:books?|texts?|manuscripts?|prints|bible|literature|corpus)|hebr[äa]isch\w*|jiddisch|yiddish|jewish (?:texts?|library|studies|manuscripts?|books?)|כתבי.?יד|יהדות|ספרים', 2),
    (r'\bhebrew\b|\bjewish\b|jüdisch|jud[aä]i|עברית', 1)]]
DATA = re.compile(r'texts?\b|corpus|corpora|dataset|\bdata\b|export|database|\bjson\b|\bxml\b|\btei\b|editions?|translation|transcri|digital|library|books?|seforim|sefarim|manuscript|ocr|parquet|טקסט|מאגר|ספר', re.I)
HOLD = re.compile(r'digiti[sz]ed|digital (?:library|collections?|books?)|scans?|full.?text|download|manuscripts?|e-?books?|digitalisat|repository|archive|להורדה|מאגר|ספרי', re.I)
SKIP = re.compile(r'(?:^|\.)(?:google|archive|mozilla|forward|github|sefaria|varady|blogspot|substack|academia|zeno|facebook|youtube|youtu|twitter|x|instagram|linkedin|amazon|tiktok|whatsapp|t|apple|microsoft|paypal|pinterest|vimeo|flickr|eventbrite|springshare|libguides|libapps|libanswers|worldcat|oclc|jstor|proquest|ebscohost|ebsco|exlibrisgroup|adobe|w3|wordpress|wixsite|creativecommons|schema|gstatic|doi|orcid|bit|mailchi|constantcontact|cloudflare|wikipedia|wikimedia|wikidata|rightsstatements|gravatar|jquery|brill|oxfordreference|degruyter|cambridge)\.[a-z.]{2,}$')
KNOWN = re.compile(r'archive\.org|sefaria\.org|github\.com/sefaria/|wikisource\.org|tanach\.us|mechon-mamre|hebrewbooks|dicta\.org\.il|opensiddur|benyehuda|toratemetfreeware|nli\.org\.il|hathitrust|mehdie/sefaria|yutorah|chabad\.org|alldaf|aish\.com|thetorah\.com|torahanytime|kolhalashon|torah\.org$|gutenberg\.org|openiti|genizah\.org', re.I)
# Research data about texts (graphs, embeddings, bibliographies) is not a sefer: ranked far below.
STUDY = re.compile(r'embedding|benchmark|leaderboard|knowledge graph|\bRDF\b|statistic|occurrences|gematri|bibliograph|spectral|inventory|system prompt|\bLLM|language models?|tokeni[sz]ed|\baudio\b|speech|survey|linker|supplementary|(?:accompanying|supporting) (?:the |this )?(?:article|chapter|paper)|data set accompanying|museum|codes?\b.{0,20}torah|torah codes|calendar|zmanim|\bapp\b|plugin|extension|\bbot\b|\bAPI\b|\bMCP\b|website|frontend|\bclient\b', re.I)
MAIL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+')
def clean(s): return MAIL.sub('(e-mail removed)', re.sub(r'\s+', ' ', net.html.unescape(s or ''))).strip()
def notrack(u):
    p = urllib.parse.urlsplit(u); return urllib.parse.urlunsplit(p._replace(query=urllib.parse.urlencode([x for x in urllib.parse.parse_qsl(p.query, keep_blank_values=True) if not x[0].startswith('utm_')])))
def rel(s): return sum(w for rx, w in REL if rx.search(s or ''))
def log(*a): print(f'[{int(time.time() - T0):4d}s]', *a, flush=True)
def rec(id, url, name, holds='', **k):
    return dict(id=id, url=url, host=net.host(url), name=clean(name or id)[:140], holds=clean(holds)[:300], research_data=bool(STUDY.search(clean(name or '') + ' ' + clean(holds)[:160])), already_known=bool(KNOWN.search(url)), **k)
def put(r, d):
    for k in ('verdict', 'reason', 'license', 'quote', 'evidence_url'): r[k] = clean(d.get(k, '')) if k != 'evidence_url' else d.get(k, '')
    return r
def ev(t, url):
    v, why, lic, f = t; return {'verdict': v, 'reason': why, 'license': lic, 'quote': (f or {}).get('quote', '')[:320], 'evidence_url': (f or {}).get('url') or url}
def tryget(u):
    try: return net.get(u, cap=300000)[2]
    except Exception: return ''

GH = ['sefaria', 'talmud', 'mishnah', 'mishna', 'gemara', 'torah', 'hebrew texts', 'hebrew corpus', 'midrash', 'rambam', 'mishneh torah', 'tanakh', 'seforim', 'sefarim', 'responsa hebrew', 'shulchan aruch', 'siddur', 'rabbinic', 'tosefta', 'targum', 'judaica', 'zohar', 'תלמוד', 'תורה', 'ספרי קודש', 'topic:talmud', 'topic:torah', 'topic:jewish', 'topic:judaism', 'topic:hebrew', 'topic:tanakh', 'topic:mishnah', 'user:mitkin89', 'openseforim']
def github(cap):
    seen, out = {}, []
    for q in GH:
        if time.time() > END: break
        try: js = net.get_json('https://api.github.com/search/repositories?per_page=50&q=' + urllib.parse.quote(q + ' fork:false'))
        except Exception as e: log('github', q, e); continue
        for it in js.get('items', []):
            s = ' '.join([it['full_name'], it.get('description') or '', ' '.join(it.get('topics') or [])]); sc = rel(s)
            if sc >= 2 and (DATA.search(s) or it.get('size', 0) > 20000): seen.setdefault(it['full_name'], (sc * 3 + min(it['stargazers_count'], 200) / 20 + min(it['size'], 200000) / 20000 + (6 if (it.get('license') or {}).get('spdx_id', '').startswith('CC') else 0), it))
    log('github repos relevant:', len(seen))
    def one(it):
        n = it['full_name']; raw = f'https://raw.githubusercontent.com/{n}/HEAD/'; spdx = (it.get('license') or {}).get('spdx_id')
        rd = tryget(raw + 'README.md') or tryget(raw + 'readme.md'); lt = tryget(raw + 'LICENSE') if spdx in (None, 'NOASSERTION') else ''
        if not lt and spdx in (None, 'NOASSERTION'): lt = tryget(raw + 'LICENSE.md')
        r = rec('github.com/' + n, it['html_url'], n, it.get('description') or '', kind='repository', format=it.get('language') or 'files', size_note=f"{it['size'] // 1024} MB", import_method='git clone / raw files')
        return put(r, ev(C.verdict_repo(spdx if spdx != 'NOASSERTION' else None, lt, rd, it.get('description')), it['html_url']))
    top = [it for _, it in sorted(seen.values(), key=lambda x: -x[0])[:cap]]
    with ThreadPoolExecutor(4) as ex: return list(ex.map(one, top))

def gitlab(cap):
    out = {}
    for q in ('sefaria', 'talmud', 'torah', 'mishnah', 'tanakh', 'siddur', 'seforim'):
        try: js = net.get_json(f'https://gitlab.com/api/v4/projects?search={q}&per_page=40&order_by=star_count')
        except Exception as e: log('gitlab', q, e); continue
        for it in js:
            s = it['path_with_namespace'] + ' ' + (it.get('description') or '')
            if rel(s) >= 3 and DATA.search(s): out[it['web_url']] = it
    res = []
    for u, it in list(out.items())[:cap // 4]:
        rd = tryget(it['readme_url'].replace('/-/blob/', '/-/raw/')) if it.get('readme_url') else ''; lt = tryget(u + '/-/raw/HEAD/LICENSE')
        res.append(put(rec(u.split('//')[1], u, it['path_with_namespace'], it.get('description') or '', kind='repository', format='files', import_method='git clone'), ev(C.verdict_repo(None, lt, rd, it.get('description')), u)))
    return res

def hf(cap):
    seen = {}
    for q in ('talmud', 'sefaria', 'torah', 'mishna', 'gemara', 'tanakh', 'rabbinic', 'midrash', 'halacha', 'seforim', 'judaism', 'jewish', 'hebrew bible', 'hebrew ocr', 'hebrew manuscripts', 'biblical hebrew', 'responsa', 'otzaria', 'rambam', 'zohar', 'aramaic'):
        try: js = net.get_json('https://huggingface.co/api/datasets?full=true&limit=60&search=' + urllib.parse.quote(q))
        except Exception as e: log('hf', q, e); continue
        for d in js:
            s = d['id'] + ' ' + (d.get('description') or '')
            if rel(s) >= 2 or q in ('talmud', 'sefaria', 'otzaria', 'gemara', 'mishna'): seen[d['id']] = (rel(s) * 3 + min(d.get('downloads', 0), 500) / 50 + d.get('likes', 0), d)
    def one(d):
        l = (d.get('cardData') or {}).get('license'); l = l[0] if isinstance(l, list) and l else l; u = 'https://huggingface.co/datasets/' + d['id']
        rd = tryget(u + '/raw/main/README.md'); body = re.sub(r'(?s)^---.*?\n---', '', rd)
        n = next((t.split(':')[1] for t in d.get('tags', []) if t.startswith('size_categories:')), '')
        return put(rec('huggingface.co/' + d['id'], u, d['id'], (d.get('description') or '').strip(), kind='dataset', format='parquet/json', size_note=n + ' rows' if n else '', import_method='Hugging Face datasets download'), ev(C.verdict_repo(l if isinstance(l, str) else None, '', body), u))
    top = [d for _, d in sorted(seen.values(), key=lambda x: -x[0])[:cap]]; log('hf relevant:', len(seen))
    return [one(d) for d in top]

def zenodo(cap):
    out = {}
    for q in ('talmud', 'mishnah OR mishna', 'torah OR tanakh', 'rabbinic', 'midrash', 'hebrew AND (manuscript OR manuscripts)', 'genizah', '"hebrew bible"', 'judaica', 'halakhah OR responsa'):
        try: js = net.get_json('https://zenodo.org/api/records?size=25&type=dataset&q=' + urllib.parse.quote(q))
        except Exception as e: log('zenodo', q, e); continue
        for h in js['hits']['hits']:
            m = h['metadata']; ds = re.sub(r'<[^>]+>', ' ', m.get('description') or '')
            if rel(m['title'] + ' ' + ' '.join(m.get('keywords') or [])) < 2: continue
            out[h['conceptrecid']] = put(rec(f"zenodo.org/{h['conceptrecid']}", f"https://zenodo.org/records/{h['id']}", m['title'], ds, kind='dataset', format='download', size_note=f"{sum(f.get('size', 0) for f in h.get('files') or []) // 1048576} MB", import_method='Zenodo files API'), ev(C.verdict_repo((m.get('license') or {}).get('id'), '', ds) if m.get('access_right', 'open') == 'open' else ('ASK', 'restricted access', '', None), f"https://zenodo.org/records/{h['id']}"))
    return list(out.values())[:cap]

def datacite(cap):
    out = {}
    for q in ('talmud', 'mishnah', 'torah', 'rabbinic', 'midrash', 'genizah', 'judaica'):
        try: js = net.get_json(f'https://api.datacite.org/dois?resource-type-id=dataset&page[size]=40&query=titles.title:{q}')
        except Exception as e: log('datacite', q, e); continue
        for d in js.get('data', []):
            a = d['attributes']; t = (a.get('titles') or [{}])[0].get('title', '')
            if 'zenodo' in d['id'] or rel(t) < 2: continue
            ds = ' '.join(x.get('description') or '' for x in a.get('descriptions') or []); ri = ' '.join((x.get('rightsUri') or '') + ' ' + (x.get('rights') or '') for x in a.get('rightsList') or []); f = next(iter(C.find(ri)), None)
            out.setdefault((t, a.get('publisher') if isinstance(a.get('publisher'), str) else ''), put(rec('doi.org/' + d['id'], a.get('url') or 'https://doi.org/' + d['id'], t, ds, kind='dataset', format='see page', import_method='download from repository page'), ev(C.verdict_repo(f['label'].lower() + '-4.0' if f and f['label'].startswith('CC-') else 'cc0' if f and f['label'] in ('PD', 'CC0') else None, '', ds), 'https://api.datacite.org/dois/' + d['id'])))
    return list(out.values())[:cap]

HEB = 'mediatype:texts AND language:(Hebrew OR heb OR yid OR Yiddish OR Aramaic)'
OPENQ = '(licenseurl:(*publicdomain* OR *zero*) OR possible-copyright-status:NOT_IN_COPYRIGHT)'
def ia_n(q): return net.get_json('https://archive.org/advancedsearch.php?' + urllib.parse.urlencode({'q': q, 'fl[]': 'identifier', 'rows': 0, 'output': 'json'}))['response']['numFound']
def archive(cap):
    """archive.org collections and contributing libraries holding many Hebrew texts flagged public domain. Uploader e-mail addresses are not stored."""
    col, con = Counter(), Counter()
    for pg in range(1, 5):
        try: ds = net.get_json('https://archive.org/advancedsearch.php?' + urllib.parse.urlencode({'q': f'{HEB} AND {OPENQ}', 'fl[]': ['collection', 'contributor'], 'rows': 1000, 'page': pg, 'sort[]': 'identifier asc', 'output': 'json'}, doseq=True))['response']['docs']
        except Exception as e: log('ia page', pg, e); continue
        for d in ds:
            for f, c in (('collection', col), ('contributor', con)):
                v = d.get(f) or []; c.update(x for x in ([v] if isinstance(v, str) else v) if not x.startswith('fav-') and '@' not in x)
        if len(ds) < 1000: break
    out = []; GEN = {'opensource', 'community', 'texts', 'additional_collections', 'folkscanomy', 'americana', 'europeanlibraries', 'toronto', 'booksgrouptest', 'inlibrary', 'printdisabled', 'internetarchivebooks', 'university_of_toronto'}
    for fld, c in (('collection', col), ('contributor', con)):
        for name, n in c.most_common(cap // 3):
            if n < 8 or time.time() > END: break
            q = f'{fld}:"{name}" AND {HEB}'
            try: tot, op = ia_n(q), ia_n(f'{q} AND {OPENQ}'); old = ia_n(f'{q} AND {OPENQ} AND date:[1000-01-01 TO 1929-12-31]')
            except Exception as e: log('ia', name, e); continue
            r = rec(f'archive.org/{fld}/{name}', 'https://archive.org/' + ('details/' + name if fld == 'collection' else 'search?query=' + urllib.parse.quote(f'contributor:"{name}" AND language:Hebrew')), f'archive.org: {name}', f'{tot} Hebrew/Yiddish/Aramaic texts; {op} flagged open; {old} of those printed before 1930' + (' (general collection)' if name in GEN else ''), kind='collection', format='scans + OCR', size=tot, size_open=old, import_method='scripts/ia (per item)')
            good = old >= 8
            out.append(put(r, {'verdict': 'ALLOWED' if good else 'ASK', 'license': 'PD' if good else '', 'reason': f'per item only: {old} items are both flagged public domain and dated before 1930; import only those' if good else 'public-domain flags come from uploaders and the printing dates do not confirm them', 'quote': f'archive.org metadata, query: {q} AND {OPENQ} AND date before 1930 = {old} items', 'evidence_url': r['url']}))
    return out

def searches(cap):
    """Whole-library searches that are not one collection: English Judaica on archive.org, curated lists on OPenn."""
    out = []
    for name, lang, t in (('English translations and works (Talmud, Mishna, Midrash, Maimonides ...)', '(English OR eng)', 'title:(talmud OR mishna OR mishnah OR midrash OR maimonides OR rashi OR "jewish prayer" OR haggadah OR "shulchan aruch" OR "pirke aboth" OR "ethics of the fathers" OR zohar)'), ('Hebrew and Yiddish books, all collections', '(Hebrew OR heb OR yid OR Yiddish)', 'mediatype:texts')):
        q = f'mediatype:texts AND language:{lang} AND {t} AND {OPENQ} AND date:[1000-01-01 TO 1929-12-31]'
        try: n = ia_n(q)
        except Exception as e: log('ia search', e); continue
        u = 'https://archive.org/search?query=' + urllib.parse.quote(q)
        out.append(put(rec('archive.org/search/' + name[:24], u, 'archive.org: ' + name, f'{n} items flagged open and dated before 1930 (duplicates and unrelated titles included)', kind='search', format='scans + OCR', size=n, size_open=n, import_method='scripts/ia (per item)'), {'verdict': 'ALLOWED', 'license': 'PD', 'reason': 'per item only: flagged public domain and dated before 1930; confirm each edition', 'quote': 'archive.org metadata query: ' + q, 'evidence_url': u}))
        out[-1]['already_known'] = True
    try: fs = C.find(net.to_text(net.get('https://openn.library.upenn.edu/ReadMe.html')[2]), 'https://openn.library.upenn.edu/ReadMe.html')
    except Exception as e: log('openn', e); return out
    v = ev(C.verdict_page(fs), 'https://openn.library.upenn.edu/ReadMe.html')
    for k, nm in (('judaica', 'Collection of Judaica'), ('genizah', 'Cairo Genizah')):
        try: n = len([l for l in net.get(f'https://openn.library.upenn.edu/Data/{k}_contents.csv', cap=5000000)[2].splitlines()[1:] if l.strip()])
        except Exception as e: log('openn', k, e); continue
        out.append(put(rec(f'openn.library.upenn.edu/{k}', f'https://openn.library.upenn.edu/Data/{k}_contents.csv', 'OPenn: ' + nm, f'{n} digitized documents (manuscripts, letters, fragments, contracts; not all are seforim)', kind='library set', format='TIFF/JPEG + TEI', size=n, import_method='CSV list, then per-document folder; license in each TEI file'), v))
    return out

def commons(cap):
    out = []
    for q in ('Hebrew books', 'Talmud', 'Hebrew manuscripts', 'Mishnah', 'Rabbinic literature', 'Haggadah', 'Jewish books PDF'):
        try: js = net.get_json('https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=14&gsrlimit=20&prop=categoryinfo&gsrsearch=' + urllib.parse.quote(q))
        except Exception as e: log('commons', e); break
        for p in js.get('query', {}).get('pages', {}).values():
            n = p.get('categoryinfo', {}).get('files', 0)
            if n >= 20 and rel(p['title']) >= 2:
                u = 'https://commons.wikimedia.org/wiki/' + urllib.parse.quote(p['title'].replace(' ', '_'))
                out.append(put(rec('commons/' + p['title'], u, p['title'], f'{n} files', kind='collection', format='images/pdf/djvu', size=n, import_method='Commons API, per file'), {'verdict': 'ASK', 'reason': 'each file has its own license template; read it per file', 'quote': '', 'evidence_url': u}))
    return out[:cap]

def oai(seeds):
    out = []
    def one(ep, want):
        got = []
        try: sets = C.oai_sets(ep)
        except Exception as e: log('oai', ep, type(e).__name__, e); return [put(rec('oai:' + net.host(ep), ep, net.host(ep) + ' (OAI-PMH)', kind='library', format='OAI-PMH', import_method='OAI-PMH'), {'verdict': 'ASK', 'reason': 'catalog feed not readable: ' + str(e)[:80], 'evidence_url': ep})]
        pick = [s for s in sets if s in want] if want != ['*'] else [s for s, n in sets.items() if rel(n) >= 1 or re.search(r'hebr|juda|jidd|roths', s, re.I)]
        log('oai', ep, len(sets), 'sets, relevant', len(pick))
        for s in pick[:12]:
            try: d = C.check_oai(ep, s)
            except Exception as e: log('oai set', s, type(e).__name__, str(e)[:80]); continue
            r = rec(f'oai:{net.host(ep)}:{s}', d['evidence_url'], f'{net.host(ep)}: {sets[s]}', f"{d['size']} records; languages in sample: {d['languages']}; e.g. " + ' | '.join(t[:50] for t in d['titles'][:3]), kind='library set', format='scans (OAI-PMH/IIIF/METS)', size=d['size'], import_method=f'OAI-PMH set {s}, then page images')
            got.append(put(r, d))
        return got
    with ThreadPoolExecutor(6) as ex:
        for f in as_completed([ex.submit(one, ep, want) for ep, want in seeds]): out += f.result()
    return out

def sites(seed_sites, hubs, cap):
    """Seed sites, plus link expansion from hub pages (level 1) and from relevant sites found there (level 2)."""
    cand = {}
    def add(u, a, lvl):
        h = net.host(u).removeprefix('www.')
        if not h or SKIP.search(h) or re.search(r'proxy|\blogin|ezp|\bjobs?\b|donate', u): return
        s = rel(a + ' ' + urllib.parse.unquote(u)) + (2 if HOLD.search(a) else 0) + (2 if lvl == 0 else 0)
        o = cand.get(h)
        if s >= 2 and (not o or s > o[0]): cand[h] = (s, notrack(u), cand_name(a), lvl)
    cand_name = lambda a: re.sub(r'\s*This link opens in a new window.*', '', a)
    own = {net.host(u).removeprefix('www.') for u, _ in seed_sites}
    def hub(u):
        try: fu, _, h = net.get(u); return [(l, a) for l, a in net.links(h, fu) if net.host(l) != net.host(fu)]
        except Exception as e: log('hub', u, e); return []
    with ThreadPoolExecutor(8) as ex:
        for ls in ex.map(hub, hubs): [add(l, a, 1) for l, a in ls]
    log('hosts from hubs:', len(cand))
    more = []
    def one(u, name, lvl):
        d = C.check_site(u, max_pages=6 if lvl == 0 else 5); sc = rel(d['text'][:30000]); holds = bool(HOLD.search(d['text'][:30000]))
        name = re.sub(r'\s*This link opens in.*', '', name)
        r = put(rec('site:' + re.sub(r'^https?://(www\.)?|\?.*$', '', u).rstrip('/'), u, name or d['title'], d['title'], kind='website', format='web pages / scans', import_method='needs its own importer', rel=sc), d)
        if lvl and not d['pages'] and rel(name) < 2: return None
        if lvl and d['pages'] and (sc < 3 or not holds): return None
        if lvl < 2 and sc >= 5: more.extend(d.get('out', []))
        return r
    out, done = [], set(own)
    def rnd(jobs):
        with ThreadPoolExecutor(12) as ex:
            for f in as_completed([ex.submit(one, *j) for j in jobs]):
                try: r = f.result()
                except Exception as e: log('site', type(e).__name__, e); continue
                if r: out.append(r)
    def best(n):
        r = sorted(((s, u, a, l) for h, (s, u, a, l) in cand.items() if h not in done), key=lambda x: -x[0])[:n]; done.update(net.host(x[1]).removeprefix('www.') for x in r); return [(u, a, l) for _, u, a, l in r]
    rnd([(u, n, 0) for u, n in seed_sites] + best(cap))
    if time.time() < END:                       # level 2: outside links of the relevant sites themselves
        for l, a in more: add(l, a, 2)
        nxt = best(cap // 2); log('level 2 hosts to check:', len(nxt)); rnd(nxt)
    return out

def main():
    global END
    ap = argparse.ArgumentParser(); ap.add_argument('--only', default='github,gitlab,hf,zenodo,datacite,archive,searches,commons,oai,sites'); ap.add_argument('--max-sites', type=int, default=60); ap.add_argument('--cap', type=int, default=60); ap.add_argument('--minutes', type=float, default=20); ap.add_argument('--seeds', default=os.path.join(HERE, 'seeds.txt'))
    a = ap.parse_args(); END = T0 + a.minutes * 60; S, H, O = [], [], []
    for l in open(a.seeds, encoding='utf-8'):
        l = l.strip()
        if not l or l[0] == '#': continue
        body, _, name = l.partition(' # '); p = body.split()
        if p[0] == 'site': S.append((p[1], name))
        elif p[0] == 'hub': H.append(p[1])
        elif p[0] == 'oai': O.append((p[1], p[2:] or ['*']))
    jobs = {'github': lambda: github(a.cap * 2), 'gitlab': lambda: gitlab(a.cap), 'hf': lambda: hf(a.cap), 'zenodo': lambda: zenodo(a.cap), 'datacite': lambda: datacite(a.cap), 'archive': lambda: archive(a.cap), 'searches': lambda: searches(a.cap), 'commons': lambda: commons(a.cap), 'oai': lambda: oai(O), 'sites': lambda: sites(S, H, a.max_sites)}
    only = [x for x in a.only.split(',') if x in jobs]
    with ThreadPoolExecutor(len(only)) as ex:
        fs = {ex.submit(jobs[k]): k for k in only}
        for f in as_completed(fs):
            try: rs = f.result()
            except Exception as e: log(fs[f], 'FAILED', type(e).__name__, e); continue
            reg = registry.load(); n = registry.merge(reg, rs); registry.save(reg); log(f'{fs[f]}: {len(rs)} records, {n} new')
    log('requests:', net.STATS['requests'], dict(Counter(registry.verdict(r) for r in registry.load().values())))
if __name__ == '__main__': main()
