#!/usr/bin/env python3
"""Helper for the handwriting agent (a Claude Code scheduled task). Env: HW_SITE (default https://torah-world.yosefrosner39.workers.dev), HW_AGENT_TOKEN.
  agent.py pending                      -> JSON list of waiting jobs
  agent.py fetch <id> <outdir>          -> claims the job and downloads page images to <outdir>/page-1.jpg ...
  agent.py submit <id> <result.json>    -> {"text": "...", "unclear": [{"page":1,"line":"3","text":"?","note":"..."}], "note": "...", "status": "ok|failed"}
"""
import json, os, sys, urllib.request
SITE = os.environ.get('HW_SITE', 'https://torah-world.yosefrosner39.workers.dev').rstrip('/')
TOK = os.environ.get('HW_AGENT_TOKEN') or sys.exit('set HW_AGENT_TOKEN')
def call(path, data=None, raw=False):
    r = urllib.request.Request(SITE + path, data=None if data is None else json.dumps(data).encode(), headers={'authorization': 'Bearer ' + TOK, 'content-type': 'application/json', 'user-agent': 'tw-hw-agent'})
    b = urllib.request.urlopen(r, timeout=120).read(); return b if raw else json.loads(b)
c = sys.argv[1] if len(sys.argv) > 1 else ''
if c == 'pending': print(json.dumps(call('/api/hw/agent/pending'), ensure_ascii=False, indent=1))
elif c == 'fetch':
    i, d = sys.argv[2], sys.argv[3]; os.makedirs(d, exist_ok=True)
    if not call(f'/api/hw/agent/{i}/claim', {})['ok']: sys.exit('already claimed')
    job = [j for j in call('/api/hw/agent/pending')['jobs'] if str(j['id']) == i] or [None]
    ex = (job[0] or {}).get('exts', '').split(',') if job[0] else []
    for n in range(int((job[0] or {}).get('pages', 12))):
        try: open(f'{d}/page-{n+1}.{(ex[n] if n < len(ex) else "jpg")}', 'wb').write(call(f'/api/hw/agent/{i}/img/{n}', raw=True))
        except Exception: break
    print('saved to', d)
elif c == 'submit': print(call(f'/api/hw/agent/{sys.argv[2]}/result', json.load(open(sys.argv[3]))))
else: sys.exit(__doc__)
