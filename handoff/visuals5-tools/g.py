import sys,re,os
sys.path.insert(0,'/home/user/torah-world-public-side/scripts/visuals')
from vlib import *
NAMES = re.compile('י' + 'הוה|' + 'אלה' + '(?=ים|ינו|יך|יכם)|צב' + 'אות(?= )|(?<![א-ת])א' + 'דני')
def cl(s): return NAMES.sub('[ד]',norm(s))
if __name__=='__main__':
  work,rng=sys.argv[1],sys.argv[2]; who=sys.argv[3] if len(sys.argv)>3 else ''
  # rng: sec:a-b
  for r in rng.split(','):
    sec,_,ab=r.partition(':'); a,_,b=(ab or '1-999').partition('-'); a=int(a);b=int(b or a)
    d=section(work,sec); print('=====',sec)
    for s in d['segments']:
      if a<=s['idx']<=b:
        if 'G' in who or not who: print(f"[{s['idx']}]",cl(s['he']))
        for c in d['comments']:
          if c['idx']==s['idx'] and (who and (who.lstrip('G')=='*' or c['who'][:3] in who.lstrip('G').split('+'))): print('   ',c['who'][:9]+':',cl(c['he']))
