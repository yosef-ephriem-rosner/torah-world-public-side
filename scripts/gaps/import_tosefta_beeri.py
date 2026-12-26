#!/usr/bin/env python3
"""Prepare the vowelled Tosefta of Rabbi Dan Be'eri (16 masechtot) from Hebrew Wikisource (CC BY-SA 4.0) as separate books beside the usual Tosefta. Writes files only.

  python3 scripts/gaps/import_tosefta_beeri.py --out out --src <hewikisource-latest-pages-articles.xml.bz2> [--cache pages.json]
Section = perek with the id of the live Tosefta; segment = halakhah. The number of perakim is checked against the page's own template and the live book."""
import argparse, json, os, re, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from import_gaps import Out, SITE, clean, dump_pages, getj, letters, unwrap  # noqa: E402
from import_kaufmann import COUNT, own  # noqa: E402  (names that scripts/divine_name does not cover)
ROOT = 'תוספתא (בארי)'; NAMES = {'ידיים': 'ידים'}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--src'); ap.add_argument('--cache'); a = ap.parse_args()
    live = {b['id']: b for b in getj(SITE + 'catalog')['books']}; o = Out(a.out, 'tosefta-beeri', live); T = {re.sub('[^א-ת]', '', b['he'].replace('תוספתא', '')): b for b in live.values() if b['cat'] == 'Tosefta'}
    P = dump_pages(a.src, a.cache or os.path.join(a.out, 'pages.json'), (ROOT,))
    other = set()
    for t in sorted(P):
        if not t.startswith(ROOT + '/') or len(P[t]) < 500: continue
        n = t.split('/')[1]; b = T.get(re.sub('[^א-ת]', '', NAMES.get(n, n))) or T.get(re.sub('[^א-ת]', '', n)); assert b, t
        w = P[t]; want = re.search(r'פרקים במסכת=(\d+)', w); base = dict(version=f"Tosefta vowelled and arranged by Dan Be'eri, Hebrew Wikisource ({t})", license='CC-BY-SA', source='https://he.wikisource.org/wiki/' + urllib.parse.quote(t.replace(' ', '_')))
        w = re.sub(r'\{\{ב\|([^{}|]*)\|([^{}|]*)\}\}', lambda m: m.group(1) + ' ‹' + m.group(2).strip() + '›', w)      # word + the editor's short note
        other |= {x.strip() for x in re.findall(r'\{\{([^{}|\n]*)', w)}; w = re.sub(r'<!--.*?-->', '', w, flags=re.S).replace('{{ספרות חז"ל מנוקדת ומעוצבת|', ''); w = re.sub(r'\[\[קטגוריה:[^\]]*\]\]', '', w); parts = re.split(r'\n={2,3}(?!=)(?=[^\n]*(?:פ[\u0591-\u05c7]*ר[\u0591-\u05c7]*ק|פ[\u0591-\u05c7]*א[\u0591-\u05c7]*ה[\u0591-\u05c7]* ד=))[^\n]*(?<!=)={2,3}(?!=)[^\n]*', '\n' + w)[1:]; secs = []; counts = []
        for i, p in enumerate(parts, 1):
            p = re.sub(r'\n\s*פ[\u0591-\u05c7]*ר[\u0591-\u05c7]*ק[\u0591-\u05c7]* [א-ת]{1,2}\s*(?=\n)', '\n', p); p = unwrap(p, {}).replace('}}', '').replace('{{', ''); hal = re.split(r'\n(?:=+\s*[^\n=]*\s*=+|\'*\(?(?:תוספתא [^\n]{2,20} פרק [א-ת]{1,2} )?ה[\u0591-\u05c7]*ל[\u0591-\u05c7]*כ[\u0591-\u05c7]*ה[\u0591-\u05c7]*\s+[א-ת]{1,3}["״׳\']?[א-ת]?\)?[:.]?\'*)\s*(?=\n)', '\n' + p); segs = []
            for h in hal:
                L = [clean(re.sub(r"'''?|\[\[(?:[^\]|]*\|)?|\]\]", '', l)).strip() for l in h.split('\n')]; L = [l.replace('<', '‹').replace('>', '›') for l in L if letters(l) and 'http' not in l and not re.fullmatch(r'[\'(]*(?:תוספתא .{2,20} פרק [א-ת]{1,2} )?הלכה [א-ת]{1,2}[)\':.]*', re.sub('[\u0591-\u05c7]', '', l))]
                if L: segs.append(own('<br/>'.join(L)))
            counts.append(len(segs))
            if segs: secs.append(dict(id=str(i), label=None, segs=segs, **base))
        ok = (want and int(want.group(1)) == len(parts), [s['id'] for s in secs] == b['secs']); print(' ', n, 'perakim', len(parts), 'page says', want and want.group(1), 'live', len(b['secs']), 'halakhot', counts, '' if all(ok) else '<<< CHECK')
        o.book('tosefta-beeri-' + b['id'].split('-', 1)[1], b['title'] + " (vowelled, Be'eri)", b['he'] + ' (מנוקדת, בארי)', 'Tosefta', "Vowelled (Be'eri)", b['order'], ('פרק', 'Chapter'), secs, "Tosefta vowelled and arranged by Rabbi Dan Be'eri, from Hebrew Wikisource (https://he.wikisource.org), CC BY-SA 4.0. Adapted copies must keep this license.")
    print('two-yod names, hosts-name:', COUNT); print('templates seen:', sorted(other)); o.close()
if __name__ == '__main__': main()
