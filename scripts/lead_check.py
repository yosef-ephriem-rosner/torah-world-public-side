#!/usr/bin/env python3
"""Lead 3's check, joined with the text checks of auto_prep (28 December 2026). The mechanical part of the leading session, without AI. It reads and reports; it changes, merges, uploads and sends nothing.
Usage: python3 scripts/lead_check.py [--out report.md] [--state state.json] [--days 3] [--only live,actions,branches]
Exit code 0 = nothing wrong, 1 = something needs a person. A person (or a paid AI session) decides about merging: see docs/replacement/COMPARISON.md.
1 branches: which claude/* branches hold work that main lacks; does it merge; is there private data, a full holy name, a broken script or a changed workflow in it; do the tests pass on the merged state
2 live: is the site up, did the catalog lose a sefer, is every sefer in the license ledger, do fixed places, 20 other places every day and searches answer, are names spoiled by an old run back
3 actions: failed GitHub runs on main
Counts and places are printed, never the words of a holy name."""
import argparse, csv, json, os, random, re, shutil, subprocess, sys, tempfile, threading, time, urllib.parse, urllib.request
ROOT = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip()
SITE = os.environ.get('TW_SITE', 'https://torah-world.yosefrosner39.workers.dev'); REPO = 'yosef-ephriem-rosner/torah-world-public-side'
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import auto_prep
PRIVATE = [('mail address', re.compile(r'(?<![\w.+-])(?!noreply@|actions@|git@)[\w.+-]{2,}@(?!example\.|[\w.-]*noreply)[\w-]+(?:\.[\w-]+)*\.[a-z]{2,6}\b', re.I)), ('phone number', re.compile(r'(?<![\d./=_-])(?:\+972[- ]?|0)(?:5\d|7\d|[2-489])[- ]?\d{3}[- ]?\d{4}(?![\d./])')), ('key', re.compile(r'(?:ghp_|github_pat_|sk-ant-|AKIA)[A-Za-z0-9_-]{12,}'))]
PLACES = ['tanakh-genesis/1', 'bavli-berakhot/2a', 'bavli-bava-batra/29b', 'yerushalmi-berakhot/9.2', 'tanakh-i-samuel/3', 'tanakh-proverbs/31']
SEARCHES = [('ויקרא שמואל', 'tanakh-i-samuel'), ('דברי למואל מלך', 'tanakh-proverbs')]
QOF_NAMES = re.compile('(?:ש[\u0591-\u05c7]*מ|ל[\u0591-\u05c7]*מ|ש[\u0591-\u05c7]*ב)[\u0591-\u05c7]*ו[\u0591-\u05c7]*ק[\u0591-\u05b4]*\u05b5[\u0591-\u05c7]*ל(?![\u05d0-\u05ea])')   # Shmuel, Lemuel, Shevuel with a kuf: an old mistake

def git(*a, cwd=ROOT, ok=False):
    r = subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True)
    if r.returncode and not ok: raise RuntimeError(' '.join(a[:3]) + ': ' + r.stderr.strip()[:300])
    return r.stdout if not ok else r
def get(url, t=15): return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (site check)'}), timeout=t).read()
WAIT, LIMIT, EACH = 20, 100, 15   # seconds: before the second look, for the whole of live(), for one question

def look(jobs, t, window):
    """asks 4 at a time; jobs: {name: function(t) -> fault or ''}. -> {name: fault or ''}; a job that could not get its full t seconds inside the window is not asked and is missing.
    Daemon threads, because the timeout of urlopen holds for each address and each read, not for the whole answer"""
    end = time.monotonic() + window; todo, begun, done, lock = list(jobs), [], {}, threading.Lock()
    def work():
        while True:
            with lock:
                if not todo or time.monotonic() + t > end: return
                k = todo.pop(0); begun.append(k)
            try: x = jobs[k](t)
            except Exception as e: x = f'{k}: no answer ({type(e).__name__})'
            with lock: done[k] = x
    ts = [threading.Thread(target=work, daemon=True) for _ in range(min(4, len(jobs)))]
    for x in ts: x.start()
    for x in ts: x.join(max(0, end - time.monotonic()))
    with lock: return {k: done.get(k, f'{k}: no answer (too slow)') for k in begun}

def node_check(p, s):
    """0 = parses, as a script or as a module"""
    a = subprocess.run(['node', '--check', p], capture_output=True).returncode
    return a and subprocess.run(['node', '--input-type=module', '--check'], input=s.encode(), capture_output=True).returncode
def scan(tree, files):
    """the changed files of a branch, as they stand after the merge"""
    sys.path.insert(0, os.path.join(ROOT, 'scripts/divine_name')); import names
    bad = []
    for f in files:
        p = os.path.join(tree, f)
        if f.startswith('.github/workflows/'): bad.append(f'{f}: a workflow changed or is new, a person must read it')
        if not os.path.isfile(p) or os.path.getsize(p) > 8e6: continue
        try: s = open(p, encoding='utf-8').read()
        except UnicodeDecodeError: continue
        added = '\n'.join(l[1:] for l in git('diff', 'origin/main', 'HEAD', '--', f, cwd=tree).splitlines() if l.startswith('+') and not l.startswith('+++'))
        for name, rx in PRIVATE:
            n = len(rx.findall(added))
            if n: bad.append(f'{f}: {n} x {name}')
        if f.startswith(('public/', 'data/', 'docs/')) and re.search('[\u05d0-\u05ea]', added):
            n = sum(names.rewrite(added)[1].values())
            if n: bad.append(f'{f}: {n} places with a full holy name')
            if QOF_NAMES.search(added): bad.append(f'{f}: Shmuel, Lemuel or Shevuel with a kuf')
        if f.endswith('.json'):
            try: d = json.loads(s)
            except ValueError as e: bad.append(f'{f}: no valid JSON ({e})'); d = None
            if isinstance(d, dict) and isinstance(d.get('text'), dict) and 'segments' in d['text']: bad += [f'{f}: {x}' for x in auto_prep.section_faults(d)[0]]
        if f.endswith(('.js', '.mjs')) and f.startswith(('public/', 'worker/', 'scripts/', 'tests/')) and shutil.which('node') and node_check(p, s): bad.append(f'{f}: does not parse')
        if f.endswith('.py'):
            try: compile(s, f, 'exec')
            except SyntaxError as e: bad.append(f'{f}: {e}')
    return bad

TESTS = [['python3', 'scripts/divine_name/test_shmuel.py'], ['node', '--experimental-sqlite', 'tests/visual_votes.mjs']]
def branches(days):
    if git('rev-parse', '--is-shallow-repository').strip() == 'true': git('fetch', '-q', '--unshallow', 'origin')   # a partial copy shows conflicts that do not exist
    git('fetch', '-q', 'origin', '+refs/heads/*:refs/remotes/origin/*'); out, todo = [], 0; since = time.time() - days * 86400
    for l in git('for-each-ref', '--sort=-committerdate', '--format=%(refname:short) %(committerdate:unix)', 'refs/remotes/origin/claude').splitlines():
        b, t = l.split()
        if int(t) < since: continue
        n = int(git('rev-list', '--count', '--no-merges', f'origin/main..{b}')); short = b.replace('origin/', '')
        if not n: continue
        d = tempfile.mkdtemp(prefix='lead-'); 
        try:
            git('worktree', 'add', '-q', '--detach', d, 'origin/main'); m = git('-c', 'user.name=check', '-c', 'user.email=check@example.invalid', 'merge', '--no-edit', b, cwd=d, ok=True)
            if m.returncode: out.append(f'* **{short}**: {n} commits, CONFLICT in ' + ', '.join(git('diff', '--name-only', '--diff-filter=U', cwd=d).split()[:6])); todo += 1; continue
            files = git('diff', '--name-only', 'origin/main', 'HEAD', cwd=d).split('\n')[:-1]
            if not files: continue
            bad = scan(d, files)
            for c in TESTS:
                if shutil.which(c[0]) and os.path.exists(os.path.join(d, c[-1])):
                    r = subprocess.run(c, cwd=d, capture_output=True, text=True, timeout=120)
                    if r.returncode: bad.append('test failed: ' + c[-1])
            site = [f for f in files if f.startswith(('public/', 'worker/'))]; todo += 1
            out.append(f'* **{short}**: {n} commits, {len(files)} files, {len(site)} of them change the site; last: {git("log", "-1", "--format=%s", b).strip()[:110]}' + ''.join(f'\n  * LOOK: {x}' for x in bad[:12]) + ('' if bad else '\n  * mechanical checks passed; the content still needs a reader'))
        finally: git('worktree', 'remove', '--force', d, ok=True); shutil.rmtree(d, ignore_errors=True)
    return out or ['* nothing new'], todo

def live(state):
    """a fault counts only if it is there again in a second look, WAIT seconds later"""
    out, bad, stop, cat = [], 0, time.monotonic() + LIMIT, {}
    def catalog(t):
        cat.clear(); b = json.loads(get(SITE + '/api/catalog', t))['books']; i = {x['id'] for x in b}; cat.update(books=b, ids=sorted(i))
        return 'a sefer is gone' if set(state.get('ids') or i) - i else ''
    fault = look({'catalog': catalog}, EACH, EACH * 1.1)['catalog']
    if fault: time.sleep(WAIT); fault = look({'catalog': catalog}, EACH, EACH * 1.1)['catalog']
    if not cat: return [f'* **the catalog does not answer**, asked twice: {fault}'], 1
    books, ids = cat['books'], cat['ids']
    old = state.get('ids') or ids; gone, new = sorted(set(old) - set(ids)), sorted(set(ids) - set(old)); bad += bool(gone)
    out.append(f'* {len(ids)} seforim' + (f', new: {", ".join(new[:12])}' if new else '') + (f', **GONE: {", ".join(gone[:12])}**' if gone else ''))
    with open(os.path.join(ROOT, 'docs/ledger/ledger.csv'), encoding='utf-8') as fh: have = {x['book_id'] for x in csv.DictReader(fh) if x['license']}
    miss = [i for i in ids if i not in have]; bad += bool(miss); out.append(f'* **not in the license ledger: {", ".join(miss[:12])}**' if miss else '* every sefer is in the license ledger')
    day = random.Random(time.strftime('%Y%m%d')); more = [f"{b['id']}/{day.choice(b['secs'])}" for b in day.sample([b for b in books if b.get('secs')], 20)]
    def place(p, t):
        w, s = p.split('/'); x = json.dumps(json.loads(get(f'{SITE}/api/section?work={w}&sec={s}', t)), ensure_ascii=False)
        return f'{p}: almost empty' if len(x) < (500 if p in PLACES else 120) else f'{p}: Shmuel, Lemuel or Shevuel with a kuf' if QOF_NAMES.search(x) else ''
    def search(q, t):
        r = json.loads(get(SITE + '/api/search?q=' + urllib.parse.quote(q[0]), t))
        return '' if any(x.get('work') == q[1] for x in r.get('text', [])) else f'search: {q[1]} not on the first page'
    jobs = {**{p: lambda t, p=p: place(p, t) for p in PLACES + more}, **{f'search {q[1]}': lambda t, q=q: search(q, t) for q in SEARCHES}}
    window = (stop - time.monotonic() - WAIT) / 2; each = min(EACH, window / 2)
    one = look(jobs, each, window); again = {k: jobs[k] for k, x in one.items() if x}; two = {}
    if again: time.sleep(WAIT); two = look(again, each, window)
    f = [x for x in two.values() if x]; left = len(jobs) - len(one) + len(again) - len(two); good = len(jobs) - len(f) - left
    out += [f'* **{x}**' for x in f]
    if good: out.append(f'* {good} of {len(jobs)} places and searches answer rightly' + (f', {len(two) - len(f)} of them only in the second look' if len(two) > len(f) else ''))
    if left: out.append(f'* {left} places or searches not judged: too slow to ask them all, and the failed ones twice, in {LIMIT} seconds')
    state['ids'] = ids if not gone else old
    return out, bad + len(f)

def actions():
    h = {'User-Agent': 'site-check', **({'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN']} if os.environ.get('GITHUB_TOKEN') else {})}
    try: runs = json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.github.com/repos/{REPO}/actions/runs?branch=main&per_page=60', headers=h), timeout=30))['workflow_runs']
    except Exception as e: return [f'* could not read the runs ({type(e).__name__})'], 0
    last = {}; [last.setdefault(r['name'], r) for r in runs]; f = [r for r in last.values() if r['conclusion'] in ('failure', 'timed_out', 'startup_failure')]
    return [f'* **{r["name"]} failed**, {r["created_at"]}: {r["html_url"]}' for r in f] or [f'* the last run of each of {len(last)} workflows did not fail'], len(f)

def main():
    a = argparse.ArgumentParser(); a.add_argument('--out'); a.add_argument('--state', default='lead_state.json'); a.add_argument('--days', type=int, default=3); a.add_argument('--only', default='branches,live,actions'); a = a.parse_args()
    state = json.load(open(a.state)) if os.path.exists(a.state) else {}; txt, wrong = [f'# Torah World check, {time.strftime("%Y-%m-%d %H:%M", time.gmtime())} UTC'], 0
    for name, title, f in (('live', 'The live site', lambda: live(state)), ('actions', 'GitHub runs', actions), ('branches', 'Work waiting for a decision', lambda: branches(a.days))):
        if name in a.only.split(','):
            try: l, n = f()
            except Exception as e: l, n = [f'* **the check itself failed**: {type(e).__name__}: {str(e)[:200]}'], 1
            txt += ['', f'## {title}', *l]; wrong += n
    s = '\n'.join(txt) + '\n'; print(s); json.dump(state, open(a.state, 'w'))
    if a.out: open(a.out, 'w', encoding='utf-8').write(s)
    if os.environ.get('GITHUB_STEP_SUMMARY'): open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8').write(s)
    sys.exit(1 if wrong else 0)
if __name__ == '__main__': main()
