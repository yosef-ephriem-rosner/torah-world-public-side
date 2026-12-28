"""Shared helpers for the visuals. A quotation carries "ref" = work/sec/idx/who; check.py opens it again on the live site."""
import json, os, re, urllib.parse, urllib.request
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT, IMG = os.path.join(ROOT, 'public', 'visuals'), os.path.join(ROOT, 'public', 'visuals', 'img')
API = 'https://torah-world.yosefrosner39.workers.dev/api/section'
CACHE = os.environ.get('VZ_CACHE') or os.path.join(ROOT, '.vzcache')
MARKS = re.compile('[\u0591-\u05af\u05b0-\u05bd\u05bf\u05c1\u05c2\u05c4\u05c5\u05c7\u200e\u200f]')
def norm(s):
    s = MARKS.sub('', re.sub('<[^>]+>', '', s)).replace('\u05be', ' ').replace('״', '"').replace('׳', "'").replace('”', '"').replace('“', '"').replace('’', "'").replace('\u05c0', ' ').replace('\u05c3', '')
    return re.sub(r'\s+', ' ', s).strip()
def section(work, sec, fresh=False):
    os.makedirs(CACHE, exist_ok=True); f = os.path.join(CACHE, f'{work}__{sec}.json')
    if fresh or not os.path.exists(f):
        r = urllib.request.Request(f'{API}?work={work}&sec={urllib.parse.quote(str(sec))}', headers={'user-agent': 'Mozilla/5.0'})
        d = urllib.request.urlopen(r, timeout=60).read(); json.loads(d); open(f, 'wb').write(d)
    return json.load(open(f, encoding='utf-8'))
def texts(ref, fresh=False):
    work, sec, idx, who = (ref.split('/') + [''])[:4]; d = section(work, sec, fresh)
    return [norm(c['he']) for c in d['comments'] if c['who'] == who and c['idx'] == int(idx)] if who else [norm(s['he']) for s in d['segments'] if s['idx'] == int(idx)]
def found(quote, ref, fresh=False):
    """every part between the marks of omission must stand in the source, in this order"""
    parts = [norm(p) for p in quote.split('…') if p.strip()]
    for t in texts(ref, fresh):
        i = 0
        for p in parts:
            i = t.find(p, i)
            if i < 0: break
            i += len(p)
        else: return True
    return False
def B(he, en): return {'he': he, 'en': en}
UN = ['', 'א', 'ב', 'ג', 'ד', 'ה', 'ו', 'ז', 'ח', 'ט']; TE = ['', 'י', 'כ', 'ל', 'מ', 'נ', 'ס', 'ע', 'פ', 'צ']
def gem(n):
    if n in (15, 16): return 'ט' + UN[n - 9]
    return (['', 'ק', 'ר', 'ש', 'ת', 'תק', 'תר'][n // 100] + gem(n % 100)) if n >= 100 else TE[n // 10] + UN[n % 10]
def svg(name, w, h, body, wide=False):
    os.makedirs(IMG, exist_ok=True)
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"{" class=\"wide\"" if wide else ""}><style>text{{font-family:"Frank Ruhl Libre","Times New Roman",serif;fill:#1c1a15}}.m{{fill:#5e584b}}.ln{{stroke:#5e584b;fill:none}}.bx,.w{{fill:#fff;stroke:#bbb}}.a{{fill:#1f5f99}}.b{{fill:#96590a}}.c{{fill:#2c7048}}.d{{fill:#7d3f86}}.e{{fill:#8d3b36}}.sa{{stroke:#1f5f99}}.sb{{stroke:#96590a}}.sc{{stroke:#2c7048}}.se{{stroke:#8d3b36}}.en{{display:none}}</style>{body}</svg>\n'
    open(os.path.join(IMG, name), 'w', encoding='utf-8').write(s); return '/visuals/img/' + name
def X(x, y, he, en, size=16, cls='', anchor='middle', weight=400):
    a = f'x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}"'
    # Hebrew runs from right to left: "start" is the right side
    return f'<text {a} direction="rtl" lang="he" class="he {cls}">{he}</text><text {a} direction="ltr" lang="en" class="en {cls}">{en}</text>'
def save(work, data):
    """refuses a visual with a quotation that is not word for word in the source, a holy name written out, or a missing file"""
    bad = []; NAMES = re.compile('י' + 'הוה|' + 'אלה' + '(?:ים|ינו|יך|יכם)|צב' + 'אות(?= )|(?<![א-ת])א' + 'דני')
    def walk(o, vid):
        if isinstance(o, dict):
            if o.get('q') and o.get('ref') and not found(o['q'], o['ref']): bad.append(f'{vid}: not in {o["ref"]}: {o["q"][:70]}')
            if o.get('q') and not o.get('ref'): bad.append(f'{vid}: quotation without ref: {o["q"][:50]}')
            for f in (o['file'].values() if isinstance(o.get('file'), dict) else [o['file']] if o.get('file') else []):
                if not os.path.exists(os.path.join(ROOT, 'public', f.lstrip('/'))): bad.append(f'{vid}: no file {f}')
            for v in o.values(): walk(v, vid)
        elif isinstance(o, list): [walk(v, vid) for v in o]
        elif isinstance(o, str) and NAMES.search(MARKS.sub('', o)): bad.append(f'{vid}: a holy name is written out')
    ids = set()
    for sec, L in data.items():
        for v in L:
            if v.get('same'): continue
            assert v['id'] not in ids, v['id']; ids.add(v['id']); walk(v, v['id'])
            for k in ('at', 'kind', 'title', 'views', 'made'): assert v.get(k), (v['id'], k)
    if bad: raise SystemExit('\n'.join(bad))
    os.makedirs(OUT, exist_ok=True)
    json.dump(data, open(os.path.join(OUT, work + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    index()
    print(work, len(ids), 'visuals,', sum(v.get('checked') is True for L in data.values() for v in L), 'checked')
def index():
    json.dump(sorted(f[:-5] for f in os.listdir(OUT) if f.endswith('.json') and f != 'index.json'), open(os.path.join(OUT, 'index.json'), 'w'))
if __name__ == '__main__': index()
