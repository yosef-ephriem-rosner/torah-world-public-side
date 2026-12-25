import sys,os,json,subprocess,re,difflib
sys.path.insert(0,'/home/user/wt/ocr-b2/ocr'); import run as R
slug='baraita-melekhet-hamishkan'; st=R.load_status(slug)
k,model,eff,mode=int(sys.argv[1]),sys.argv[2],sys.argv[3],sys.argv[4]
d,names=R.strips(slug,k,True)
p=open(R.REPO+'/ocr/prompts/read.txt').read()
prev='\n'.join(open(R.W(slug,'pages',f'n{k-1}.txt')).read().strip().split('\n')[-2:])
p=p.replace('{BOOK}',st['book']).replace('{PAGE}',str(k)).replace('{STRIPS}',', '.join(names)).replace('{GLOSSARY}',R.glossary(slug)).replace('{PREV}',prev)
env=dict(os.environ)
if mode=='5m': env['FORCE_PROMPT_CACHING_5M']='1'
if mode=='nocache': env['DISABLE_PROMPT_CACHING']='1'
cmd=['claude','-p',p,'--model',model,'--effort',eff,'--max-turns','3','--output-format','json','--strict-mcp-config','--tools','Read','--allowedTools','Read','--setting-sources','']
r=subprocess.run(cmd,cwd=d,capture_output=True,text=True,env=env,stdin=subprocess.DEVNULL); j=json.loads(r.stdout); u=j['usage']
t='\n'.join(R.NM.rewrite(l)[0] for l in R.clean_reply(j['result']).split('\n'))
a=t.split(); b=open(R.W(slug,'pages',f'n{k}.txt')).read().split()
sm=difflib.SequenceMatcher(None,a,b,autojunk=False); diff=sum(max(i2-i1,j2-j1) for tag,i1,i2,j1,j2 in sm.get_opcodes() if tag!='equal')
print(k,model,eff,mode,'$%.4f'%j['total_cost_usd'],{x:u.get(x) for x in('input_tokens','cache_creation_input_tokens','cache_read_input_tokens','output_tokens')},'words',len(b),'differ',diff, 'images',len(names))
