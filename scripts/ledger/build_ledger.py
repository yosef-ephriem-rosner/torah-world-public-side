#!/usr/bin/env python3
"""Legal ledger: one row per text version used on the site (book base + every attached commentary) with its license, source and what that license allows,
plus the list of skipped (not used) versions, plus dated copies of the license texts. Built from the live site's catalog + per-book manifests
(manifests are what the importer wrote at import time) and the Sefaria-Export commit that is current today.
Output (docs/ledger/): ledger.csv, ledger.json, skipped.csv, summary.md, licenses/<name>.txt + licenses/INDEX.json (sha256 + url + retrieved date), SHA256SUMS.
Run: python3 scripts/ledger/build_ledger.py [--out docs/ledger]   (re-run whenever books are added; keep every dated run in git)"""
import argparse, csv, datetime, hashlib, json, os, re, subprocess, sys, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
BASE = 'https://torah-world.yosefrosner39.workers.dev'
UA = {'User-Agent': 'Mozilla/5.0 tw-ledger'}
# what each license allows for a free, large-scale, non-commercial site (see docs/LICENSE_GUIDE.md); None = unknown / needs permission
RULES = {
 'public-domain': dict(commercial=True, edits=True, share_alike=False, attribution=False),
 'cc0':           dict(commercial=True, edits=True, share_alike=False, attribution=False),
 'cc-by':         dict(commercial=True, edits=True, share_alike=False, attribution=True),
 'cc-by-sa':      dict(commercial=True, edits=True, share_alike=True,  attribution=True),
 'cc-by-nc':      dict(commercial=False, edits=True, share_alike=False, attribution=True),
 'cc-by-nc-sa':   dict(commercial=False, edits=True, share_alike=True,  attribution=True),
 'gnu-fdl':       dict(commercial=True, edits=True, share_alike=True,  attribution=True),   # also: full license text + the notices and kept sections of the source
 'cc-by-nd':      dict(commercial=True, edits=False, share_alike=False, attribution=True),
 'cc-by-nc-nd':   dict(commercial=False, edits=False, share_alike=False, attribution=True),
}
LIC_URLS = {
 'gnu-fdl-1.3': 'https://www.gnu.org/licenses/fdl-1.3.txt', 'pninim-license': 'https://gitlab.com/pninim.org/pninim/-/raw/master/LICENSE',
 'cc-by-4.0': 'https://creativecommons.org/licenses/by/4.0/legalcode.txt', 'cc-by-sa-4.0': 'https://creativecommons.org/licenses/by-sa/4.0/legalcode.txt',
 'cc-by-nc-4.0': 'https://creativecommons.org/licenses/by-nc/4.0/legalcode.txt', 'cc-by-nc-sa-4.0': 'https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.txt',
 'cc-by-nc-nd-4.0': 'https://creativecommons.org/licenses/by-nc-nd/4.0/legalcode.txt', 'cc0-1.0': 'https://creativecommons.org/publicdomain/zero/1.0/legalcode.txt',
 'cc-by-nc-sa-2.5': 'https://creativecommons.org/licenses/by-nc-sa/2.5/legalcode', 'toratemet-copyrights': 'https://www.toratemetfreeware.com/contents/copyrights2.html',
 'dicta-library-readme': 'https://raw.githubusercontent.com/Dicta-Israel-Center-for-Text-Analysis/Dicta-Library-Download/main/README.md', 'dicta-library-books': 'https://raw.githubusercontent.com/Dicta-Israel-Center-for-Text-Analysis/Dicta-Library-Download/main/books.json',
 'hebrew-wikisource-copyrights': 'https://he.wikisource.org/wiki/%D7%95%D7%99%D7%A7%D7%99%D7%98%D7%A7%D7%A1%D7%98:%D7%96%D7%9B%D7%95%D7%99%D7%95%D7%AA_%D7%99%D7%95%D7%A6%D7%A8%D7%99%D7%9D', 'internet-archive-terms': 'https://archive.org/about/terms',
 'sefaria-developers-usage': 'https://developers.sefaria.org/docs/usage-of-our-name-and-logo', 'sefaria-developers-faq': 'https://developers.sefaria.org/docs/general-faq',
 'sefaria-export-license': 'https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/LICENSE.md',
}
def get(url, raw=False, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r: b = r.read()
            return b if raw else json.loads(b)
        except Exception as e:
            err = e
    raise err
def norm(l):
    l = re.sub(r'\s+', '-', (l or '').strip().lower()); l = re.sub(r'-\d\.\d$', '', l); return 'public-domain' if l == 'pd' else l
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default='docs/ledger'); a = ap.parse_args()
    os.makedirs(os.path.join(a.out, 'licenses'), exist_ok=True)
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    try: export_head = subprocess.run(['git', 'ls-remote', 'https://github.com/Sefaria/Sefaria-Export.git', 'HEAD'], capture_output=True, text=True, timeout=60).stdout.split()[0]
    except Exception: export_head = 'unknown'
    cat = get(BASE + '/api/catalog')['books']
    def one(b):
        try:
            raw = get(BASE + '/api/manifest?work=' + urllib.parse.quote(b['id']), raw=True); return b, json.loads(raw), sha(raw)
        except Exception as e: return b, None, str(e)
    rows, skipped, fails = [], [], []
    with ThreadPoolExecutor(8) as ex:
        for b, m, h in ex.map(one, cat):
            if m is None: fails.append((b['id'], h)); continue
            def add(role, who, t):
                lic = t.get('license') or ''; r = RULES.get(norm(lic.split(' (')[0]))
                rows.append({'book_id': b['id'], 'book': b.get('title'), 'category': b.get('cat'), 'role': role, 'commentator': who or '', 'title': t.get('title') or '', 'version': t.get('version') or '',
                    'license': lic.split(' (')[0] if lic.startswith('CC-BY-SA 4.0 (') else lic, 'license_note': lic if '(' in lic else '', 'source_url': t.get('source') or '', 'commercial_ok': '' if r is None else r['commercial'], 'edits_ok': '' if r is None else r['edits'],
                    'share_alike': '' if r is None else r['share_alike'], 'attribution_required': '' if r is None else r['attribution'], 'manifest_sha256': h, 'flag': ''})
            if m.get('base'): add('base', '', m['base'])
            for c in m.get('commentaries') or []:
                if c.get('versions'):                                  # manifests written by import_more_b: one entry per version used
                    for v in c['versions']: add('commentary', c.get('who'), {'title': c.get('title'), **v})
                else: add('commentary', c.get('who'), c)             # manifests written by import_export
            for s in m.get('skipped') or []: skipped.append({'book_id': b['id'], 'title': s.get('title'), 'version': s.get('version'), 'reason': s.get('reason'), 'manifest_sha256': h})
    # manifests written by some importers list commentaries without version/license; the per-section 'sources' block (what the site shows) has them -> scan those books' sections
    need = sorted({r['book_id'] for r in rows if r['role'] == 'commentary' and not r['license']}); bymap = {b['id']: b for b in cat}
    def sec_sources(job):
        bid, sec = job
        try: return bid, get(BASE + '/api/section?work=' + urllib.parse.quote(bid) + '&sec=' + urllib.parse.quote(str(sec))).get('sources') or {}
        except Exception: return bid, None
    jobs = [(bid, sec) for bid in need for sec in bymap[bid]['secs']]; found = {}; sfail = 0
    with ThreadPoolExecutor(12) as ex:
        for bid, src in ex.map(sec_sources, jobs):
            if src is None: sfail += 1; continue
            for c in src.get('commentary') or []: found.setdefault((bid, c.get('who'), c.get('title'), c.get('version'), c.get('license'), c.get('source')), 0); found[(bid, c.get('who'), c.get('title'), c.get('version'), c.get('license'), c.get('source'))] += 1
    rows = [r for r in rows if not (r['role'] == 'commentary' and not r['license'] and r['book_id'] in need)]
    for (bid, who, title, ver, lic, src), n in sorted(found.items(), key=lambda kv: tuple(str(x) for x in kv[0])):
        b = bymap[bid]; lic = lic or ''; r = RULES.get(norm(lic.split(' (')[0]))
        rows.append({'book_id': bid, 'book': b.get('title'), 'category': b.get('cat'), 'role': 'commentary', 'commentator': who or '', 'title': title or '', 'version': ver or '', 'license': lic, 'license_note': '', 'source_url': src or '',
                     'commercial_ok': '' if r is None else r['commercial'], 'edits_ok': '' if r is None else r['edits'], 'share_alike': '' if r is None else r['share_alike'], 'attribution_required': '' if r is None else r['attribution'], 'manifest_sha256': 'section-sources(' + str(n) + ' sections)'})
    FLAGS = {'fjms.genizah.org': 'REVIEW: source portal terms say research-only (see docs/reports/license-review.md)', 'mobile.tora.ws': 'REVIEW: source gives no license text', 'toratemetfreeware.com': 'Torat Emet page read 2026-12-25: CC BY-NC-SA 2.5 unless marked otherwise, notice at the head of the book; treat as non-commercial'}
    for r in rows:
        r['flag'] = next((v for k, v in FLAGS.items() if k in (r['source_url'] or '')), '')
        if not r['license']: r['flag'] = (r['flag'] + '; ' if r['flag'] else '') + 'REVIEW: no license recorded'
    # page photos of the original prints: one row per source of scans/<book>.json (needs CLOUDFLARE_API_TOKEN; without it the photo rows of the last run are kept)
    if os.environ.get('CLOUDFLARE_API_TOKEN'):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'links')); import r2
        def scan(b):
            try: return b, json.loads(r2.rest_get('scans/' + b + '.json'))
            except Exception as e: return b, str(e)
        keys = [k[6:-5] for k in r2.rest_list('scans/') if k.endswith('.json')]
        with ThreadPoolExecutor(4) as ex:
            for b, d in ex.map(scan, [k for k in keys if k in bymap]):
                if isinstance(d, str): fails.append((b + ' (photos)', d[:80])); continue
                n = sum(len(v) for v in (d.get('pages') or {}).values())
                for s in d.get('sources') or []:
                    lic = s.get('license') or ''; r = RULES.get(norm(lic)); c = bymap[b]
                    rows.append({'book_id': b, 'book': c.get('title'), 'category': c.get('cat'), 'role': 'page photos', 'commentator': '', 'title': f'{n} photos of the printed page', 'version': s.get('name') or '', 'license': lic, 'license_note': '', 'source_url': s.get('url') or '',
                                 'commercial_ok': '' if r is None else r['commercial'], 'edits_ok': '' if r is None else r['edits'], 'share_alike': '' if r is None else r['share_alike'], 'attribution_required': '' if r is None else r['attribution'], 'manifest_sha256': '', 'flag': '' if lic else 'REVIEW: no license recorded'})
    elif os.path.exists(os.path.join(a.out, 'ledger.csv')): rows += [{k: {'True': True, 'False': False}.get(v, v) for k, v in r.items()} for r in csv.DictReader(open(os.path.join(a.out, 'ledger.csv'), encoding='utf-8')) if r['role'] == 'page photos']
    # license texts (dated copies) + index
    idx = {}
    for name, url in LIC_URLS.items():
        try:
            b = get(url, raw=True); open(os.path.join(a.out, 'licenses', name + '.txt'), 'wb').write(b); idx[name] = {'url': url, 'sha256': sha(b), 'bytes': len(b), 'retrieved': now}
        except Exception as e: idx[name] = {'url': url, 'error': str(e)[:100], 'retrieved': now}
    json.dump(idx, open(os.path.join(a.out, 'licenses', 'INDEX.json'), 'w'), indent=1)
    cols = list(rows[0].keys())
    with open(os.path.join(a.out, 'ledger.csv'), 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
    with open(os.path.join(a.out, 'skipped.csv'), 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, ['book_id', 'title', 'version', 'reason', 'manifest_sha256']); w.writeheader(); w.writerows(skipped)
    from collections import Counter
    by = Counter((r['license'] or '(none)') for r in rows); nc = sum(1 for r in rows if r['commercial_ok'] is False); unk = sum(1 for r in rows if r['commercial_ok'] == '')
    json.dump({'generated': now, 'sefaria_export_head': export_head, 'site': BASE, 'books': len(cat), 'versions_used': len(rows), 'versions_skipped': len(skipped), 'manifest_failures': fails, 'section_fetch_failures': sfail, 'by_license': by, 'rows': rows}, open(os.path.join(a.out, 'ledger.json'), 'w'), ensure_ascii=False, indent=0)
    open(os.path.join(a.out, 'summary.md'), 'w').write(f"""# License ledger summary
Generated {now} from {BASE}. Sefaria-Export HEAD at generation time: `{export_head}`.
Books in catalog: {len(cat)}. Text versions used: {len(rows)}. Versions skipped (not used): {len(skipped)}. Manifests that failed to load: {len(fails)}. Section fetch failures during enrichment: {sfail}. Rows flagged for review: {sum(1 for r in rows if r['flag'])}.

| License | Versions used |
|---|---|
""" + '\n'.join(f'| {k} | {v} |' for k, v in by.most_common()) + f"""

* Versions that are **NonCommercial-only** (must be removed or re-licensed if the site ever takes ads, fees, or paid sponsorship): {nc}
* Versions with an **unrecognised/empty license** (need review): {unk}
See docs/LICENSE_GUIDE.md for what each license allows, docs/reports/license-review.md for the skipped/unclear groups.
""")
    lines = []
    for fn in sorted(os.listdir(a.out)):
        p = os.path.join(a.out, fn)
        if os.path.isfile(p) and fn != 'SHA256SUMS': lines.append(f'{sha(open(p, "rb").read())}  {fn}')
    open(os.path.join(a.out, 'SHA256SUMS'), 'w').write('\n'.join(lines) + '\n')
    print(len(cat), 'books;', len(rows), 'versions used;', len(skipped), 'skipped;', len(fails), 'manifest failures;', dict(by.most_common(8)), 'NC-only', nc, 'unknown', unk)
main()
