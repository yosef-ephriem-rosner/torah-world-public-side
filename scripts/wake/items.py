#!/usr/bin/env python3
"""Torah World: what is there to do? No AI, changes nothing. items.py --state lead_state.json --out items.json
Order: the live site is broken, a GitHub run failed, a script check (checks.py) failed, the lead's queue (docs/queue.json), a waiting branch that changes the site."""
import argparse, hashlib, json, os, re, subprocess, sys, time
ROOT = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip(); sys.path.insert(0, os.path.join(ROOT, 'scripts')); import lead_check as L
import checks as C
key = lambda s: hashlib.sha1(re.sub(r'\d+', '', s).encode()).hexdigest()[:8]
def rest():
    """Yom Tov in Israel, or its eve after 12:00. Shabbat is not in the schedule."""
    js = "const f=new Intl.DateTimeFormat('en-u-ca-hebrew',{day:'numeric',month:'long',timeZone:'Asia/Jerusalem'}),h=+new Intl.DateTimeFormat('en',{hour:'numeric',hourCycle:'h23',timeZone:'Asia/Jerusalem'}).format(D),y=['1 Tishri','2 Tishri','10 Tishri','15 Tishri','22 Tishri','15 Nisan','21 Nisan','6 Sivan'],is=d=>y.includes(f.format(d).split(' ').sort().join(' '));console.log(is(D)||h>=12&&is(new Date(+D+864e5)))"
    return subprocess.check_output(['node', '-e', f"const D=new Date({os.environ.get('WAKE_NOW', '')});" + js], text=True).strip() == 'true'
def items(state):
    out = []; week = time.strftime('%G-%V')
    lines, n = L.live(state)
    if n:
        bad = '\n'.join(l for l in lines if '**' in l); out.append({'id': f'site-{key(bad)}-{week}', 'job': f'The check scripts/lead_check.py reports about the live site:\n{bad}\nFind the cause in this repository and repair it. If the cause is not in the repository, say what it is.'})
    lines, n = L.actions()
    for l in lines if n else []:
        name = re.search(r'\*\*(.+?) failed\*\*', l); url = re.search(r'https://\S+', l)
        if name: out.append({'id': f'run-{key(name[1])}-{(url[0] if url else "").split("/")[-1]}', 'job': f'The GitHub workflow "{name[1]}" failed: {url[0] if url else ""}\nIts jobs can be read without a login at https://api.github.com/repos/{L.REPO}/actions/runs/<number>/jobs. Find the cause in .github/workflows and the script it runs. Repair the script. A change to a workflow file is refused by the saving script: describe it in the report.'})
    out += C.run(['titles', 'search', 'phone'] if os.environ.get('WAKE_CHECKS') == '1' else ['titles'])
    for q in json.load(open(os.path.join(ROOT, 'docs/queue.json'), encoding='utf-8')) if os.path.exists(os.path.join(ROOT, 'docs/queue.json')) else []: out.append({'id': 'queue-' + q['id'], 'job': q['job'], 'kind': q.get('kind', 'fix'), 'level': q.get('level', 'repair')})
    lines, _ = L.branches(4)
    for l in lines:
        m = re.match(r'\* \*\*(\S+?)\*\*: .*?(\d+) of them change the site', l)
        if m and int(m[2]) and not m[1].startswith('claude/auto-'):
            sha = L.git('rev-parse', '--short', 'origin/' + m[1]).strip(); out.append({'id': f'review-{m[1]}-{sha}', 'kind': 'review', 'job': f'The branch origin/{m[1]} waits. The mechanical check says:\n{l}\nRead `git log origin/main..origin/{m[1]}` and the changes. Is it true, is the license right, does it help a reader, does it break anything? Answer: merge, merge after named repairs, or do not merge, and why.'})
    return out
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--state', default='lead_state.json'); a.add_argument('--out', default='items.json'); a = a.parse_args()
    st = json.load(open(a.state)) if os.path.exists(a.state) else {}
    if rest(): r = []; print('Yom Tov: nothing is started')
    else: r = items(st)
    json.dump(r, open(a.out, 'w'), ensure_ascii=False, indent=1); json.dump(st, open(a.state, 'w')); print('\n'.join(i['id'] for i in r) or 'nothing to do')
