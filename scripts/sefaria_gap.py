#!/usr/bin/env python3
"""Gap analysis: Sefaria export vs. our catalog. Streams only books.json + first 3 KB of each version file (see audit_licenses.py fetch).
  python3 scripts/audit_licenses.py fetch --cache DIR
  python3 scripts/sefaria_gap.py --cache DIR      -> docs/research/sefaria_gap.{json,md}
Catalog = base books + commentary/title lists from docs/ledger/ledger.csv, docs/content_c|d/titles.json (live /api/catalog returned 403 from the sandbox)."""
import argparse, collections, csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit_licenses as A
ROOT = A.ROOT
ap = argparse.ArgumentParser(); ap.add_argument('--cache', required=True); a = ap.parse_args()
meta = json.load(open(os.path.join(a.cache, 'versions.json')))
rows = []
for b in A.books_list():
    m = meta.get(b['json_url'], {}); lic = m.get('license')
    rows.append(dict(title=b['title'], lang=b['language'], version=b['versionTitle'], cats=b['categories'], raw=lic, lic=A.norm(lic), source=m.get('versionSource')))
led = list(csv.DictReader(open(os.path.join(ROOT, 'docs/ledger/ledger.csv'))))
imported = {x['title'] for x in led if x['title']} | {x['book'] for x in led}
for f in ('content_c', 'content_d'): imported |= set(json.load(open(os.path.join(ROOT, 'docs', f, 'titles.json'))))
nz = A.nz; inorm = {nz(t) for t in imported}
used = {(x['title'], x['version']) for x in led}
in_cat = lambda t: t in imported or nz(t) in inorm
def fam(c):
    if c[0] == 'Tanakh' and len(c) > 1: return 'Tanakh/' + c[1]
    if c[0] in ('Halakhah', 'Midrash', 'Talmud', 'Mishnah', 'Kabbalah') and len(c) > 1: return c[0] + '/' + c[1]
    return c[0]
def lickey(r):
    raw = r['raw']; s = (raw or '').strip()
    if r['lic']: return r['lic']
    return s if s else 'unknown/empty'
# (1) translations for catalog books
tr = [r for r in rows if r['lang'] != 'Hebrew' and r['lic'] and in_cat(r['title'])]
bytitle = collections.defaultdict(list)
for r in tr: bytitle[r['title']].append(r)
def cnt(rs, k): return dict(collections.Counter(k(r) for r in rs).most_common())
tr_lang = cnt(tr, lambda r: r['lang']); tr_lic = cnt(tr, lambda r: r['lic'])
tr_fam = {}
for f in sorted({fam(r['cats']) for r in tr}):
    rs = [r for r in tr if fam(r['cats']) == f]
    tr_fam[f] = dict(titles=len({r['title'] for r in rs}), versions=len(rs), by_license=cnt(rs, lambda r: r['lic']), english_titles=len({r['title'] for r in rs if r['lang'] == 'English'}))
eng = [r for r in tr if r['lang'] == 'English']
eng_titles = {}
for t in {r['title'] for r in eng}:
    vs = sorted([r for r in eng if r['title'] == t], key=lambda r: A.RANK[r['lic']])
    eng_titles[t] = dict(family=fam(vs[0]['cats']), best_license=vs[0]['lic'], versions=[dict(version=v['version'], license=v['lic']) for v in vs])
cat_titles_total = len({t for t in {r['title'] for r in rows} if in_cat(t)})
# (2) Hebrew allowed not in catalog
he = collections.defaultdict(list)
for r in rows:
    if r['lang'] == 'Hebrew': he[r['title']].append(r)
he_allowed = {t for t, v in he.items() if any(x['lic'] for x in v)}
missing = sorted(t for t in he_allowed if not in_cat(t))
W = {'Tanakh': 10, 'Mishnah': 10, 'Talmud': 10, 'Halakhah': 9, 'Midrash': 9, 'Kabbalah': 8, 'Chasidut': 8, 'Jewish Thought': 8, 'Musar': 8, 'Liturgy': 8, 'Responsa': 7, 'Second Temple': 5}
miss = []
for t in missing:
    vs = [x for x in he[t] if x['lic']]; best = min(vs, key=lambda x: A.RANK[x['lic']]); c = best['cats']
    nonhe = [r for r in rows if r['title'] == t and r['lang'] == 'English' and r['lic']]
    score = W.get(c[0], 3) * 10 - A.RANK[best['lic']] * 2 + min(len(vs), 3) + (3 if nonhe else 0) + (5 if len(c) > 1 and c[1] == 'Commentary' else 0)
    miss.append(dict(title=t, family=fam(c), categories=c, best_license=best['lic'], best_version=best['version'], allowed_hebrew_versions=len(vs), allowed_english_versions=len(nonhe), score=score, source=best['source']))
miss.sort(key=lambda m: (-m['score'], m['title']))
miss_by_fam = {f: dict(titles=n) for f, n in collections.Counter(m['family'] for m in miss).most_common()}
miss_lic = collections.Counter(m['best_license'] for m in miss)
# missing versions: allowed Hebrew versions of catalog titles that are not used
extra_he = [r for r in rows if r['lang'] == 'Hebrew' and r['lic'] and in_cat(r['title']) and (r['title'], r['version']) not in used and r['title'] in {x['title'] for x in led}]
# (3) flags
fl = collections.Counter((r['lang'] == 'Hebrew' and 'Hebrew' or 'Other', lickey(r)) for r in rows if not r['lic'] or r['lic'] in ('CC-BY-NC', 'CC-BY-NC-SA'))
nc_rows = [r for r in rows if r['lic'] in ('CC-BY-NC', 'CC-BY-NC-SA')]
nd = [r for r in rows if 'nd' in (r['raw'] or '').lower().replace('-', ' ').split() or 'ND' in (r['raw'] or '').upper().split('-')]
unk = [r for r in rows if not r['lic']]
unk_in_cat = [r for r in unk if in_cat(r['title'])]
all_lic = cnt(rows, lickey)
flags = dict(raw_license_counts_all_versions=all_lic,
  nc_allowed_versions=len(nc_rows), nc_allowed_titles=len({r['title'] for r in nc_rows}), nc_in_catalog_translations=sum(1 for r in tr if r['lic'] in ('CC-BY-NC', 'CC-BY-NC-SA')),
  nc_missing_hebrew_titles=sum(1 for m in miss if m['best_license'].startswith('CC-BY-NC')),
  nd_versions=len(nd), nd_examples=[[r['title'], r['version'], r['raw']] for r in nd[:20]],
  unknown_or_other_versions=len(unk), unknown_in_catalog_titles=len(unk_in_cat), unknown_by_language=cnt(unk, lambda r: r['lang']),
  unknown_hebrew_only_titles_not_in_catalog=len({t for t, v in he.items() if not any(x['lic'] for x in v) and not in_cat(t)}))
top50 = miss[:50]
out = dict(generated=A.datetime_now(), export_versions_non_merged=len(rows), export_titles=len({r['title'] for r in rows}), catalog_titles_used_for_match=len(imported),
  catalog_source='ledger.csv + content_c/content_d titles (live /api/catalog blocked: HTTP 403)',
  english_layer=dict(allowed_translation_versions_for_catalog_books=len(tr), titles_with_any_translation=len(bytitle), titles_with_english=len(eng_titles), english_versions=len(eng),
    by_language=tr_lang, by_license=tr_lic, by_family=tr_fam, english_by_license=cnt(eng, lambda r: r['lic']), catalog_titles_in_export=cat_titles_total, english_titles=eng_titles),
  hebrew_missing=dict(allowed_hebrew_titles_in_export=len(he_allowed), missing_titles=len(missing), by_family=miss_by_fam, by_best_license=dict(miss_lic), top50=top50, all=miss),
  extra_allowed_hebrew_versions_of_catalog_titles=len(extra_he), flags=flags)
json.dump(out, open(os.path.join(ROOT, 'docs/research/sefaria_gap.json'), 'w'), ensure_ascii=False, indent=1)
T = lambda hdr, rs: ['| ' + ' | '.join(hdr) + ' |', '|' + '---|' * len(hdr)] + ['| ' + ' | '.join(str(x) for x in r) + ' |' for r in rs]
L = [f'# Sefaria export vs. catalog: gap report ({out["generated"]})', '',
 f'Source: `books.json` of Sefaria-Export ({len(rows)} non-merged versions, {out["export_titles"]} titles); `license` read from the first 3 KB of each version file (`scripts/audit_licenses.py fetch`, nothing else downloaded). Script: `scripts/sefaria_gap.py`.',
 'Allowed: Public Domain, CC0, CC-BY, CC-BY-SA, CC-BY-NC, CC-BY-NC-SA. **Catalog caveat:** the live `/api/catalog` returned HTTP 403 from the sandbox, so the catalog is reconstructed from `docs/ledger/ledger.csv` (1176 books, 5025 titles) plus `docs/content_c|d/titles.json`; re-run the script when the live catalog is reachable. Title matching is exact or punctuation/"the"-insensitive.', '',
 '## 1. English / other-language layer for catalog books', '',
 f'* Allowed non-Hebrew versions for catalog titles: **{len(tr)}** across **{len(bytitle)}** titles; English: **{len(eng)}** versions across **{len(eng_titles)}** titles.',
 f'* Catalog titles found in the export: {cat_titles_total}.', '', '### By license', ''] + T(['License', 'All languages', 'English'], [[k, v, out['english_layer']['english_by_license'].get(k, 0)] for k, v in tr_lic.items()]) + ['', '### By language', ''] + T(['Language', 'Versions'], list(tr_lang.items())) + ['', '### By family', ''] + T(['Family', 'Titles', 'Versions', 'English titles', 'By license'], [[f, d['titles'], d['versions'], d['english_titles'], ', '.join(f'{k} {v}' for k, v in d['by_license'].items())] for f, d in sorted(tr_fam.items(), key=lambda x: -x[1]['versions'])]) + ['', 'Per-title English versions are in the JSON (`english_layer.english_titles`).', '',
 '## 2. Hebrew titles with an allowed license, not in the catalog', '',
 f'* Hebrew titles in export with at least one allowed version: **{len(he_allowed)}**; not in catalog: **{len(missing)}**. Further allowed Hebrew versions of already-catalogued titles not used in the ledger: {len(extra_he)}.', '', '### By family', ''] + T(['Family', 'Missing titles'], [[f, d['titles']] for f, d in miss_by_fam.items()]) + ['', '### By best license', ''] + T(['License', 'Titles'], list(miss_lic.items())) + ['', '### Top 50 most valuable missing titles', '(score: category weight, license openness, number of allowed versions, English available, commentary bonus)', ''] + T(['#', 'Title', 'Family', 'Best license', 'He versions', 'En versions'], [[i + 1, m['title'], m['family'], m['best_license'], m['allowed_hebrew_versions'], m['allowed_english_versions']] for i, m in enumerate(top50)]) + ['', 'Full list: JSON `hebrew_missing.all`.', '',
 '## 3. Flags (NC / ND / unknown)', ''] + T(['Raw license value (all versions)', 'Versions'], list(all_lic.items())) + ['',
 f'* CC-BY-NC / -NC-SA are allowed but must go if the site takes money: {len(nc_rows)} versions / {flags["nc_allowed_titles"]} titles; {flags["nc_in_catalog_translations"]} of them are catalog translations; {flags["nc_missing_hebrew_titles"]} missing Hebrew titles have NC as best license.',
 f'* ND versions (not allowed): {len(nd)}.', f'* Unknown/empty/other (not allowed): {len(unk)} versions ({len(unk_in_cat)} on catalog titles); Hebrew-only-unknown titles not in catalog: {flags["unknown_hebrew_only_titles_not_in_catalog"]}.', '* Not legal advice; see docs/reports/license-review.md for the per-publisher verdicts (ASK/NOT ALLOWED groups still apply to titles listed above whose allowed version is flagged there).']
open(os.path.join(ROOT, 'docs/research/sefaria_gap.md'), 'w').write('\n'.join(L) + '\n')
print(json.dumps({k: out[k] for k in ('export_versions_non_merged',)}), len(tr), len(bytitle), len(eng), len(eng_titles), len(he_allowed), len(missing), len(extra_he), len(nd), len(unk), len(nc_rows)); print(tr_lic, dict(miss_lic))
