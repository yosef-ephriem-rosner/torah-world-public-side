#!/usr/bin/env python3
"""Build the offline Torah World edition (plain folder: open index.html, no server, no internet).

Input : output of scripts/import_export.py  (RAW/sections/<kind>/<book>/<sec>.json, RAW/manifest/*.json)
Output: OUT/  index.html, app/, data/b/<book>/<sec>.js, data/catalog.js, data/s/*.js (search shards), SOURCES.html

Everything is loaded with <script> tags (not fetch), so it also works from file:// on a locked-down PC / USB drive.
Usage: python3 offline/build_offline.py --raw RAW --out OUT [--no-comm-index]
"""
import argparse, collections, glob, html, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

NIKUD = re.compile('[֑-ׇֽֿׁׂׅׄ]')
FINAL = str.maketrans('ךםןףץ', 'כמנפצ')
TAGS = re.compile(r'</?(?:big|small|b|i|strong|em|span|sup)\b[^>]*>')
BR = re.compile(r'<[^>]*>')
NONHEB = re.compile('[^א-ת]+')

def norm_words(s):
    s = BR.sub(' ', TAGS.sub('', s)).replace('&nbsp;', ' ')
    s = NIKUD.sub('', s).replace('"', '').replace("'", '').replace('׳', '').replace('״', '').replace('‍', '')
    s = s.translate(FINAL)
    return [w for w in NONHEB.split(s) if 2 <= len(w) <= 24]

def b36(n):
    if n == 0: return '0'
    d = '0123456789abcdefghijklmnopqrstuvwxyz'; out = ''
    while n: n, r = divmod(n, 36); out = d[r] + out
    return out

def enc(vals):
    out = []; prev = 0
    for v in vals: out.append(b36(v - prev)); prev = v
    return ','.join(out)

def jdump(o): return json.dumps(o, ensure_ascii=False, separators=(',', ':'))

CAT_ORDER = ['Tanakh', 'Mishnah', 'Talmud', 'Yerushalmi', 'Tosefta', 'Halakhah', 'Midrash', 'Responsa', 'Musar', 'Chasidut', 'Kabbalah', 'Jewish Thought', 'Liturgy', 'Second Temple']
CAT_HE = {'Tanakh': 'תנ"ך', 'Mishnah': 'משנה', 'Talmud': 'תלמוד בבלי', 'Halakhah': 'הלכה', 'Midrash': 'מדרש', 'Yerushalmi': 'תלמוד ירושלמי', 'Tosefta': 'תוספתא', 'Responsa': 'שו"ת', 'Musar': 'מוסר', 'Chasidut': 'חסידות', 'Kabbalah': 'קבלה', 'Jewish Thought': 'מחשבת ישראל', 'Liturgy': 'תפילה וליטורגיה', 'Second Temple': 'ספרות בית שני'}
GROUP_HE = {'Torah': 'תורה', 'Prophets': 'נביאים', 'Writings': 'כתובים', 'Seder Zeraim': 'סדר זרעים', 'Seder Moed': 'סדר מועד',
            'Seder Nashim': 'סדר נשים', 'Mishneh Torah': 'משנה תורה', 'Shulchan Arukh': 'שולחן ערוך', 'Rif': 'רי"ף', 'Rosh': 'רא"ש', 'Sefer HaChinukh': 'ספר החינוך', 'Midrash Rabbah': 'מדרש רבה', 'Midrash Halakhah': 'מדרש הלכה', 'Midrash Aggadah': 'מדרש אגדה', 'Seder Nezikin': 'סדר נזיקין', 'Seder Kodashim': 'סדר קדשים', 'Seder Tahorot': 'סדר טהרות'}
DEFAULT_COMM = {'Tanakh': ['Rashi'], 'Mishnah': ['Bartenura'], 'Talmud': ['Rashi', 'Tosafot']}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--raw', required=True, action='append', help='importer output dir; repeat for several'); ap.add_argument('--out', required=True)
    ap.add_argument('--no-comm-index', action='store_true', help='search the base texts only (much smaller)')
    a = ap.parse_args()
    out = a.out
    if os.path.exists(out): shutil.rmtree(out)
    os.makedirs(out + '/data/b'); os.makedirs(out + '/data/s'); os.makedirs(out + '/app')
    # ---- app files
    for f in ('index.html',): shutil.copy(os.path.join(HERE, 'app', f), out + '/' + f)
    for f in ('app.js', 'style.css', 'parshiyot.js'): shutil.copy(os.path.join(HERE, 'app', f), out + '/app/' + f)
    shutil.copy(os.path.join(HERE, 'readme_he.txt'), out + '/קראו אותי.txt'); shutil.copy(os.path.join(HERE, 'open.bat'), out + '/פתח.bat')
    os.makedirs(out + '/app/fonts')
    for f in glob.glob(ROOT + '/public/fonts/*'): shutil.copy(f, out + '/app/fonts/')

    # ---- books in catalog order (Sefaria's table of contents order is kept in manifest 'order')
    manifests = []
    for f in [x for r in a.raw for x in glob.glob(r + '/manifest/*.json')]:
        m = json.load(open(f)); m['_raw'] = f.rsplit('/manifest/', 1)[0]
        ce = m.get('catalog_entry')
        if ce:   # content-B families (Halakhah / Midrash)
            m['category'] = ce['cat']; m['he_title'] = ce.get('he'); m['group'] = ce.get('group'); m['order'] = ce.get('order'); m['secword'] = ce.get('secWord')
        if m.get('category') and m['category'] not in CAT_ORDER: CAT_ORDER.append(m['category']); CAT_HE.setdefault(m['category'], m['category'])
        if m.get('category'): manifests.append(m)
    manifests.sort(key=lambda m: (CAT_ORDER.index(m['category']), m.get('order') if m.get('order') is not None else 9999))
    wid = {}                     # work -> short book id
    books = []; comm_ids = {}    # commentator short name -> global id
    gid = 0; bookmeta = []       # for search decoding: [lo, [secs], [cumulative counts]]
    base_post = collections.defaultdict(list); comm_post = collections.defaultdict(set)
    sources = []; nfiles = 0; nsegs = 0; ncomm = 0; slen = bytearray()
    for bi, m in enumerate(manifests):
        work = m['work']; bid = work.replace('/', '-')
        wid[work] = bid
        secdir = m['_raw'] + '/sections/' + work
        have = {os.path.basename(p)[:-5] for p in glob.glob(secdir + '/*.json')}
        secs = [x for x in (m['secs'] if isinstance(m.get('secs'), list) else []) if x in have]
        secs += sorted(have - set(secs), key=natkey) if secs else sorted(have, key=natkey)
        if not secs: continue
        if len(have) > 1 and not isinstance(m.get('secs'), list): secs = sorted(have, key=natkey)
        os.makedirs(out + '/data/b/' + bid, exist_ok=True)
        lo = gid; cum = []; comm_he = {}; comm_lic = {}
        chunk = []; chunk_len = 0; chunk_starts = []; chunk_no = 0
        def flush():
            nonlocal chunk, chunk_len, chunk_no
            if not chunk: return
            with open(out + '/data/b/%s/%d.js' % (bid, chunk_no), 'w', encoding='utf-8') as fh:
                fh.write('TW.secp(%s,%d,[%s]);' % (jdump(bid), chunk_no, ','.join(chunk)))
            chunk = []; chunk_len = 0; chunk_no += 1
        for si, sec in enumerate(secs):
            d = json.load(open(secdir + '/' + sec + '.json'))
            segs = d['text']['segments']                       # list, index 0 = segment 1
            cm = {}
            for c in d['commentary']:
                cm[c['who']] = dict(c['seg'])
                if c.get('unplaced'): cm[c['who']]['0'] = c['unplaced']     # section-level commentary (shown at the top)
                comm_he.setdefault(c['who'], re.split(r'\s+על\s+', c.get('he_title') or c['who'])[0])
                comm_lic.setdefault(c['who'], {'t': c['title'], 'v': c['version'], 'l': c['license'], 's': c['source']})
            # section file: t = base segments, c = {who: {segIndex(1-based): [texts]}}
            js = '[%s,%s]' % (jdump(sec), jdump({'t': segs, 'c': cm}))
            if chunk and chunk_len + len(js) > 700000: flush()
            if not chunk: chunk_starts.append(si)
            chunk.append(js); chunk_len += len(js)
            # ---- search postings
            base0 = gid
            for i, sg in enumerate(segs):
                nw = norm_words(sg); slen.append(min(255, len(nw)))
                for w in set(nw): base_post[w].append(base0 + i)
            if not a.no_comm_index:
                for who, sm in cm.items():
                    cid = comm_ids.setdefault(who, len(comm_ids))
                    for seg, texts in sm.items():
                        try: g = base0 + max(int(seg), 1) - 1
                        except ValueError: continue
                        if g < base0 or g >= base0 + len(segs): g = base0
                        for tx in texts:
                            for w in set(norm_words(tx)): comm_post[w].add(g * 4096 + cid)
                            ncomm += 1
            gid += len(segs); nsegs += len(segs); cum.append(gid - lo)
        flush(); nfiles += chunk_no
        bookmeta.append([lo, secs, cum])
        for who in comm_he: comm_ids.setdefault(who, len(comm_ids))
        books.append({'id': bid, 'he': m.get('he_title') or m['book'], 'en': m['book'], 'cat': m['category'], 'group': m.get('group') or '',
                      'secs': secs, 'ch': chunk_starts, 'lab': (m.get('secLabels') if isinstance(m.get('secLabels'), dict) else None), 'kind': m.get('kind'), 'sw': m.get('secword') or '',
                      'comm': [[w, comm_he[w], comm_ids[w]] for w in sorted(comm_he)],
                      'base': m['base']})
        for who, i in comm_lic.items(): sources.append((m['book'], who, comm_he[who], i))
        print('book', bid, len(secs), 'sections', len(comm_he), 'commentators', flush=True)
    if len(comm_ids) > 4096: sys.exit('too many commentators for the 4096 slot encoding')
    cat = {'schema': 1, 'built': __import__('datetime').date.today().isoformat(), 'cats': [{'id': c, 'he': CAT_HE.get(c, c)} for c in CAT_ORDER if any(b['cat'] == c for b in books)],
           'groups': GROUP_HE, 'default': DEFAULT_COMM, 'who': {str(i): w for w, i in comm_ids.items()}, 'books': books}
    with open(out + '/data/catalog.js', 'w', encoding='utf-8') as fh: fh.write('TW.catalog(' + jdump(cat) + ');')
    import base64
    with open(out + '/data/s/len.js', 'w') as fh: fh.write('TW.slen("' + base64.b64encode(bytes(slen)).decode() + '");')
    with open(out + '/data/s/meta.js', 'w', encoding='utf-8') as fh: fh.write('TW.smeta(' + jdump({'books': [b['id'] for b in books], 'meta': bookmeta, 'nsegs': nsegs, 'comm': not a.no_comm_index}) + ');')

    # ---- search shards: key = first 3 letters (2-letter terms: 'xy_')
    def write_shards(kind, post, is_set):
        shards = collections.defaultdict(dict)
        for w, v in post.items():
            key = w[:3] if len(w) >= 3 else w + '_'
            vals = sorted(v)
            shards[key][w] = enc(vals)
        total = 0; packs = {}; pid = 0; cur = {}; cur_len = 0
        def flushp():
            nonlocal pid, cur, cur_len, total
            if not cur: return
            body = 'TW.shp(%s,%d,%s);' % (jdump(kind), pid, jdump(cur))
            with open('%s/data/s/%s%d.js' % (out, kind, pid), 'w', encoding='utf-8') as fh: fh.write(body)
            total += len(body); pid += 1; cur = {}; cur_len = 0
        for key in sorted(shards):
            d = shards[key]; n = sum(len(k) + len(v) + 6 for k, v in d.items())
            if cur and cur_len + n > 600000: flushp()
            cur[key] = d; cur_len += n; packs[key] = pid
        flushp()
        print('search', kind, len(shards), 'shards in', pid, 'files', total // 1048576, 'MB', flush=True)
        return packs
    keys = {}
    keys['b'] = write_shards('b', base_post, False)
    if not a.no_comm_index: keys['c'] = write_shards('c', comm_post, True)
    with open(out + '/data/s/keys.js', 'w', encoding='utf-8') as fh: fh.write('TW.skeys(' + jdump(keys) + ');')

    # ---- sources / licenses page
    write_sources(out, books, sources)
    print('done: %d books, %d section files, %d base segments, %d comment blocks' % (len(books), nfiles, nsegs, ncomm))

def hexkey(k): return ''.join('%04x' % ord(ch) if ord(ch) > 127 else ch for ch in k)
def natkey(s):
    m = re.match(r'(\d+)([ab]?)', s); return (int(m.group(1)), m.group(2)) if m else (9999, s)

def write_sources(out, books, sources):
    rows = []
    for b in books:
        bs = b['base']
        rows.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td><a href="%s">%s</a></td></tr>' % (html.escape(b['he']), html.escape(b['en']), 'טקסט', html.escape(bs['license']), html.escape(bs['source']), html.escape(bs['version'])))
    for book, who, he, i in sources:
        rows.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td><a href="%s">%s</a></td></tr>' % (html.escape(he + ' על ' + book), html.escape(who + ' on ' + book), 'מפרש', html.escape(i['l']), html.escape(i['s'] or ''), html.escape(i['v'] or '')))
    page = '''<!doctype html><html lang="he" dir="rtl"><meta charset="utf-8"><title>מקורות ורישיונות</title>
<style>body{font-family:Arial,sans-serif;max-width:1000px;margin:1em auto;padding:0 1em}table{border-collapse:collapse;width:100%%;font-size:14px}td,th{border:1px solid #ccc;padding:3px 6px;text-align:right}</style>
<h1>מקורות ורישיונות</h1>
<p>כל הטקסטים והמפרשים נלקחו מ<a href="https://www.sefaria.org">ספריא</a> (ייצוא נתונים רשמי) ושומרים על הרישיון שלהם, כמצוין בטבלה. הרישיונות כוללים CC-BY-NC / CC-BY-SA: מותר להעתיק ולהפיץ <b>בחינם בלבד</b>, עם ציון המקור. אסור למכור את הערכה או לגבות עליה תשלום מעבר לעלות הכונן.</p>
<p>Texts and commentaries come from Sefaria's official export; each keeps its own license (Public Domain, CC0, CC-BY, CC-BY-SA, CC-BY-NC). Copy and share for free, with attribution; do not sell.</p>
<table><tr><th>ספר / מפרש</th><th>English</th><th>סוג</th><th>רישיון</th><th>מקור / גרסה</th></tr>%s</table></html>''' % '\n'.join(rows)
    open(out + '/SOURCES.html', 'w', encoding='utf-8').write(page)

if __name__ == '__main__': main()
