#!/usr/bin/env python3
"""guard.py result.json [base]: may this be shown in a public repository? Exit code 1 = hold the branch. Writes the reason into result.json; a report with private data is removed."""
import json, os, subprocess, sys
ROOT = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip(); sys.path.insert(0, os.path.join(ROOT, 'scripts')); import lead_check as L
p = sys.argv[1]; r = json.load(open(p, encoding='utf-8')); hold = []
if any(rx.search(r.get('report', '') + ' ' + r.get('not_checked', '')) for _, rx in L.PRIVATE): r['report'] = 'The report is not shown: it seems to hold private data.'; r['not_checked'] = ''
if len(sys.argv) > 2:
    files = L.git('diff', '--name-only', sys.argv[2], 'HEAD', cwd=ROOT).split('\n')[:-1]
    hold = [f'{f}: a session may not change this' for f in files if f.startswith(('.github/', 'scripts/wake/')) or f == 'docs/queue.json'] + L.scan(ROOT, files)
    for c in L.TESTS:
        if os.path.exists(os.path.join(ROOT, c[-1])) and subprocess.run(c, cwd=ROOT, capture_output=True, timeout=300).returncode: hold.append('test failed: ' + c[-1])
if hold: r['state'] = 'held'; r['report'] += '\n\nThe branch was not saved: ' + '; '.join(hold[:6]); print(*hold, sep='\n')
json.dump(r, open(p, 'w', encoding='utf-8'), ensure_ascii=False); sys.exit(bool(hold))
