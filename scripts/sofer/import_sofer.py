#!/usr/bin/env python3
"""Prepare texts of Sofer (github.com/soferbooks/sofer-texts, CC BY-SA 4.0) as section files. Writes files only; nothing is uploaded.

  git clone --depth 1 https://github.com/soferbooks/sofer-texts
  python3 scripts/sofer/import_sofer.py --src sofer-texts --out out --set new       Birkon Edot HaMizrach; Aderet Eliyahu on Nach by perek and pasuk
  python3 scripts/sofer/import_sofer.py --src sofer-texts --out out --set better    corrected and vowelled text for books that are live already: same book ids, section ids and labels

Left out: the English (made with AI), Pinot HaMerkavah and Moreh Nevuchim (their base text comes from On Your Way, whose terms are not known)."""
import argparse, collections, os, re, sys, urllib.parse, json
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'gaps'))
from import_gaps import Out, SITE, bare, clean, flat, getj, letters, cut, slug  # noqa: E402
URL = 'https://github.com/soferbooks/sofer-texts'
BETTER = {'halakhah-moreh-beetzba': 'moreh-beetzba', 'halakhah-tziporen-shamir': 'tziporen-shamir', 'halakhah-kesher-gudal': 'kesher-gudal', 'halakhah-kaf-achat': 'kaf-achat', 'halakhah-yosef-beseder': 'yosef-beseder', 'halakhah-sansan-leyair': 'sansan-leyair', 'jewishthought-sefer-hahiggayon': 'sefer-hahiggayon', 'jewishthought-nefesh-hachayim': 'nefesh-hachaim'}
NACH = {'Joshua': 'יהושע', 'I Samuel': 'שמואל א', 'II Samuel': 'שמואל ב', 'I Kings': 'מלכים א', 'Ezekiel': 'יחזקאל', 'Hosea': 'הושע', 'Jonah': 'יונה', 'Nahum': 'נחום', 'Habakkuk': 'חבקוק', 'Job': 'איוב', 'I Chronicles': 'דברי הימים א', 'II Chronicles': 'דברי הימים ב'}
SHIN, DALET, YOD, KUF, V = 0x5e9, 0x5d3, 0x5d9, 0x5e7, '[\u0591-\u05c7]*'
ALM = re.compile('(?<![\u05d0-\u05ea\u0591-\u05c7])([\u05d5\u05d1\u05dc\u05db\u05de\u05d4]?' + V + chr(SHIN) + V + ')' + chr(DALET) + '(' + V + chr(YOD) + V + ')(?![\u05d0-\u05ea])(?! \u05d0\u05de\u05d5)')
def almighty(q, on):
    """The Name with shin in text without vowels, which scripts/divine_name leaves alone because the letters can also be an ordinary word. All 37 places in these books were read:
    every one is the Name except before the word "his mother" and in Sefer HaHiggayon ('that is enough'), so those stay."""
    return ALM.sub(lambda m: m.group(1) + chr(KUF) + m.group(2), q) if on else q
ON = [True]
# Birkon: places that scripts/divine_name leaves alone, each read on 25.12.2026. Code points only, so that no name is written out.
A, L_, H, Y, D = (chr(c) for c in (0x5d0, 0x5dc, 0x5d4, 0x5d9, 0x5d3))
S0, E1, GAP = '(?<![\u05d0-\u05ea\u0591-\u05c7])', '(?![\u05d0-\u05ea])', '[ \u05be]'
W = lambda *c: ''.join(chr(x) for x in c)
BIRKON = [(8, re.compile(S0 + '(' + H + V + ')' + A + '(\u05b5' + V + L_ + '[\u0591-\u05af\u05bd]*)(?![\u0591-\u05bd\u05bf-\u05c7\u05d0-\u05ea])'), lambda m: m.group(1) + chr(KUF) + m.group(2)),        # "the G-d", with vowels
          (3, re.compile(S0 + '(' + W(0x5dc) + '?)' + A + L_ + '(?= ' + W(0x5de, 0x5d0, 0x5d5, 0x5d3) + '| ' + W(0x5e2, 0x5dc, 0x5d9, 0x5d5, 0x5df) + ')|(?<=' + W(0x5e2, 0x5d6, 0x5e8, 0x5e0, 0x5d9) + ' )()' + A + L_ + E1), lambda m: (m.group(1) or '') + chr(KUF) + L_),   # piyutim without vowels
          (1, re.compile(S0 + '(' + W(0x5dc) + '?)' + A + L_ + '(?<=' + W(0x5d0, 0x5e9, 0x5d9, 0x5e8) + ' ' + W(0x5dc, 0x5d0, 0x5dc) + ')' + E1), lambda m: m.group(1) + chr(KUF) + L_),
          (3, re.compile(S0 + '(' + A + '\u05b1' + V + L_ + V + ')' + H + '(?=' + V + A + '(?![\u05d0-\u05ea])|' + V + '(?![\u0591-\u05c7\u05d0-\u05ea])|' + V + W(0x5d5) + V + W(0x5ea) + ')'), lambda m: m.group(1) + chr(KUF)),  # Aramaic forms and "His G-dliness"
          (2, re.compile(S0 + Y + '\u05b0' + Y + '\u05b8([\u0591-\u05af]*)' + E1), lambda m: D + m.group(1) + "'")]     # the Name written with two yods
# The eight better texts: places read on 26.12.2026 that scripts/divine_name leaves alone
_M = '[\u0591-\u05bd\u05bf-\u05c7]*'
_w = lambda *c: _M.join(map(chr, c))
HOSTS_AFTER = re.compile('((?:' + _w(0x5e9, 0x5d3, 0x5d9) + '|' + _w(0x5e9, 0x5e7, 0x5d9) + '|' + _w(0x5d0, 0x5d3, 0x5e0, 0x5d5, 0x5ea) + '|' + _w(0x5d0, 0x5d3, 0x5e0, 0x5d9) + ')' + _M + '[ ,\u05be]+' + _w(0x5e6, 0x5d1) + _M + ')' + chr(0x5d0) + '(?=' + _w(0x5d5, 0x5ea) + ')')
HOSTS_ALL = re.compile('(' + _w(0x5e6, 0x5d1) + _M + ')' + chr(0x5d0) + '(?=' + _M + chr(0x5d5) + _M + chr(0x5ea) + _M + '(?![\u05d0-\u05ea]))')
ARAM = re.compile('(' + chr(0x5d0) + _M + chr(0x5dc) + _M + ')' + chr(0x5d4) + '(?=' + _M + chr(0x5d0) + _M + '(?![\u05d0-\u05ea]))')
def better(bid, s):
    from import_kaufmann import own
    n = [0, 0, 0, 0]
    for i, q in enumerate(s['segs']):
        q = own(q)                                                                   # the Name written with two yods
        q, k = BIRKON[0][1].subn(BIRKON[0][2], q); n[0] += k                         # "the G-d", with vowels
        q, k = HOSTS_AFTER.subn(lambda m: m.group(1) + chr(KUF), q); n[1] += k
        if bid.endswith('nefesh-hachayim') and s['id'] == '4.3': q, k = HOSTS_ALL.subn(lambda m: m.group(1) + chr(KUF), q); n[2] += k   # that section only names the Names
        if '\u05b1' in q: q, k = ARAM.subn(lambda m: m.group(1) + chr(KUF), q); n[3] += k
        s['segs'][i] = q
    return n
def birkon(secs):
    for i, (want, rx, f) in enumerate(BIRKON):
        n = 0
        for s in secs:
            for j, q in enumerate(s['segs']): s['segs'][j], k = rx.subn(f, q); n += k
        print('birkon rule', i, 'places', n, 'expected', want)
par = lambda x: [almighty(q.replace('**', ''), ON[0]) for q in (bare(clean(y)) for y in flat(x if isinstance(x, list) else [x])) if letters(q)]
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--src', required=True); ap.add_argument('--out', required=True); ap.add_argument('--set', required=True, choices=['new', 'better']); a = ap.parse_args()
    o = Out(a.out, 'sofer-' + a.set, {b['id']: b for b in getj(SITE + 'catalog')['books']}); rd = lambda d: json.load(open(os.path.join(a.src, d, 'hebrew.json'), encoding='utf-8'))
    if a.set == 'new':
        d = rd('sefer-kiddush-edot-hamizrach'); L = {n['key']: n['heTitle'] for n in d['schema']['nodes']}; base = dict(version='Sofer (soferbooks.com)', license='CC-BY-SA', source=URL); secs = []
        for k, x in d['text'].items():
            for i, p in enumerate(cut([(None, y) for y in par(x)])): secs.append(dict(id=k[1:] + (f'-{i + 1}' if i else ''), label=L[k] + (f' ({i + 1})' if i else ''), segs=[y for _, y in p], **base))
        for x in secs: x['label'] = x['label'].replace(W(0x5e9, 0x5de, 0x5d9, 0x5e6, 0x5d9), W(0x5e9, 0x5de, 0x5d9, 0x5e0, 0x5d9))   # misprint in a heading of the source
        birkon(secs)
        o.book('liturgy-birkon-edot-hamizrach', 'Birkon (Edot HaMizrach)', d['heTitle'], 'Liturgy', 'Siddur', 9460, ('חלק', 'Part'), secs, 'Text of Sofer (soferbooks.com), CC BY-SA 4.0. Adapted copies must keep this license.')
        d = rd('aderet-eliyahu-on-nach'); base = dict(version='Dicta library, machine-read from the print of Vilna 1871, arranged by perek and pasuk by Sofer (soferbooks.com); may contain errors', license='CC-BY-SA', source=URL)
        for en, he in NACH.items():
            assert 'tanakh-' + slug(en) in o.live, en; secs = []
            for n, ch in enumerate(d['text'][en], 1):
                ps = [(v, q) for v, x in enumerate(ch, 1) for q in par(x)]
                for i, p in enumerate(cut(ps)):
                    if p: secs.append(dict(id=str(n) + (f'-{i + 1}' if i else ''), label=f'{n} ({i + 1})' if i else None, segs=[y for _, y in p], at=[v for v, _ in p], **base))
            if en == 'Joshua':   # the printer's opening line stands only in the Dicta text that was live before (section 3); without it something would be missing
                q = getj(SITE + 'section?work=tanakh-dicta-aderet-eliyahu-neviim-ketuvim&sec=3')['segments'][0]['he']; q = q.split('(\u05d0)')[0].strip(); assert 100 < len(q) < 300, len(q)
                secs[0]['segs'].insert(0, q); secs[0]['at'].insert(0, 1)
            o.book('tanakh-aderet-eliyahu-on-' + slug(en), 'Aderet Eliyahu on ' + en, 'אדרת אליהו על ' + he, 'Tanakh', 'Mefarshim', 9460, ('פרק', 'Chapter'), secs, 'Text from the Dicta library, arranged by Sofer (soferbooks.com), CC BY-SA 4.0. Adapted copies must keep this license.', 'Elijah of Vilna (Gra)')
    else:
        for bid, d in BETTER.items():
            ON[0] = d != 'sefer-hahiggayon'; b, j = o.live[bid], rd(d); t = j['text']; t = t if isinstance(t, dict) else {'': t}
            with ThreadPoolExecutor(6) as ex: live = dict(zip(b['secs'], ex.map(lambda s: [x['he'] for x in getj(SITE + 'section?work=' + bid + '&sec=' + urllib.parse.quote(s))['segments']], b['secs'])))
            new = {}; group = collections.OrderedDict()
            if all('.' in s for s in b['secs']):
                for s in b['secs']: group.setdefault(s.split('.')[0], []).append(s)
            else: group['1'] = list(b['secs'])
            assert len(group) == len(t), (bid, len(group), list(t))
            for (g, S), x in zip(group.items(), t.values()):
                if isinstance(x[0], list) or any(isinstance(y, list) for y in x):
                    x = [par(y) for y in x]; x = [y for y in x if y]; assert len(x) == len(S), (bid, g, len(x), len(S)); new.update(zip(S, x))
                else:                                          # one long list that the site cuts into parts: cut at the same paragraphs
                    x = par(x); assert len(x) == sum(len(live[s]) for s in S), (bid, g, len(x), [len(live[s]) for s in S]); k = 0
                    for s in S: new[s] = x[k:k + len(live[s])]; k += len(live[s])
            G = lambda s: {s[i:i + 5] for i in range(len(s) - 4)}; low = []; other = []
            for s in b['secs']:
                p, q = G(letters(' '.join(live[s]))), G(letters(' '.join(new[s]))); r = len(p & q) / max(1, min(len(p), len(q)))
                if r < .7: low.append((s, round(r, 2)))
                if len(live[s]) != len(new[s]): other.append((s, len(live[s]), len(new[s])))
            print('  ', bid, 'sections under 70% alike:', low, '| other number of paragraphs:', other[:12], len(other))
            lab = b.get('secLabels') or {}; secs = [dict(id=s, label=lab.get(s), segs=new[s], version=j['versionTitle'], license='CC-BY-SA', source=URL, new=False) for s in b['secs']]
            tot = [sum(c) for c in zip(*[better(bid, x) for x in secs])]; print('  ', bid, 'own name rules (the G-d, hosts after a name, hosts in 4.3, Aramaic):', tot)
            o.book(bid, b['title'], b['he'], b['cat'], b['group'], b['order'], (b.get('secWord'), b.get('secWordEn')), secs, 'Text corrected and vowelled by Sofer (soferbooks.com), CC BY-SA 4.0: abbreviations written out, sources added in round brackets. Adapted copies must keep this license.', b.get('author'))
    o.close()
if __name__ == '__main__': main()
