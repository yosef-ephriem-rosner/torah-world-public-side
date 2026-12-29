#!/usr/bin/env python3
"""No AI, no network: python3 scripts/wake/test_wake.py"""
import os, stat, sys, tempfile, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import wake as W
assert W.PER_DAY == 1; W.PER_DAY = 3
A, B = {'id': 'a', 'job': 'x'}, {'id': 'b', 'job': 'y', 'kind': 'review'}; st = {}
assert W.pick([], st)[0] is None and W.pick([A, B], st)[0]['id'] == 'a'
W.finish(A, {'state': 'not_started', 'report': 'r'}, st); assert W.pick([A, B], st)[0]['id'] == 'a' and not st            # a pause for usage is no try
W.finish(A, {'state': 'failed', 'report': 'r'}, st); assert W.pick([A, B], st)[0]['tries'] == 1                       # second try
W.finish(A, {'state': 'stopped', 'report': 'r'}, st); assert W.pick([A, B], st)[0]['id'] == 'b'                           # no third try
W.finish(B, {'state': 'done', 'report': 'r'}, st); assert W.pick([A, B, {'id': 'c', 'job': ''}], st)[1].startswith('3 sessions')
assert W.pick([A, B, {'id': 'c', 'job': ''}], st, '2000-01-01')[0]['id'] == 'c' and W.pick([A, B], st, '2000-01-01')[0] is None
# a stand-in for claude: checks the usage brake, the arguments and a broken answer
d = tempfile.mkdtemp(); fake = os.path.join(d, 'claude'); os.environ['PATH'] = d + ':' + os.environ['PATH']
def play(five, week, answer):
    open(fake, 'w').write(f'''#!{sys.executable}
import sys,json
open({d!r}+"/args","a").write(json.dumps(sys.argv)+"\\n")
if "stream-json" in sys.argv: print(json.dumps({{"type":"rate_limit_event","rate_limit_info":{{"unifiedWindows":{{"five_hour":{{"utilization":{five}}},"seven_day":{{"utilization":{week}}}}}}}}}))
else: print({answer!r})'''); os.chmod(fake, 0o755); open(d + '/args', 'w').close(); return W.run(B, 'brief')
good = json.dumps({'structured_output': {'state': 'done', 'report': 'ok', 'not_checked': ''}, 'total_cost_usd': .2, 'num_turns': 3, 'usage': {}})
r = play(.1, .1, good); assert r['state'] == 'done' and r['dollars'] == .2; a = [json.loads(l) for l in open(d + '/args')]; assert len(a) == 2 and '--strict-mcp-config' in a[1] and 'medium' in a[1] and 'claude-sonnet-5-6' in a[1]
assert W.model({'level': 'simple'}) == ('haiku', None) and W.model({'level': 'simple', 'tries': 1})[0] == 'claude-opus-5-6' and W.model({})[0] == 'claude-sonnet-5-6'
assert play(.9, .1, good)['state'] == 'not_started' and play(.1, .9, good)['state'] == 'not_started' and len(open(d + '/args').readlines()) == 1
assert play(.1, .1, 'boom')['state'] == 'failed' and play(.1, .1, '{"subtype":"error_max_turns"}')['state'] == 'stopped'
g = tempfile.mkdtemp(); here = os.getcwd(); os.chdir(g); run = lambda *a: subprocess.run(a, check=True, capture_output=True)
run('git', 'init', '-q'); open('old.txt', 'w').write('1\n'); run('git', 'add', '.'); run('git', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-qm', 'x'); open('old.txt', 'w').write('2\n'); open('new.txt', 'w').write('n\n'); open('.bashrc', 'w').close()
p = W.patch('HEAD', os.path.join(d, 'p')).decode(); assert '+2' in p and 'new.txt' in p and '.bashrc' not in p; os.chdir(here)
if os.path.exists(os.path.join(os.path.dirname(W.__file__), 'items.py')):
    import items as I, checks as C
    r = tempfile.mkdtemp(); os.makedirs(r + '/data/catalog'); f = r + '/data/catalog/zz-gilyonos-x.json'
    json.dump({'a': {'secLabels': {'1': '1 \u00b7 t', '2': '2 \u00b7'}}}, open(f, 'w')); t = C.titles(r); assert len(t) == 1 and ': 2' in t[0]['job'] and t[0]['level'] == 'simple'
    json.dump({'a': {'secLabels': {'1': '1 \u00b7 t'}}}, open(f, 'w')); assert C.titles(r) == []
    assert C.plain('<b>\u05d0\u05b8\u05be\u05d1</b>') == '\u05d0 \u05d1' and C.variant('\u05d0\u05d5\u05e8 \u05d8\u05d5\u05d1', 0) != '\u05d0\u05d5\u05e8 \u05d8\u05d5\u05d1'
    for t, want in (("'2027-04-22T08:00Z'", True), ("'2027-04-21T06:00Z'", False), ("'2027-04-21T12:00Z'", True), ("'2027-04-25T08:00Z'", False), ("'2027-06-11T08:00Z'", True), ("'2026-12-29T08:00Z'", False), ("'2027-10-02T08:00Z'", True)): os.environ['WAKE_NOW'] = t; assert I.rest() == want, t
print('all right')
