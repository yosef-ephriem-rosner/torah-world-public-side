#!/usr/bin/env python3
"""Prepare the Mishnah after the Kaufmann manuscript, edited and vowelled by Rabbi Dan Be'eri: 63 masechtot as separate books beside the usual Mishnah. Writes files only.

  python3 scripts/gaps/import_kaufmann.py --out out

Typed text: Sefaria export, version "Mishnah based on the Kaufmann manuscript, edited by Dan Be'eri" (source https://archive.org/details/MishnaCorrectedKaufman00WHOLE).
Section = perek with the id of the live Mishnah; segment = mishnah in the usual numbering; the small letters inside are the manuscript's own numbering."""
import argparse, json, os, re, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from import_gaps import Out, Sefaria, SITE, clean, getj, letters, slug  # noqa: E402
VER = "Mishnah based on the Kaufmann manuscript, edited by Dan Be'eri"; SRC = 'https://archive.org/details/MishnaCorrectedKaufman00WHOLE'
def seg(x):
    x = re.sub(r'<small>\s*([א-ת]{1,3})\s*</small>\s*', r'<small>(\1)</small> ', x); L = [clean(l) for l in x.split('\n')]
    x = re.sub(r'(?:<br/>)+$', '', '<br/>'.join(l for l in L if l))
    # the editor's own signs < > around his words: shown as ‹ ›, so that they are not read as HTML
    return ''.join(q if re.fullmatch(r'</?small>|<br/>', q) else q.replace('<', '‹').replace('>', '›') for q in re.split(r'(</?small>|<br/>)', x))
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args()
    live = {b['id']: b for b in getj(SITE + 'catalog')['books']}; o = Out(a.out, 'kaufmann', live); S = Sefaria(); T = {b['title']: b for b in live.values() if b['cat'] == 'Mishnah' and b['group'].startswith('Seder')}
    def rd(t): return t, next(getj(b['json_url']) for b in S.by[t] if b['versionTitle'] == VER)
    with ThreadPoolExecutor(8) as ex: D = dict(ex.map(rd, T))
    def count(j): return j, len(getj(SITE + f'section?work={j[0]}&sec={urllib.parse.quote(j[1])}')['segments'])
    with ThreadPoolExecutor(6) as ex: N = dict(ex.map(count, [(b['id'], s) for b in T.values() for s in b['secs']]))
    diff = []
    for t, b in T.items():
        secs = []
        for n, ch in enumerate(D[t]['text'], 1):
            segs = [seg(x) for x in ch]; segs = [x for x in segs if letters(x)]
            if (k := N.get((b['id'], str(n)))) != len(segs): diff.append((b['id'], n, k, len(segs)))
            if segs: secs.append(dict(id=str(n), label=None, segs=segs, version=VER, license='CC-BY-SA', source=SRC))
        o.book('mishnah-kaufmann-' + b['id'].split('-', 1)[1], b['title'] + ' (Kaufmann manuscript)', b['he'] + ' (כתב יד קאופמן)', 'Mishnah', 'Kaufmann manuscript', b['order'], ('פרק', 'Chapter'), secs, "Mishnah after the Kaufmann manuscript, corrected and vowelled by Rabbi Dan Be'eri. He permits everyone to use and spread it (note on his Wikimedia Commons file page); CC BY-SA 3.0.", None)
    print('perakim', sum(len(D[t]['text']) for t in T), 'mishnayot', sum(len(p) for t in T for p in D[t]['text']), '| other number of mishnayot than the live Mishnah (book, perek, live, here):', diff); o.close()
if __name__ == '__main__': main()
