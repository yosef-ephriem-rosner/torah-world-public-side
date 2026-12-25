#!/usr/bin/env python3
"""Import seforim from the Dicta library (machine-read text, CC BY-SA 4.0) as our section files. Writes files only; nothing is uploaded here.

  python3 scripts/dicta/import_dicta.py --out out [--max-year 1929] [--only name,name] [--all]
Source list: github.com/Dicta-Israel-Center-for-Text-Analysis/Dicta-Library-Download (books.json; one zip of page texts per volume).
Default choice = base seforim's mefarshim: Tanakh, Mishnah, Yerushalmi, Gemara, Rambam, Shulchan Aruch. --all takes the other categories too; --categories "Jewish Thought and Ethics|Derashot (Homilies)" takes only those named.
Held back: volumes printed after --max-year (the edition may have a living rights holder) and titles the site already has (listed in report.json).
One section = one printed page, numbered as in Dicta's file. Holy names are rewritten here and checked again after writing.
Then: scripts/upload_pack.py <out>  (this publishes: catalog/dicta.json makes the books visible)."""
import argparse, collections, datetime, io, json, os, re, sys, time, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, os.path.join(ROOT, 'divine_name'))
import names  # noqa: E402
UA = {'User-Agent': 'TorahWorldBot/1.0 (nonprofit)'}
LIST = 'https://raw.githubusercontent.com/Dicta-Israel-Center-for-Text-Analysis/Dicta-Library-Download/main/books.json'
CATALOG = 'https://torah-world.yosefrosner39.workers.dev/api/catalog'
def get(u, tries=5):
    for i in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
        except Exception:
            if i == tries - 1: raise
            time.sleep(2 ** i)
g = lambda x, k: str(x.get(k) or '').strip()
SKIP = json.load(open(os.path.join(ROOT, '..', 'docs', 'gaps', 'dicta_skip.json'), encoding='utf-8'))      # volumes whose work is on the site as typed text
he = lambda s: re.sub(r'[^א-ת]', '', s)
def place(x):
    """-> (id prefix, catalog category, group) or None when it is not one of the owner's priority families"""
    c, s = g(x, 'categoryEnglish'), g(x, 'subcategoryEnglish')
    if s.startswith('Mishna') or s.startswith('Pirkei Avot'): return 'mishnah', 'Mishnah', 'Mefarshim'
    if s.startswith('Yerushalmi'): return 'yerushalmi', 'Yerushalmi', 'Mefarshim'
    if c == 'Rambam': return 'halakhah', 'Halakhah', 'Mishneh Torah Commentaries'
    if s.startswith('Commentaries on the S"A'): return 'halakhah', 'Halakhah', 'Shulchan Arukh Commentaries'
    if c == 'Talmud and Commentaries': return 'bavli', 'Talmud', 'Rishonim' if s == 'Rishonim' else 'Commentaries'
    if c == 'Tanakh and Commentaries': return 'tanakh', 'Tanakh', 'Mefarshim'
OTHER = {'Responsa': ('responsa', 'Responsa', 'Acharonim'), 'Halakha and Minhaggim': ('halakhah', 'Halakhah', 'Halakhah Acharonim'), 'Chassidut': ('chasidut', 'Chasidut', 'Other Chasidut Works'),
         'Kabbala': ('kabbalah', 'Kabbalah', 'Other'), 'Jewish Thought and Ethics': ('musar', 'Musar', 'Other'), 'Derashot (Homilies)': ('jewishthought', 'Jewish Thought', 'Derashot'), 'General Topics': ('reference', 'Reference', 'Other'), 'Rabbinic Literature': ('mishnah', 'Mishnah', 'Mefarshim'), 'Miscellaneous': ('reference', 'Reference', 'Other')}
def other(x):
    if g(x, 'categoryEnglish') == 'Jewish Thought and Ethics' and 'מוסר' not in g(x, 'subcategory'): return 'jewishthought', 'Jewish Thought', 'Rishonim' if 'ראשונ' in g(x, 'subcategory') else 'Acharonim'
    return OTHER.get(g(x, 'categoryEnglish'))
def year(x):
    m = re.search(r'1[4-9]\d\d|20\d\d', g(x, 'printYear')); return int(m.group()) if m else None
def slug(x):
    s = re.sub(r'[^a-z0-9]+', '-', re.sub(r"['’`\"]", '', g(x, 'displayNameEnglish') or g(x, 'fileName')).lower()).strip('-'); return 'dicta-' + (s[:80].strip('-') or re.sub(r'\W+', '-', g(x, 'fileName'))[:60])

def one(job):
    x, (pre, cat, group), sl, out = job; bid, work = f'{pre}-{sl}', f'{pre}/{sl}'; url = urllib.parse.quote(x['textFileURL'], safe=':/()=%')
    z = zipfile.ZipFile(io.BytesIO(get(url))); od = os.path.join(out, 'sections', work); os.makedirs(od, exist_ok=True); secs, words, cnt = [], 0, names.NEW()
    title, h = g(x, 'displayNameEnglish') or sl, g(x, 'displayName'); lic = 'CC-BY-SA'; src = 'https://library.dicta.org.il'
    ver = f"Dicta library, machine-read from the print of {g(x, 'printLocationEnglish') or '?'} {g(x, 'printYear')}; may contain errors"
    for n in sorted((n for n in z.namelist() if n.endswith('.txt')), key=lambda n: int(re.findall(r'(\d+)\D*$', n[:-4] or '0')[-1]) if re.findall(r'(\d+)\D*$', n[:-4]) else 0):
        t = z.read(n).decode('utf-8', 'replace').replace('\ufeff', ''); t = re.sub(r'<[^>]*>|\*\*|\$\$[^$\n]{0,40}\$\$', '', t).replace('<', '‹').replace('>', '›')
        seg = [re.sub(r'\s+', ' ', l).strip() for l in t.split('\n')]; seg = [names.rewrite(l)[0] for l in seg if len(re.sub(r'[^א-ת]', '', l)) > 1]
        if sum(map(len, seg)) < 25: continue
        m = re.findall(r'(\d+)\D*$', n[:-4]); sid = str(int(m[-1])) if m else str(len(secs) + 1)
        if sid in secs: sid = f'{sid}-{len(secs)}'
        secs.append(sid); words += sum(len(l.split()) for l in seg)
        json.dump({'schema': 1, 'work': work, 'sec': sid, 'book': title, 'kind': 'mishnah', 'others': [{'name': 'Dicta library', 'url': src}, {'name': 'HebrewBooks (scans)', 'url': 'https://hebrewbooks.org/'}],
                   'text': {'version': ver, 'license': lic, 'source': src, 'segments': seg}, 'commentary': []}, open(os.path.join(od, sid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    if not secs: raise ValueError('no text')
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'); h = names.rewrite(h)[0]
    entry = {'id': bid, 'title': title, 'he': h, 'cat': cat, 'group': group, 'order': 9200, 'type': 'mishnah', 'secs': secs, 'secWord': 'עמוד', 'secWordEn': 'Page', 'commentaries': 0, 'base_license': lic, 'author': names.rewrite(g(x, 'author'))[0], 'generated': now}
    os.makedirs(os.path.join(out, 'manifest'), exist_ok=True)
    json.dump({'id': bid, 'work': work, 'family': 'dicta', 'book': title, 'catalog_entry': entry, 'sections': len(secs), 'base': {'version': ver, 'license': lic, 'source': src}, 'commentaries': [], 'skipped': [], 'generated': now,
               'note': 'Text from the Dicta library (https://library.dicta.org.il), CC BY-SA 4.0. Changes: holy names written in changed form, split into pages. Adapted copies must keep this license.'}, open(os.path.join(out, 'manifest', bid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return entry, words

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--max-year', type=int, default=1929); ap.add_argument('--only', default=''); ap.add_argument('--all', action='store_true'); ap.add_argument('--categories', default=''); ap.add_argument('--threads', type=int, default=4); a = ap.parse_args()
    B = json.loads(get(LIST)); C = json.loads(get(CATALOG))['books']; have = {he(b.get('he') or ''): b['id'] for b in C}; have.pop('', None); ids = {b['id'] for b in C}
    jobs, held, dup, used = [], [], [], set()
    for x in B:
        p = (None if a.categories else place(x)) or (other(x) if a.all or g(x, 'categoryEnglish') in a.categories.split('|') else None)
        if not p or (a.only and x['fileName'] not in a.only.split(',')): continue
        if x['fileName'] in SKIP: dup.append([g(x, 'displayName'), SKIP[x['fileName']]]); continue
        y = year(x)
        if y is None or y > a.max_year: held.append([g(x, 'displayName'), g(x, 'author'), g(x, 'printYear')]); continue
        if he(g(x, 'displayName')) in have: dup.append([g(x, 'displayName'), have[he(g(x, 'displayName'))]]); continue
        s = slug(x); k = 2
        part = lambda q: he(q.replace('חלק', ''))
        if a.categories and any(part(q) == part(g(x, 'displayName')) for q in (b.get('he') or '' for b in C)): dup.append([g(x, 'displayName'), 'same work, other name form']); continue
        if a.categories and any(i.endswith('-' + s) for i in ids): dup.append([g(x, 'displayName'), s]); continue
        while (p[0], s) in used or f'{p[0]}-{s}' in ids: s = f'{slug(x)}-{k}'; k += 1
        used.add((p[0], s)); jobs.append((x, p, s, a.out))
    print(len(jobs), 'volumes to import,', len(held), 'held (print year),', len(dup), 'already on the site', flush=True); ok, bad = [], []
    def run(j):
        try: ok.append(one(j))
        except Exception as e: bad.append([g(j[0], 'displayName'), repr(e)[:150]])
        if (len(ok) + len(bad)) % 40 == 0: print(' ', len(ok), 'done', flush=True)
    with ThreadPoolExecutor(a.threads) as ex: list(ex.map(run, jobs))
    E = sorted((e for e, _ in ok), key=lambda e: e['id']); os.makedirs(os.path.join(a.out, 'catalog'), exist_ok=True)
    json.dump({'schema': 1, 'books': E}, open(os.path.join(a.out, 'catalog', 'dicta.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    left = 0                                                       # final check: no holy name may remain in anything written
    for r, _, fs in os.walk(a.out):
        for f in fs:
            if f.endswith('.json') and f != 'report.json':
                c = names.NEW(); names.walk(json.load(open(os.path.join(r, f), encoding='utf-8')), c); left += sum(c.values())
    json.dump({'books': len(E), 'pages': sum(len(e['secs']) for e in E), 'words': sum(w for _, w in ok), 'groups': collections.Counter(e['cat'] + ' / ' + e['group'] for e in E), 'held': held, 'already': dup, 'failed': bad, 'names_left': left}, open(os.path.join(a.out, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(E), 'books,', sum(len(e['secs']) for e in E), 'pages,', sum(w for _, w in ok), 'words; failed', len(bad), bad[:3], '; holy names left:', left); sys.exit(1 if left else 0)
if __name__ == '__main__': main()
