# zl.py <bookdir> <k> <line_from> <line_to> <out> [x0 x1]  crop djvu lines (by xml coords) from img/n<k>.jpg
import sys,re
from PIL import Image
d,k,a,b,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
X=open(f'{d}/djvu.xml',encoding='utf-8',errors='replace').read()
objs=re.findall(r'<OBJECT.*?</OBJECT>',X,re.S); obj=objs[k]
W=int(re.search(r'width="(\d+)"',obj).group(1))
lines=re.findall(r'<LINE>(.*?)</LINE>',obj,re.S)
ys=[]
for ln in lines[a:b+1]:
    for c in re.findall(r'coords="([\d,]+)"',ln):
        v=list(map(int,c.split(',')));ys+= [v[1],v[3]]
im=Image.open(f'{d}/img/n{k}.jpg');w,h=im.size;s=w/W
y0=max(0,int(min(ys)*s)-25);y1=min(h,int(max(ys)*s)+25)
x0,x1=(float(sys.argv[6]),float(sys.argv[7])) if len(sys.argv)>7 else (0,1)
c=im.crop((int(x0*w),y0,int(x1*w),y1));c=c.resize((2000,int(2000*c.size[1]/c.size[0])));c.save(out,quality=90)
