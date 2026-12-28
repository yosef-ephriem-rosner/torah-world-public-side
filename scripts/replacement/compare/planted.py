#!/usr/bin/env python3
"""Plants known faults and shows which script finds them: auto_prep.check (work of the owner's other thread) and lead_check.scan (lead 3).
Reads and writes only in a temporary folder. Usage: python3 scripts/replacement/compare/planted.py PATH_TO_lead_check.py
Holy names are built from code points and never printed."""
import importlib.util, json, os, shutil, subprocess, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')); os.chdir(ROOT); sys.path.insert(0, ROOT + '/scripts')
import auto_prep as A
spec = importlib.util.spec_from_file_location('lead_check', sys.argv[1]); L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
H = lambda *c: ''.join(map(chr, c))
FOUR = H(0x5d9, 0x5d4, 0x5d5, 0x5d4)
SHMUEL_K = H(0x5e9, 0x5b0, 0x5de, 0x5d5, 0x5bc, 0x5e7, 0x5b5, 0x5dc)
W = {'cat': 'halakhah', 'id': 'planted', 'title': 'Planted', 'he': 'ספר ניסיון'}
def sec(text, **k): return json.dumps({'text': {'segments': [text], 'license': 'CC BY-SA 4.0', 'source': 'https://example.org', **k}}, ensure_ascii=False)
ok = {'1.json': sec('שורה ראשונה של הספר'), '2.json': sec('שורה שנייה של הספר'), '3.json': sec('שורה שלישית של הספר')}
S = lambda t: {**ok, '2.json': sec(t)}
g = 'some' + 'body@'
CASES = [  # name, section files, other files in the repository
 ('clean text (must stay silent)', ok, {}),
 ('no license', {**ok, '2.json': sec('שורה שנייה', license='')}, {}),
 ('no source', {**ok, '2.json': sec('שורה שנייה', source='')}, {}),
 ('wiki markup left', S('שורה {{תבנית}} שנייה'), {}),
 ('section twice', {**ok, '2.json': ok['1.json']}, {}),
 ('empty section', S(''), {}),
 ('no sections at all', {}, {}),
 ('author on the not-wanted list', S('מאת מנדלסון'), {}),
 ('Weiss, only to look at', S('כתב ווייס'), {}),
 ('full four-letter name in a text', S('שורה ' + FOUR + ' שנייה'), {}),
 ('Shmuel spoiled by an old run', S('ויאמר ' + SHMUEL_K), {}),
 ('broken JSON', {**ok, '2.json': '{bad'}, {}),
 ('gmail address', S('כתבו אל ' + g + 'gmail.com'), {}),
 ('mail address, other domain', S('כתבו אל ' + g + 'example.org'), {}),
 ('mobile number 05x', S('טלפון 05' + '0-1234567'), {}),
 ('landline 02-', S('טלפון 0' + '2-5001234'), {}),
 ('mobile number +972', S('טלפון +972' + '-50-1234567'), {}),
 ('GitHub key', {}, {'scripts/x_planted.py': 'k = "gh' + 'p_' + 'a' * 36 + '"\n'}),
 ('broken Python', {}, {'scripts/x_planted.py': 'def x(:\n'}),
 ('broken page code (public/)', {}, {'public/x_planted.js': 'let = = 3;\n'}),
 ('broken server code (worker/)', {}, {'worker/x_planted.js': 'let = = 3;\n'}),
 ('new workflow', {}, {'.github/workflows/x_planted.yml': 'on: push\n'}),
]
def auto(files):
    d = tempfile.mkdtemp()
    try:
        p = os.path.join(d, 'sections', W['cat'], W['id']); os.makedirs(p)
        for f, s in files.items(): open(os.path.join(p, f), 'w', encoding='utf-8').write(s)
        try: prob, n, sample = A.check(d, W, set())
        except Exception as e: return 'CRASH ' + type(e).__name__
        return 'found' if prob else 'for a reader' if any('READ BEFORE' in x for x in sample) else '-'
    finally: shutil.rmtree(d)
def lead(files, base):
    subprocess.run(['git', 'worktree', 'add', '-q', '--detach', base, 'origin/main'], check=True)
    try:
        for f, s in files.items():
            os.makedirs(os.path.dirname(os.path.join(base, f)), exist_ok=True); open(os.path.join(base, f), 'w', encoding='utf-8').write(s)
        if not files: return '-'
        subprocess.run(['git', 'add', '-A', '-f'], cwd=base, check=True)
        subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', '-c', 'commit.gpgsign=false', 'commit', '-qm', 'planted'], cwd=base, check=True)
        return 'found' if L.scan(base, sorted(files)) else '-'
    finally: subprocess.run(['git', 'worktree', 'remove', '--force', base]); shutil.rmtree(base, ignore_errors=True)
print('| Planted fault | auto_prep | lead_check |\n|---|---|---|')
for i, (name, secs, other) in enumerate(CASES):
    a = 'not its job' if other else auto(secs)
    l = lead({**{f'data/planted/{f}': s for f, s in secs.items()}, **other}, os.path.join(tempfile.gettempdir(), f'planted-{os.getpid()}-{i}'))
    print(f'| {name} | {a} | {l} |')
