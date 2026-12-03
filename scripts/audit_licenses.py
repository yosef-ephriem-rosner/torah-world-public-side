#!/usr/bin/env python3
"""License audit of Sefaria's official export (no website/API scraping).

Reads books.json from github.com/Sefaria/Sefaria-Export (raw.githubusercontent.com) and range-reads the first bytes of
every non-merged version file from the public export bucket to get its `license`, `versionSource` etc.

  python3 scripts/audit_licenses.py fetch   --cache DIR            # download metadata of all versions (resumable)
  python3 scripts/audit_licenses.py analyze --cache DIR --out docs/content_d   # titles.json + license-review.json (+ .md tables)

`analyze` also looks at what is already imported: R2 manifests (needs CLOUDFLARE_API_TOKEN, else falls back to
/api/catalog + docs/content_c/titles.json).
"""
import argparse, collections, concurrent.futures as cf, json, os, re, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
BOOKS = 'https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/books.json'
SITE = 'https://torah-world.yosefrosner39.workers.dev'
ALLOWED = {'public domain': 'Public Domain', 'pd': 'Public Domain', 'cc0': 'CC0', 'cc-by': 'CC-BY', 'cc-by-sa': 'CC-BY-SA', 'cc-by-nc': 'CC-BY-NC', 'cc-by-nc-sa': 'CC-BY-NC-SA'}
RANK = {'Public Domain': 0, 'CC0': 0, 'CC-BY': 1, 'CC-BY-SA': 2, 'CC-BY-NC': 3, 'CC-BY-NC-SA': 4}
FIELDS = ('license', 'versionSource', 'versionTitle', 'priority', 'status', 'digitizedBySefaria', 'isSource', 'isPrimary', 'versionTitleInHebrew', 'purchaseInformationURL', 'versionNotes')

def norm(lic): return ALLOWED.get((lic or '').strip().lower())

def get(url, rng=None, tries=5):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'Range': rng} if rng else {})
            with urllib.request.urlopen(req, timeout=60) as r: return r.read()
        except Exception as e:
            err = e; time.sleep(1.5 * (i + 1))
    raise RuntimeError(f'{url}: {err}')

def head_meta(url):
    raw = get(url, 'bytes=0-2999').decode('utf-8', 'ignore')
    cut = raw.find('"text"'); raw = raw[:cut] if cut > 0 else raw
    meta = {}
    for k in FIELDS:
        m = re.search(r'"%s":\s*("(?:[^"\\]|\\.)*"|[^,\n}]+)' % k, raw)
        if m:
            try: meta[k] = json.loads(m.group(1))
            except Exception: meta[k] = m.group(1).strip()
    return meta

def books_list():
    return [b for b in json.loads(get(BOOKS))['books'] if b['versionTitle'] != 'merged']

def cmd_fetch(a):
    os.makedirs(a.cache, exist_ok=True); fn = os.path.join(a.cache, 'versions.json')
    done = json.load(open(fn)) if os.path.exists(fn) else {}
    todo = [b for b in books_list() if b['json_url'] not in done]
    print(len(todo), 'to fetch,', len(done), 'cached')
    def one(b):
        try: return b['json_url'], head_meta(b['json_url'])
        except Exception as e: return b['json_url'], {'error': str(e)[:200]}
    n = 0
    with cf.ThreadPoolExecutor(a.threads) as ex:
        for u, m in ex.map(one, todo):
            done[u] = m; n += 1
            if n % 500 == 0: json.dump(done, open(fn, 'w'), ensure_ascii=False); print(n, flush=True)
    json.dump(done, open(fn, 'w'), ensure_ascii=False)
    print('errors:', sum(1 for m in done.values() if 'error' in m))

def publisher_of(src, vt):
    src = src if isinstance(src, str) else ''; s = src.lower(); t = (vt or '').lower()
    rules = [('toratemetfreeware', 'Torat Emet'), ('mechon-mamre', 'Mechon Mamre'), ('mechon', 'Mechon Mamre'), ('wikisource', 'Wikisource'), ('sefaria.org', 'Sefaria (own/community)'),
             ('koren', 'Koren'), ('steinsaltz', 'Steinsaltz / Davidson'), ('davidson', 'Steinsaltz / Davidson'), ('daat.ac.il', 'Daat'), ('hebrewbooks', 'HebrewBooks'),
             ('archive.org', 'Internet Archive'), ('jtsa', 'JTS'), ('jps', 'JPS'), ('chabad', 'Chabad'), ('mamre', 'Mechon Mamre'), ('opensiddur', 'Open Siddur'),
             ('openmishnah', 'Open Mishnah'), ('github', 'GitHub project'), ('sefaria', 'Sefaria (own/community)'), ('kolhalashon', 'Kol Halashon'), ('machonmamre', 'Machon Mamre')]
    for k, v in rules:
        if k in s: return v
    if 'torat emet' in t: return 'Torat Emet'
    if 'wikisource' in t: return 'Wikisource'
    if 'sefaria' in t: return 'Sefaria (own/community)'
    if not s: return '(no source line)'
    try: host = urllib.parse.urlparse(src if '//' in src else '//' + src).netloc
    except ValueError: host = ''
    return host or str(src)[:50]

def r2_manifests():
    tok = os.environ.get('CLOUDFLARE_API_TOKEN')
    if not tok: return None
    h = {'Authorization': 'Bearer ' + tok}
    def api(u): return json.loads(get_h(u, h))
    acct = api('https://api.cloudflare.com/client/v4/accounts')['result'][0]['id']
    base = f'https://api.cloudflare.com/client/v4/accounts/{acct}/r2/buckets/torah-world-data/objects'
    keys = []; cur = None
    while True:
        d = api(f'{base}?prefix=manifest/&per_page=1000' + (f'&cursor={cur}' if cur else ''))
        keys += [o['key'] for o in d['result']]; ri = d.get('result_info') or {}
        cur = ri.get('cursor')
        if not ri.get('is_truncated'): break
    def one(k):
        try: return json.loads(get_h(base + '/' + urllib.parse.quote(k, safe='/'), h))
        except Exception: return None
    with cf.ThreadPoolExecutor(8) as ex: return [m for m in ex.map(one, keys) if m]

def get_h(url, h, tries=6):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=120) as r: return r.read()
        except Exception as e:
            err = e; time.sleep(min(30, 2 ** i))
    raise RuntimeError(str(err))

def cmd_analyze(a):
    meta = json.load(open(os.path.join(a.cache, 'versions.json')))
    rows = []
    for b in books_list():
        m = meta.get(b['json_url'], {})
        lic = m.get('license'); n = norm(lic)
        rows.append(dict(title=b['title'], lang=b['language'], version=b['versionTitle'], cats=b['categories'], license_raw=lic, license=n,
                         source=m.get('versionSource'), priority=m.get('priority'), status=m.get('status'), error=m.get('error'),
                         publisher=publisher_of(m.get('versionSource'), b['versionTitle'])))
    json.dump(rows, open(os.path.join(a.cache, 'rows.json'), 'w'), ensure_ascii=False)
    print('versions', len(rows), 'errors', sum(1 for r in rows if r['error']))
    he = collections.defaultdict(list)
    for r in rows:
        if r['lang'] == 'Hebrew': he[r['title']].append(r)
    allowed_titles = {t for t, vs in he.items() if any(v['license'] for v in vs)}
    print('Hebrew titles', len(he), 'with allowed version', len(allowed_titles))
    # already imported
    mans = r2_manifests()
    imported = set(); attached = set()
    if mans:
        for m in mans:
            if m.get('book'): imported.add(m['book'])
            for c in m.get('commentaries') or []:
                if c.get('title'): attached.add(c['title']); imported.add(c['title'])
        print('manifests', len(mans), 'imported books', len(imported), 'attached commentary titles', len(attached))
    else:
        print('no R2 token: using catalog + content_c titles only')
        cat = json.loads(get(SITE + '/api/catalog'))['books']
        imported = {b['title'] for b in cat}
        imported |= set(json.load(open(os.path.join(ROOT, 'docs', 'content_c', 'titles.json'))))
    try: imported |= {b['title'] for b in json.loads(get(SITE + '/api/catalog'))['books']}   # live catalog too (manifests of core books are not all keyed by 'book')
    except Exception as e: print('catalog fetch failed', e)
    json.dump(dict(imported=sorted(imported), attached=sorted(attached)), open(os.path.join(a.cache, 'imported.json'), 'w'), ensure_ascii=False)
    if a.out: analyze_titles(a, rows, he, allowed_titles, imported)


# ---------------------------------------------------------------- content D: titles + license review
IMPORT_CATS = ('Midrash', 'Halakhah', 'Tanakh', 'Mishnah', 'Talmud')   # categories that scripts/import_more_b.py reads
# parents whose commentaries attach after re-importing the parent with the name-tolerant matcher (verified by local runs, see docs/reports/content-d.md)
REIMPORT_PARENTS = ["Mishneh Torah, The Sanhedrin and the Penalties within Their Jurisdiction", "Mishneh Torah, Vessels of the Sanctuary and Those Who Serve Therein",
                    "Mishneh Torah, Forbidden Intercourse", "Mishneh Torah, Inheritances", "Mishneh Torah, Levirate Marriage and Release", "Mishnah Ta'anit"]

# allowed by Sefaria's license field but held back from import: the only allowed version is a 1989-95 critical edition (Machon Yerushalayim)
# whose editorial copyright is not clarified (see docs/reports/license-review.md, group 'allowed but inconsistent')
HOLD = ['Gur Aryeh on Bamidbar', 'Gur Aryeh on Bereishit', 'Gur Aryeh on Devarim', 'Gur Aryeh on Shemot', 'Gur Aryeh on Vayikra']

def nz(s): return re.sub(r'[^a-z0-9]', '', re.sub(r'\bthe\b', '', s.lower()))

def place_title(cats):
    """-> (cat, cat_en, group, secword) like docs/content_c/titles.json"""
    c0 = cats[0]; c1 = cats[1] if len(cats) > 1 else ''
    if c0 == 'Halakhah':
        if c1 == 'Mishneh Torah': return 'halakhah', 'Halakhah', 'Mishneh Torah Commentaries', ('פרק', 'Chapter')
        if c1 == 'Shulchan Arukh': return 'halakhah', 'Halakhah', 'Shulchan Arukh Commentaries', ('סימן', 'Siman')
        if c1 == 'Commentary': return 'halakhah', 'Halakhah', 'Halakhah Commentaries', ('סימן', 'Siman')
        return 'halakhah', 'Halakhah', 'Halakhah (other)', ('סימן', 'Siman')
    if c0 == 'Tanakh': return 'tanakh', 'Tanakh', 'Mefarshim', ('פרק', 'Chapter')
    if c0 == 'Mishnah': return 'mishnah', 'Mishnah', 'Mefarshim', ('פרק', 'Chapter')
    if c0 == 'Midrash':
        return ('midrash', 'Midrash', 'Midrash Halakhah', ('פרשה', 'Section')) if c1 == 'Halakhah' else ('midrash', 'Midrash', 'Midrash Aggadah', ('פרשה', 'Section'))
    if c0 == 'Talmud': return 'bavli', 'Talmud', 'Commentaries', ('פרק', 'Chapter')
    return None

def analyze_titles(a, rows, he, allowed_titles, imported):
    os.makedirs(a.out, exist_ok=True)
    inorm = {nz(t) for t in imported}
    rem = sorted(t for t in allowed_titles if t not in imported)
    cats = {t: he[t][0]['cats'] for t in he}
    out = {}; skipped_ref = []; attach = []
    reparents = {nz(t) for t in REIMPORT_PARENTS}
    for t in rem:
        if t in HOLD: continue
        pl = place_title(cats[t])
        if pl is None: skipped_ref.append(t); continue
        parent = t.split(' on ', 1)[1] if ' on ' in t else None
        if parent and any(nz(' on '.join(t.split(' on ')[i:])) in reparents for i in range(1, t.count(' on ') + 1)):
            attach.append(t); continue
        out[t] = dict(cat=pl[0], cat_en=pl[1], group=pl[2], sw=list(pl[3]))
    ovp = os.path.join(a.out, 'license_overrides.json')   # reviewed groups (Wikisource): titles that become importable
    for o in (json.load(open(ovp)) if os.path.exists(ovp) else []):
        t = o['title']; pl = place_title(cats[t])
        if t not in imported and pl and t != 'Sifra': out[t] = dict(cat=pl[0], cat_en=pl[1], group=pl[2], sw=list(pl[3]))   # Sifra is already in the 'tannaitic' family
    tp = os.path.join(a.out, 'titles.json')   # titles.json only grows: titles imported by an earlier run stay listed (it is the record of what content D imported)
    if os.path.exists(tp): out = {**json.load(open(tp)), **out}
    json.dump(out, open(os.path.join(a.out, 'titles.json'), 'w'), ensure_ascii=False, indent=0, sort_keys=True)
    if os.path.exists(os.path.join(a.out, 'extra_lists.json')): attach = sorted(set(attach) | set(json.load(open(os.path.join(a.out, 'extra_lists.json')))['attach_after_reimport']))
    json.dump(dict(reimport_parents=REIMPORT_PARENTS, attach_after_reimport=attach, not_imported_reference_or_other_categories=skipped_ref), open(os.path.join(a.out, 'extra_lists.json'), 'w'), ensure_ascii=False, indent=1)
    print('standalone to import:', len(out), '| attach by re-importing parents:', len(attach), '| left out (Reference etc.):', len(skipped_ref))
    license_review(a, rows)

def pub_group(r):
    p = r['publisher']
    if p in ('www.nli.org.il', 'beta.nli.org.il', 'web.nli.org.il'): return 'National Library of Israel (NLI scans)'
    if p in ('Koren', 'korenpub.co.il'): return 'Koren / William Davidson (Steinsaltz)'
    if p in ('Chabad', 'kehot.com', 'store.kehotonline.com'): return 'Chabad / Kehot'
    if p in ('www.talmud.de', 'talmud.de'): return 'talmud.de (German translations)'
    if p in ('translate.google.com', 'Translate.google.com', 'Gemini 3.5 pro'): return 'Machine translation (Google / AI)'
    if r['lang'] == 'English' and 'Sefaria Community' in (r['version'] or ''): return 'Sefaria (own/community)'
    return p

def license_review(a, rows):
    ok = lambda r: r['license'] is not None
    groups = collections.defaultdict(lambda: dict(versions=[], lic=collections.Counter(), titles=set()))
    for r in rows:
        if ok(r): continue
        g = groups[(r['lang'], pub_group(r))]; g['versions'].append(r); g['lic'][str(r['license_raw'])] += 1; g['titles'].add(r['title'])
    out_groups = []
    for (lang, pub), g in sorted(groups.items(), key=lambda x: -len(x[1]['versions'])):
        out_groups.append(dict(language=lang, group=pub, versions=len(g['versions']), titles=len(g['titles']), license_values=dict(g['lic']),
                               examples=[dict(title=r['title'], version=r['version'], source=r['source']) for r in g['versions'][:6]],
                               all=[[r['title'], r['version'], r['license_raw'], r['source']] for r in g['versions']]))
    # allowed versions that look inconsistent
    RESTRICTED_PUB = ('Koren', 'korenpub', 'steinsaltz', 'kehot', 'chabad', 'amazon', 'ktav.com', 'israelbookshop', 'judaicaplace', 'maggid', 'artscroll', 'mesorah', 'feldheim', 'oz vehadar', 'oz veh')
    flagged = []
    for r in rows:
        if not ok(r): continue
        src = r['source'] if isinstance(r['source'], str) else ''; vt = (r['version'] or '')
        why = []
        if not src.strip() or src.strip().lower() in ('no source specified', 'not available', 'unknown', 'here', 'book', 'none'): why.append('no usable source line')
        elif not re.search(r'https?://|www\.|\.(com|org|il|net|edu|pl|cz|ca|nl|ru)\b', src, re.I) and len(src) > 3: why.append('source line is not a URL / citation of a source')
        low = (src + ' ' + vt).lower()
        if any(k.lower() in low for k in RESTRICTED_PUB) and r['license'] in ('Public Domain', 'CC0', 'CC-BY', 'CC-BY-SA'): why.append('commercial publisher in source but license more permissive than CC-BY-NC')
        yrs = [int(y) for y in re.findall(r'\b(19[3-9]\d|20[0-3]\d)\b', vt + ' ' + src)]
        if yrs and r['license'] == 'Public Domain' and max(yrs) >= 1960: why.append(f'claims Public Domain but edition/source mentions year {max(yrs)}')
        if r['license_raw'] == 'PD': why.append("license written 'PD' (normalised to Public Domain by the importer)") if False else None
        if r['publisher'] == 'Wikisource' and r['license'] in ('CC-BY-NC',): why.append('Wikisource text is CC BY-SA; NC variant is stricter than needed (kept)')
        if why: flagged.append(dict(title=r['title'], language=r['lang'], version=vt, license=r['license_raw'], source=src, why=why))
    cnt = collections.Counter((r['lang'], str(r['license_raw'])) for r in rows)
    data = dict(generated=datetime_now(), allowed=sorted(set(ALLOWED.values())), counts={f'{l}|{k}': v for (l, k), v in sorted(cnt.items())}, groups=out_groups, allowed_but_inconsistent=flagged)
    json.dump(data, open(os.path.join(a.cache, 'license-review.raw.json'), 'w'), ensure_ascii=False)
    print('groups', len(out_groups), 'flagged allowed-but-inconsistent', len(flagged))

def datetime_now():
    import datetime
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d')

def vclass(v):
    v = (v or '').upper()
    return 'SAFE' if v.startswith('SAFE') else 'ASK' if v.startswith('ASK') else 'NOT ALLOWED'

def cmd_report(a):
    """merge docs/content_d/license-review.raw.json + license_verdicts.json -> license-review.json and docs/reports/license-review.md"""
    d = os.path.join(ROOT, 'docs', 'content_d')
    raw = json.load(open(os.path.join(a.cache, 'license-review.raw.json'))); V = json.load(open(os.path.join(d, 'license_verdicts.json')))
    ovk = {(o['title'], o['version']) for o in json.load(open(os.path.join(d, 'license_overrides.json')))}
    extra = []
    for g in raw['groups']:   # versions cleared by the review become their own SAFE group
        if g['language'] == 'Hebrew' and g['group'] == 'Wikisource':
            hit = [r for r in g['all'] if (r[0], r[1]) in ovk]
            if hit:
                g['all'] = [r for r in g['all'] if (r[0], r[1]) not in ovk]; g['versions'] = len(g['all']); g['titles'] = len({r[0] for r in g['all']})
                g['examples'] = [e for e in g['examples'] if (e['title'], e['version']) not in ovk] or g['examples'][:1]
                extra.append(dict(language='Hebrew', group='Wikisource (reviewed: pre-1900 works, imported)', versions=len(hit), titles=len(hit), license_values={'unknown': len(hit)},
                                  examples=[dict(title=r[0], version=r[1], source=r[3]) for r in hit], all=hit))
    raw['groups'] += extra
    tail = V['default_long_tail']; groups = []; tot = collections.Counter(); tit = collections.defaultdict(set)
    for g in raw['groups']:
        v = V['groups'].get(f"{g['language']}|{g['group']}")
        if g['group'].startswith('Wikisource (reviewed'):
            v = dict(verdict='SAFE', sources=V['groups']['Hebrew|Wikisource']['sources'], why='Cleared: Hebrew Wikisource text is CC BY-SA 4.0 and these are pre-1900 editions of long-dead authors (Sifra Venice 1545, Malbim Ayelet HaShachar, Targum Sheni on Esther Berlin 1898, Shulchan Arukh Introduction Venice 1565). Imported with attribution; label stored per version.')
        if v is None and g['group'] == 'Sefaria (own/community)': v = V['groups'].get('Hebrew|Sefaria (own/community)')
        e = dict(g); e['researched'] = bool(v)
        e['verdict'] = (v or tail)['verdict']; e['why'] = (v or tail)['why']
        if v: e['sources'] = v['sources']; e['request'] = v.get('request')
        e['class'] = vclass(e['verdict']); groups.append(e)
        tot[(g['language'], e['class'])] += g['versions']; tit[(g['language'], e['class'])] |= {x[0] for x in g['all']}
    out = dict(raw, policy=V['policy'], allowed_notes=V['allowed_notes'], groups=groups,
               verdict_counts={f'{l}|{c}': dict(versions=n, titles=len(tit[(l, c)])) for (l, c), n in sorted(tot.items())},
               overrides=json.load(open(os.path.join(d, 'license_overrides.json'))))
    json.dump(out, open(os.path.join(d, 'license-review.json'), 'w'), ensure_ascii=False, indent=0)
    L = ['# License review (content D)', '', f"Generated {raw['generated']} by `scripts/audit_licenses.py` from Sefaria's official export (`books.json` + range-read of every version file, 11,764 versions). Machine-readable: `docs/content_d/license-review.json` (every skipped version is listed there). Not legal advice: it is research on what each publisher published; where a site blocked automated fetches (HTTP 403) that is stated and nothing is guessed.", '',
         '## Rule used', '', V['policy']['reading'], '']
    for sct in V['policy']['sources']:
        L.append(f"- {sct['url']} - checked {sct['checked']} - {sct['status']}")
        for q in sct['quotes']: L.append(f'  - "{q}"')
    L += ['', '## Counts', '', '| Language | License value | Versions |', '|---|---|---|']
    for k, v in raw['counts'].items(): L.append('| ' + ' | '.join(k.split('|')) + f' | {v} |')
    L += ['', '## Verdicts (skipped / unclear versions, by group)', '', '| Language | Verdict | Versions | Titles |', '|---|---|---|---|']
    for k, v in out['verdict_counts'].items(): L.append('| ' + ' | '.join(k.split('|')) + f" | {v['versions']} | {v['titles']} |")
    L += ['', 'SAFE = importable now (done for 4 titles), ASK = permission/clarification needed (request text drafted), NOT ALLOWED = no basis to use. Titles are counted once per verdict class (a title can have several versions).', '', '## Researched groups', '']
    for g in groups:
        if not g['researched']: continue
        L += [f"### {g['language']} - {g['group']}  -  {g['versions']} versions, {g['titles']} titles  -  **{g['verdict']}**", '',
              f"License values: {g['license_values']}", '', g['why'], '', 'Examples: ' + '; '.join(f"{e['title']} [{e['version'][:40]}]" for e in g['examples'][:4]), '', 'What the source says:']
        for sct in g['sources']:
            L.append(f"- {sct['url']} - checked {sct['checked']} - {sct['status']}")
            for q in sct['quotes']: L.append(f'  - "{q}"')
        if g.get('request'): L += ['', 'Draft permission request:', '', '> ' + g['request'].replace('\n', '\n> '), '']
        L.append('')
    L += ['## Long tail (not individually researched): default verdict NOT ALLOWED', '', tail['why'], '', '| Language | Group / source | Versions | Titles | License values | Example |', '|---|---|---|---|---|---|']
    for g in groups:
        if g['researched']: continue
        ex = g['examples'][0]; L.append(f"| {g['language']} | {g['group']} | {g['versions']} | {g['titles']} | {g['license_values']} | {ex['title']} [{ex['version'][:30]}] |")
    L += ['', '## Allowed versions that look inconsistent', '', f"{len(raw['allowed_but_inconsistent'])} versions are 'allowed' by their license field but flagged (full list in the JSON):", '']
    cc = collections.Counter(w.split(' year ')[0] for f in raw['allowed_but_inconsistent'] for w in f['why'])
    for k, v in cc.most_common(): L.append(f'- {k}: {v}')
    L.append('')
    for k, v in V['allowed_notes'].items(): L.append(f'- **{k}**: {v}')
    L += ['', '## Decisions taken', '', '- Imported newly because research proved the basis: 4 Hebrew Wikisource works (see overrides in `docs/content_d/license_overrides.json`).', '- Everything else unclear stays skipped; nothing from ASK groups was imported.', '- The per-book Sources & licenses panel shows the license string stored per version; overridden versions show the full label (Wikisource CC-BY-SA 4.0 + Sefaria field unknown).', '']
    open(os.path.join(ROOT, 'docs', 'reports', 'license-review.md'), 'w').write('\n'.join(L))
    print(out['verdict_counts'])

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['fetch', 'analyze', 'report']); ap.add_argument('--cache')
    ap.add_argument('--threads', type=int, default=24); ap.add_argument('--out')
    a = ap.parse_args()
    if a.cmd == 'fetch': cmd_fetch(a)
    elif a.cmd == 'report': cmd_report(a)
    else:
        cmd_analyze(a)
