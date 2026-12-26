#!/usr/bin/env python3
"""Prepare the vowelled Talmud Yerushalmi of Rabbi Dan Be'eri (partial: the perakim that are typed) from Hebrew Wikisource (CC BY-SA 4.0), as separate books
beside the usual Yerushalmi. Writes files only. Section = perek (number as in the live Yerushalmi), segment = paragraph of the page.

  python3 scripts/gaps/import_yerushalmi_beeri.py --out out --src <hewikisource-latest-pages-articles.xml.bz2> [--cache pages.json]
A page with less than 0.9 of the words of the live perek is not complete and is not taken (Kiddushin 1)."""
import argparse, collections, os, re, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from import_gaps import Out, SITE, clean, dump_pages, getj, letters  # noqa: E402
from import_kaufmann import COUNT, own  # noqa: E402
PAGE = re.compile(r'ירושלמי (.+) פרק ([א-ת]{1,2}) מנוקד ומעוצב')
NUM = {c: i for i, c in enumerate('אבגדהוזחטי', 1)}
UNKNOWN = collections.Counter()
def template(body):
    p = [x for x in body.split('|')]; n = p[0].strip(); a = p[1:]
    if n in ('ספרות חז"ל מנוקדת ומעוצבת', 'גמרא מנוקדת ומעוצבת'): return '\n' + '\n'.join(a) + '\n'
    if n in ('ק', 'כתב מוקטן'): return '' if 'ירושלמי' in '|'.join(a) else '|'.join(a)
    if n == 'מקור': return '(' + ' '.join(a) + ')'
    if n == 'מ"מ': return '(' + ' '.join(a[:1]) + ' ' + ','.join(a[1:]) + ')'
    if n == 'צבע גופן': return a[-1]
    if n == 'ב': return a[0] + (' <' + '|'.join(a[1:]) + '>' if len(a) > 1 else '')      # word + the editor's short note
    if n == 'ש': return '\n'
    if n not in ('עוגן', 'טקסט מנוקד', 'סוף', 'בעבודה', 'להשלים', 'הע-שמאל', 'תלמוד ירושלמי מנוקד ומעוצב', 'קובץ פרק לרב דן בארי'): UNKNOWN[n] += 1
    return ''
def plain(w):
    w = re.sub(r'<!--.*?-->|__[A-Z]+__', '', w, flags=re.S)
    w = re.sub(r'\[\[(?:תמונה|קטגוריה|קובץ|File):(?:[^\[\]]|\[\[[^\]]*\]\]|\{\{[^{}]*\}\})*\]\]', '', w)
    w = '\n'.join(l for l in w.split('\n') if not re.search(r'\[\[(?:תלמוד ירושלמי|בבלי )', l) and not re.match(r"'*מַ?[\u0591-\u05c7]*ס[\u0591-\u05c7]*כ.*•", l) and 'דן בארי.' not in l)
    for _ in range(12): w, n = re.subn(r'\{\{((?:(?!\{\{|\}\}).)*)\}\}', lambda m: template(m.group(1)), w, flags=re.S)
    w = re.sub(r'\{\{(?:ספרות חז"ל מנוקדת ומעוצבת|גמרא מנוקדת ומעוצבת)\|', '\n', w).replace('}}', '')     # a page may lack the closing braces
    assert '{{' not in w and '}}' not in w, w[max(0, w.find('{{') - 100):][:300]
    w = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', w)
    w = re.sub(r'ביאור:[^|\n\]]*\|', '', w).replace(']]', '')      # a link whose opening brackets are missing in the source
    w = re.sub(r'</?br\b[^<>]*>', '\n', w); w = re.sub(r'</?(?:span|div|center|big|small|b|i|poem|p|font|sup|sub)\b[^<>]*>', '', w)
    w = re.sub(r"'*להשלים'*", '', w); w = re.sub(r'(?m)^[ \t]*:+', '', w)        # the editor's "to be completed" marks on a reference; wiki indents
    return w.replace('<', '‹').replace('>', '›')
def segments(w):
    w = re.sub(r'\n(=+)\s*([^\n]*?)\s*\1[ \t]*(?=\n)', lambda m: '\n\n@@' + m.group(2) + '\n\n', '\n' + plain(w) + '\n')
    out = []
    for block in re.split(r'\n[ \t]*\n', w):
        L = [clean(re.sub(r"'''?", '', l)).strip() for l in block.split('\n')]; L = [l for l in L if letters(l) or re.search(r'\d', l)]
        if not L or not letters(''.join(L)): continue
        if L[0].startswith('@@'): out.append('<b>' + L[0][2:].strip() + '</b>'); L = L[1:]
        if L: out.append(own('<br/>'.join(L)))
    return out
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--src'); ap.add_argument('--cache'); a = ap.parse_args()
    live = {b['id']: b for b in getj(SITE + 'catalog')['books']}; o = Out(a.out, 'yerushalmi-beeri', live)
    T = {re.sub('[^א-ת]', '', b['he'].replace('תלמוד ירושלמי', '')): b for b in live.values() if b['cat'] == 'Yerushalmi' and b['id'].startswith('yerushalmi-') and 'beeri' not in b['id']}
    P = dump_pages(a.src, a.cache or os.path.join(a.out, 'pages.json'), ('ירושלמי ',))
    by = collections.defaultdict(dict)
    for t, w in P.items():
        m = PAGE.fullmatch(t)
        if m: by[m.group(1)][NUM[m.group(2)]] = (t, w)
    for n, chapters in by.items():
        b = T.get(re.sub('[^א-ת]', '', {'מועד קטן': 'מועד קטן'}.get(n, n))); assert b, n
        secs = []
        for i in sorted(chapters):
            t, w = chapters[i]; segs = segments(w)
            lv = [x for x in b['secs'] if x.split('.')[0] == str(i)]; lw = sum(len(re.sub(r'<[^>]*>', ' ', s['he']).split()) for x in lv for s in getj(SITE + 'section?work=' + b['id'] + '&sec=' + x)['segments'])
            mine = sum(len(re.sub(r'<br/>', ' ', re.sub(r'‹[^›]*›|\[[^\]]*\]|\([^)]*\)', ' ', s)).split()) for s in segs)
            print(' ', n, 'perek', i, 'paragraphs', len(segs), 'words', mine, 'live', lw, round(mine / max(1, lw), 2))
            if mine < 0.9 * lw: print('  left out, not complete:', n, i); continue
            secs.append(dict(id=str(i), label=None, segs=segs, version=f"Talmud Yerushalmi vowelled and arranged by Dan Be'eri, Hebrew Wikisource ({t})", license='CC-BY-SA', source='https://he.wikisource.org/wiki/' + urllib.parse.quote(t.replace(' ', '_'))))
        if not secs: continue
        o.book('yerushalmi-beeri-' + b['id'].split('-', 1)[1], b['title'] + " (vowelled, Be'eri, partial)", b['he'] + ' (מנוקד, בארי, חלקי)', 'Yerushalmi', "Vowelled (Be'eri), partial", b['order'], ('פרק', 'Chapter'), secs, "Partial: only the perakim typed so far. Talmud Yerushalmi vowelled and arranged by Rabbi Dan Be'eri, from Hebrew Wikisource (https://he.wikisource.org), CC BY-SA 4.0. Adapted copies must keep this license.")
    print('two-yod names, hosts-name:', COUNT, 'unknown templates:', dict(UNKNOWN)); o.close()
if __name__ == '__main__': main()
