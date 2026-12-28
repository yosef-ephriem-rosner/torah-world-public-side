#!/usr/bin/env python3
"""The list of the leaflets "Omek HaPshat" of Machon Hilchata, data/gilyonos/hilchata.json: number, title, year, Word, PDF.
  list_hilchata.py DIR     DIR holds saved Google Drive listings (*.json: a list of file records, or {"files": [...]}) of the Word folder, the PDF-by-number folder and the year folders of the shared folder.
Number, title and year come from the file names; a year that is not in the name comes from the year folder. Writers and the Shulchan Aruch places are added by build_hilchata.py from the files themselves."""
import collections, glob, json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'divine_name')); import names
WORD, BYNUM = '1g8Ks7KF0Pr4XEoi4cmuQeKWVxFCaDJaX', '1mGuP8kxc720dY3Pmw7gjX7-lRGMmmRw6'
NEWPDF = {'1dTr6iamFZlFR5fTrrBM58rta-jAvoHIC': 'תשפ"ז', '1buDaYHK7yFqTjLjnPIdUQ2SJ4BAbRunO': 'תשפ"ו'}      # year folders that hold the PDFs after 491
YEARS = {**NEWPDF, '1Fph3IhFNQOdbfPuESFtwr_BZBswcktg9': 'תשפ"ה', '1BlNqIu_EoO-ANtYPyh1PtXwhbqJ6Lep0': 'תשפ"ד', '1zuZ2h_3OQboSXJ9utSPi5AtTqkfUo3yv': 'תשפ"ג'}
BIDI = re.compile('[\u200e\u200f\u202a-\u202e]'); YEAR = re.compile('(תש[א-ת]?["\']{1,2}[א-ת]|תשעה(?= ))')
def main():
    files = {}
    for p in glob.glob(sys.argv[1] + '/*.json'):
        d = json.load(open(p))
        for f in d['files'] if isinstance(d, dict) else d: files[f['id']] = f
    E = {}
    for f in sorted(files.values(), key=lambda f: (f['parentId'] != WORD, f['title'])):
        folder = f['parentId']
        if folder not in (WORD, BYNUM, *YEARS): continue
        title = BIDI.sub('', f['title']).strip(); stem, _, ext = title.rpartition('.'); m = re.search(r'\d+', stem)
        if not m or ext.lower() not in ('doc', 'docx', 'pdf'): continue
        n = int(m[0]); e = E.setdefault(n, {'n': n, 'title': '', 'year': '', 'parsha': '', 'word': [], 'pdf': [], 'extra': []})
        rest = stem[m.end():].strip(' -–'); y = YEAR.search(rest); year = ''
        if y:
            year = 'תשע"ה' if y[1] == 'תשעה' else y[1].replace("''", '"')
            e['parsha'] = e['parsha'] or rest[:y.start()].strip(' -–'); rest = rest[y.end():].strip(' -–')
        if rest and not e['title']: e['title'] = rest
        e['year'] = e['year'] or year
        if folder in YEARS and not (folder == '1buDaYHK7yFqTjLjnPIdUQ2SJ4BAbRunO' and n <= 491): e['year'] = e['year'] or YEARS[folder]
        if folder not in (WORD, BYNUM, *NEWPDF): continue
        rec = {'id': f['id'], 'name': title, 'bytes': int(f.get('fileSize', 0))}
        if 'נספח' in stem or (folder == WORD and ext.lower() == 'pdf'): e['extra'].append(rec)
        elif ext.lower() == 'pdf': e['pdf'].append(rec)
        else: e['word'].append(rec)
    L, c = names.walk([E[k] for k in sorted(E)], names.NEW()), None
    out = {'name': 'עומק הפשט', 'by': 'מכון הילכתא', 'permission': 'written permission, 28 December 2026', 'conditions': 'no change; name of the machon; names of the writers; a link to them', 'leaflets': L}
    json.dump(out, open(os.path.join(ROOT, 'data', 'gilyonos', 'hilchata.json'), 'w'), ensure_ascii=False, indent=0)
    print(len(L), 'numbers;', sum(bool(e['word']) for e in L), 'with Word;', sum(bool(e['pdf']) for e in L), 'with PDF;', sum(bool(e['word'] and e['pdf']) for e in L), 'with both')
    print('without Word:', [e['n'] for e in L if not e['word']], '| without PDF:', [e['n'] for e in L if not e['pdf']], '| without year:', [e['n'] for e in L if not e['year']])
if __name__ == '__main__': main()
