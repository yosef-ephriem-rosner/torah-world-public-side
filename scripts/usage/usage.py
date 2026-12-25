#!/usr/bin/env python3
"""usage.py [probe|report]  Measures the plan allowance from real data. probe: one tiny Haiku call that returns the official percentages; saves them with this machine's spending (list price) since the window began."""
import json,glob,os,sys,subprocess,datetime as D
LOG=os.path.join(os.path.dirname(os.path.abspath(__file__)),'usage_log.jsonl')
# dollars per million tokens: input, output, cache write 1 h, cache write 5 min, cache read (worked out from the costs Claude Code itself reports)
P={'opus':(4,20,8,5,.4),'sonnet':(2,10,4,2.5,.2),'haiku':(.1,.5,.2,.125,.01)}
def calls(t0,t1='9'):
    seen={}
    for f in glob.glob('/root/.claude/projects/**/*.jsonl',recursive=True):
        if os.path.getmtime(f)<D.datetime.fromisoformat(t0.replace('Z','+00:00')).timestamp(): continue
        for l in open(f,errors='ignore'):
            if '"assistant"' not in l or '"usage"' not in l: continue
            try:o=json.loads(l)
            except: continue
            t=o.get('timestamp','')
            if o.get('type')!='assistant' or not (t0<=t<t1): continue
            m=o['message']; seen[m.get('id')]=(t,m.get('model',''),m.get('usage') or {},'ocr' if '-ocr-cache-' in f else 'chat')
    return seen.values()
def cost(model,u):
    p=next((v for k,v in P.items() if k in model),P['opus']); cc=u.get('cache_creation') or {}
    h=cc.get('ephemeral_1h_input_tokens',0); f=cc.get('ephemeral_5m_input_tokens',0)
    if not cc: h=u.get('cache_creation_input_tokens',0) or 0
    return ((u.get('input_tokens') or 0)*p[0]+(u.get('output_tokens') or 0)*p[1]+h*p[2]+f*p[3]+(u.get('cache_read_input_tokens') or 0)*p[4])/1e6
def spent(t0,t1='9'):
    r={'ocr':0,'chat':0}
    for t,m,u,k in calls(t0,t1): r[k]+=cost(m,u)
    return {k:round(v,3) for k,v in r.items()}
def probe():
    r=subprocess.run(['claude','-p','Answer: ok','--model','haiku','--max-turns','1','--output-format','stream-json','--verbose','--strict-mcp-config','--tools','','--setting-sources',''],capture_output=True,text=True,stdin=subprocess.DEVNULL,cwd='/tmp')
    for l in r.stdout.splitlines():
        try:o=json.loads(l)
        except: continue
        if o.get('type')=='rate_limit_event':
            w=o['rate_limit_info']['unifiedWindows']; now=D.datetime.now(D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
            s5=D.datetime.fromtimestamp(w['five_hour']['resetsAt']-18000,D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
            rec={'t':now,'h5':w['five_hour']['utilization'],'wk':w['seven_day']['utilization'],'h5_start':s5,'wk_reset':w['seven_day']['resetsAt'],'spent_here':spent(s5)}
            open(LOG,'a').write(json.dumps(rec)+'\n'); return rec
    raise SystemExit('no usage figures in the answer: '+r.stdout[-300:]+r.stderr[-300:])
if __name__=='__main__':
    if sys.argv[1:2]==['spent']: print(spent(*sys.argv[2:]))
    else: print(json.dumps(probe()))
