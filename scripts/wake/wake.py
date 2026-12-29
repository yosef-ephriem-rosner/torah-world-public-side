#!/usr/bin/env python3
"""wake.py: scripts look for work; a small fresh Claude session starts only when there is some, does ONE job and ends.
  wake.py pick   --items items.json --state state.json --out job.json      choose one job (no AI). Prints wake=true or wake=false
  wake.py run    --job job.json --brief brief.md --out result.json         one slim session, in the current git folder
  wake.py patch  --base COMMIT --out job.patch                             what the session changed, without the empty placeholder files of its sandbox
  wake.py finish --job job.json --result result.json --state state.json    note what was done (no AI), prints the report
items.json: a list, most important first: {"id": "stable name", "job": "what to do and how to see that it is right", "kind": "fix" or "review"}
An id is tried at most TRIES times; give a changed problem a new id. Settings: environment variables below."""
import argparse, datetime as D, json, os, re, subprocess, sys, time
E = os.environ.get
SIMPLE, REPAIR, STRONG = E('WAKE_SIMPLE', 'haiku'), E('WAKE_MODEL', 'claude-sonnet-5-6'), E('WAKE_STRONG', 'claude-opus-5-6')
EFFORT = E('WAKE_EFFORT', 'medium')
PER_DAY, TRIES = int(E('WAKE_PER_DAY', '1')), int(E('WAKE_TRIES', '2'))
TURNS, DOLLARS, MINUTES = E('WAKE_TURNS', '40'), E('WAKE_DOLLARS', '1'), int(E('WAKE_MINUTES', '40'))   # dollars: list price, a brake and not a bill
MAX_5H, MAX_WEEK = float(E('WAKE_MAX_5H', '0.7')), float(E('WAKE_MAX_WEEK', '0.85'))                    # share of the plan's limits already used
TOOLS = 'Bash,Read,Edit,Write,Glob,Grep'
SLIM = ['--strict-mcp-config', '--setting-sources', '', '--disable-slash-commands', '--no-session-persistence']   # no connectors, plugins, hooks, skills, CLAUDE.md
ANSWER = {'type': 'object', 'additionalProperties': False, 'required': ['state', 'report', 'not_checked'], 'properties': {
    'state': {'enum': ['done', 'nothing_to_do', 'blocked', 'owner_must_decide']}, 'report': {'type': 'string'}, 'not_checked': {'type': 'string'}}}

def load(p, d):
    try: return json.load(open(p, encoding='utf-8'))
    except FileNotFoundError: return d
def save(p, x): json.dump(x, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def output(**k):
    s = ''.join(f'{a}={b}\n' for a, b in k.items()); print(s, end='')
    if E('GITHUB_OUTPUT'): open(E('GITHUB_OUTPUT'), 'a').write(s)
today = lambda: D.datetime.now(D.timezone.utc).strftime('%Y-%m-%d')

def pick(items, state, day=None):
    day = day or today(); seen = state.get('seen', {})
    if sum(r['day'] == day for r in state.get('runs', [])) >= PER_DAY: return None, f'{PER_DAY} sessions ran today already'
    for i in items:
        s = seen.get(i['id'], {})
        if s.get('closed') or s.get('tries', 0) >= TRIES: continue
        return {**i, 'tries': s.get('tries', 0)}, 'work found'
    return None, 'nothing new'

def claude(prompt, *more, env=None, minutes=5):
    return subprocess.run(['claude', '-p', *SLIM, *more], input=prompt, capture_output=True, text=True, timeout=minutes * 60, env=env)

def usage():
    """share of the 5-hour and weekly limit that is used, by one tiny Haiku call; None if the answer holds no figures"""
    r = claude('Answer: ok', '--model', 'haiku', '--max-turns', '1', '--tools', '', '--system-prompt', 'Answer: ok', '--output-format', 'stream-json', '--verbose')
    for l in r.stdout.splitlines():
        if '"rate_limit_event"' not in l: continue
        w = (json.loads(l).get('rate_limit_info') or {}).get('unifiedWindows') or {}
        if 'five_hour' in w and 'seven_day' in w: return w['five_hour']['utilization'], w['seven_day']['utilization']
    return None

def model(job):
    """(model, effort): Haiku for simple judgment, Sonnet for repairs, Opus only after a failed try"""
    if job.get('tries'): return STRONG, EFFORT
    return (SIMPLE, None) if job.get('level') == 'simple' else (REPAIR, EFFORT)

def run(job, brief):
    u = usage()
    if u is None: return {'state': 'not_started', 'report': 'The usage figures could not be read (token missing or expired?), so nothing was started.', 'not_checked': ''}
    if u[0] >= MAX_5H or u[1] >= MAX_WEEK: return {'state': 'not_started', 'report': f'Usage is at {u[0]:.0%} of the 5-hour and {u[1]:.0%} of the weekly limit, so nothing was started.', 'not_checked': ''}
    rule = 'Only read and judge. Change no file.' if job.get('kind') == 'review' else 'Change the files in this folder. Do not commit or push; a script does that.'
    env = {**os.environ, 'CLAUDE_CODE_SUBPROCESS_ENV_SCRUB': '1'}   # commands of the session cannot see the Claude token
    m, effort = model(job)
    if m == SIMPLE: rule += ' If you are not sure of the result, report state "blocked": a stronger model then takes the job.'
    t = time.time()
    try: r = claude(f'YOUR ONE JOB\n{job["job"]}\n\n{rule}\nYou have {MINUTES} minutes and {TURNS} steps. Stop well before that: the report is your last step.', '--model', m, *(['--effort', effort] if effort else []), '--tools', TOOLS, '--allowedTools', TOOLS, '--system-prompt', brief,
                    '--max-turns', TURNS, '--max-budget-usd', DOLLARS, '--json-schema', json.dumps(ANSWER), '--output-format', 'json', env=env, minutes=MINUTES)
    except subprocess.TimeoutExpired: return {'state': 'stopped', 'report': f'Stopped after {MINUTES} minutes.', 'not_checked': 'everything'}
    try: o = json.loads(r.stdout)
    except ValueError: return {'state': 'failed', 'report': 'Claude did not start: ' + (r.stderr or r.stdout).strip()[:300], 'not_checked': 'everything'}
    a = o.get('structured_output') or {'state': 'stopped', 'report': f'Ended without a report ({o.get("subtype")}).', 'not_checked': 'everything'}
    x = o.get('usage') or {}
    return {**a, 'model': m, 'dollars': round(o.get('total_cost_usd') or 0, 3), 'turns': o.get('num_turns'), 'minutes': round((time.time() - t) / 60, 1), 'read_again': x.get('cache_read_input_tokens'), 'usage_before': u}

def patch(base, out):
    git = lambda *a: subprocess.run(['git', *a], check=True, capture_output=True).stdout
    git('add', '-u'); new = [f for f in git('ls-files', '-oz', '--exclude-standard').decode().split('\0') if f and not re.search(r'(^|/)(__pycache__|node_modules)/', f) and os.path.isfile(f) and not os.path.islink(f) and os.path.getsize(f)]
    if new: git('add', '--', *new)
    p = git('diff', '--cached', '--binary', base); open(out, 'wb').write(p); print(len(p), 'bytes'); return p

def finish(job, res, state, branch=''):
    if res['state'] != 'not_started':   # a pause for usage is no try
        s = state.setdefault('seen', {}).setdefault(job['id'], {'tries': 0}); s['tries'] += 1; s['last'] = res['state']
        if res['state'] in ('done', 'nothing_to_do', 'owner_must_decide'): s['closed'] = True
        state.setdefault('runs', []).append({'day': today(), 'id': job['id'], 'branch': branch, **{k: res.get(k) for k in ('state', 'report', 'not_checked', 'model', 'dollars', 'minutes')}}); state['runs'] = state['runs'][-60:]
    return f'## {job["id"]}: {res["state"]}\n{res["report"]}\n\n' + (f'Not checked: {res["not_checked"]}\n\n' if res.get('not_checked') else '') + (f'Branch: `{branch}`\n\n' if branch else '') + (f'{res["minutes"]} minutes, {res["turns"]} steps, {res.get("model")}, ${res["dollars"]} at list price (a measure, not a bill)\n' if res.get('dollars') else '')

def main():
    a = argparse.ArgumentParser(); a.add_argument('do', choices=['pick', 'run', 'patch', 'finish'])
    for f in ('items', 'state', 'job', 'brief', 'result', 'out', 'branch', 'base'): a.add_argument('--' + f, default='')
    a = a.parse_args()
    if a.do == 'pick':
        job, why = pick(load(a.items, []), load(a.state, {})); print(why)
        if job: save(a.out, job)
        output(wake='true' if job else 'false', id=re.sub(r'[^\w.-]+', '-', job['id'])[:60] if job else '')
    elif a.do == 'run':
        r = run(load(a.job, {}), open(a.brief, encoding='utf-8').read()); save(a.out, r); print(r['state'])   # the report is shown after the check for private data
    elif a.do == 'patch': patch(a.base, a.out)
    else:
        st = load(a.state, {}); s = finish(load(a.job, {}), load(a.result, {'state': 'failed', 'report': 'The session left no result.', 'not_checked': 'everything'}), st, a.branch); save(a.state, st); print(s)
        if E('GITHUB_STEP_SUMMARY'): open(E('GITHUB_STEP_SUMMARY'), 'a', encoding='utf-8').write(s)
if __name__ == '__main__': main()
