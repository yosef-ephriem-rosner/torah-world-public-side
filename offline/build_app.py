#!/usr/bin/env python3
"""Put the program files into the offline folder: offline/build_app.py OUTDIR (after pack.py). The page is the site's own public/ code; esbuild + sql.js come from offline/package.json."""
import base64, json, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = sys.argv[1]; APP = os.path.join(OUT, 'app'); PUB = os.path.join(ROOT, 'public')
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'divine_name')); import names as N
os.makedirs(APP, exist_ok=True); rd = lambda *p: open(os.path.join(*p), encoding='utf-8').read()
def wr(n, s): open(os.path.join(APP, n), 'w', encoding='utf-8', newline='\n').write(s)
subprocess.run(['node', os.path.join(HERE, 'bundle.mjs'), os.path.join(APP, 'engine.js')], check=True)
css = rd(PUB, 'fonts.css')
css = re.sub(r'url\(/fonts/([^)]+)\)', lambda m: 'url(data:font/woff2;base64,' + base64.b64encode(open(os.path.join(PUB, 'fonts', m.group(1)), 'rb').read()).decode() + ')', css)
css2 = re.sub(r'url\((["\']?)/', r'url(\1app/', rd(PUB, 'styles.css'))
JS = ['i18n-he.js', 'daf-renderer.js', 'layouts.js', 'links.js', 'shiurim.js', 'handwriting.js', 'topics.js', 'app.js']
for f in JS:
    s, c = N.rewrite(rd(PUB, f)); wr(f, s)
    if any(c.values()): print(f, c)
    m = re.findall(r'''(?:src|href)=\\?["']/[a-z][^"'$]*''', s); print(f, 'absolute paths:', m[:5]) if m else None
for f in ('print.js', 'addon.js'): wr(f, rd(HERE, 'src', f))
wr('build.js', 'window.TWBUILD=' + rd(APP, 'build.json') + ';\n')
for f in ('icon.svg', 'favicon-48.png', 'logo-mark.svg'): shutil.copy(os.path.join(PUB, f), APP)
h = rd(PUB, 'index.html')
h = re.sub(r'<link rel="(?:manifest|preload|apple-touch-icon)"[^>]*>\n?', '', h); h = re.sub(r'<meta (?:property="og|name="twitter)[^>]*>', '', h)
h = re.sub(r'<script>if\("serviceWorker".*?</script>\n?', '', h, flags=re.S)
h = re.sub(r'(src|href)="/([a-z])', r'\1="app/\2', h)
early = """<script>try{if(!localStorage.lang)localStorage.lang='he'}catch(e){}
if(!window.DecompressionStream||!window.indexedDB)document.write('<p style="font:20px Arial;padding:30px;direction:rtl">\\u05d4\\u05d3\\u05e4\\u05d3\\u05e4\\u05df \\u05d9\\u05e9\\u05df \\u05de\\u05d3\\u05d9. / This browser is too old: use Edge or Chrome 90+, or Firefox 113+.</p>')</script>\n"""
i = h.index('<script src="app/i18n-he.js"'); h = h[:i] + early + '<script src="app/build.js"></script>\n<script src="app/engine.js"></script>\n' + h[i:]
h = h.replace('<script src="app/app.js"></script>', '<script src="app/app.js"></script>\n<script src="app/print.js"></script>\n<script src="app/addon.js"></script>')
# styles go into the page itself: from file:// scripts may not read a linked stylesheet, and the daf renderer looks through all of them
for f, c in (('fonts', css), ('styles', css2)): h = h.replace(f'<link rel="stylesheet" href="app/{f}.css">', '<style>' + c + '</style>')
left = re.findall(r'(?:src|href)="/[^"]*"', h); print('left absolute:', left) if left else None
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8', newline='\n').write(h)
shutil.copy(os.path.join(HERE, 'readme_he.txt'), os.path.join(OUT, 'README-hebrew.txt')); shutil.copy(os.path.join(HERE, 'open.bat'), os.path.join(OUT, 'OPEN.bat'))
shutil.copy(os.path.join(HERE, 'node_modules/sql.js/LICENSE'), os.path.join(APP, 'sql.js-LICENSE.txt'))
for f in ('LICENSE', 'NOTICE'): shutil.copy(os.path.join(ROOT, f), os.path.join(APP, f + '.txt'))
print('app files', sum(os.path.getsize(os.path.join(APP, f)) for f in os.listdir(APP)) // 1000, 'KB')
