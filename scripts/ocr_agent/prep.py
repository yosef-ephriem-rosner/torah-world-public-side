# prep.py <bookdir> <archive_id> <page>  -> downloads full image, makes top/bottom crops, prints djvu lines with index
import sys, re, html, json, os, urllib.request
from PIL import Image
d, aid, k = sys.argv[1], sys.argv[2], int(sys.argv[3])
os.makedirs(f'{d}/img', exist_ok=True)
fp = f'{d}/img/n{k}.jpg'
if not os.path.exists(fp):
    req = urllib.request.Request(f'https://archive.org/download/{aid}/page/n{k}_w2400.jpg', headers={'user-agent': 'TorahWorldBot/1.0'})
    open(fp, 'wb').write(urllib.request.urlopen(req, timeout=120).read())
im = Image.open(fp); w, h = im.size
parts = int(sys.argv[4]) if len(sys.argv) > 4 else 2
for i in range(parts):
    t = max(0, int(h*i/parts) - 40); b = min(h, int(h*(i+1)/parts) + 40)
    c = im.crop((0, t, w, b)); c = c.resize((1600, int(1600*(b-t)/w))) if w > 1600 else c; c.save(f'{d}/img/n{k}_{i}.jpg', quality=88)
print('size', w, h)
if '--ocr' in sys.argv:
    X = open(f'{d}/djvu.xml', encoding='utf-8', errors='replace').read()
    obj = re.findall(r'<OBJECT.*?</OBJECT>', X, re.S)[k]
    for i, ln in enumerate(re.findall(r'<LINE>(.*?)</LINE>', obj, re.S)):
        print(i, ' '.join(html.unescape(x) for x in re.findall(r'<WORD[^>]*>(.*?)</WORD>', ln, re.S)))
