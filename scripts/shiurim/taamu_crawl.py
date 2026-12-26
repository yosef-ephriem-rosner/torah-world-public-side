"""List every recording of taamu.co.il (Rav Boaz Shalom) with its series page: data/shiurim/taamu.json. Links only, no audio is downloaded.
Permission: https://taamu.co.il/?p=146923 (section on downloading files): free spreading in any media, unchanged, no payment, source named, direct link.
Polite: 2 requests at a time. Usage: python3 taamu_crawl.py CACHE_DIR"""
import re, html, json, os, sys, hashlib, subprocess, time
from concurrent.futures import ThreadPoolExecutor
C = sys.argv[1]; os.makedirs(C, exist_ok=True)
def g(u):
    f = os.path.join(C, hashlib.md5(u.encode()).hexdigest())
    if os.path.exists(f) and os.path.getsize(f) > 20000: return open(f, errors='ignore').read()
    for k in range(3):
        t = subprocess.run(['curl', '-sL', '-m', '40', '-A', 'Mozilla/5.0', u], capture_output=True, text=True, errors='ignore').stdout
        if len(t) > 20000: open(f, 'w').write(t); return t
        time.sleep(3 * (k + 1))
    return ''
clean = lambda b: html.unescape(re.sub(r'\s+', ' ', re.sub('<[^>]*>', ' ', b))).strip()
links = lambda t: [(a, clean(b)) for a, b in re.findall(r'<a[^>]+href="(https://taamu\.co\.il/[^"#]+)"[^>]*>(.*?)</a>', t, re.S)]
home = g('https://taamu.co.il/?p=146923'); L = {b: a for a, b in links(home)}; menu = set(a for a, _ in links(home))
# menu words such as 'chumash Shemos' stand under Or HaChaim and Kli Yakar with different addresses: take every address
START = [k for k in L if re.match(r'סדרת השיעורים|סדר (זרעים|מועד|נשים|נזיקין|קדשים|טהרות)$|דף היומי –|רשי \| חומש|אור החיים חומש|חומש |זרע שמשון \||דרשות על|ריכוז כל', k)]
seen, todo, out = set(), [(a, b, '') for a, b in links(home) if b in START], []
def page(x):
    u, name, parent = x; t = g(u); items = []; have = set()
    for m in re.finditer(r'https?://[^"\'<> ]+?\.(?:mp3|MP3)', t):
        if m.group(0) not in have:
            have.add(m.group(0)); ctx = clean(re.sub(r'^[^<]*>', '', t[max(0, m.start() - 900):m.start()]))[-160:]
            items.append({'url': html.unescape(m.group(0)), 'before': ctx, 'after': clean(re.sub(r'^[^>]*>', '', t[m.end():m.end() + 500]))[:120]})
    sub = [(a, b, name) for a, b in links(t) if a not in menu and b and not re.match(r'^\d|^הרב', b) and '/dwqa' not in a and '/page/' not in a and '?p=' not in a]
    more = [(a, name, parent) for a, _ in re.findall(r'href="(https://taamu\.co\.il/[^"#]*/page/(\d+)/?)"', t)]
    title = clean((re.findall('<title>(.*?)</title>', t, re.S) or [''])[0])
    return dict(page=u, name=name, parent=parent, title=title, items=items), (sub if not items else []), more
depth = 0
while todo and depth < 4:
    batch = [x for x in {x[0]: x for x in todo}.values() if x[0] not in seen]; seen |= {x[0] for x in batch}; todo = []
    with ThreadPoolExecutor(2) as e:
        for r, sub, more in e.map(page, batch):
            if r['items']: out.append(r)
            todo += more + (sub if depth < 2 else [])
    depth += 1; print('level', depth, 'pages', len(batch), 'series', len(out), 'files', sum(len(r['items']) for r in out), flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data/shiurim/taamu.json'), 'w'), ensure_ascii=False, indent=0)
