from g import *
import sys
# work sec idx list ; who patterns
w,secs=sys.argv[1],sys.argv[2]
for r in secs.split(','):
  s,h=r.split(':')
  d=section('halakhah-mishneh-torah-'+w,s)
  for c in d['comments']:
    if (h=='*' or c['idx'] in map(int,h.split('+'))) and any(k in c['who'] for k in ('Raav','Kessef','LaMelech')): print(s,c['idx'],c['who'][:14],cl(c['he'])[:2500])
