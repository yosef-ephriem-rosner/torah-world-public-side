"""Quotations for public/visuals/*.json. A quotation is accepted only when it stands literally in the text of our own site.
Q(place, words) -> words, or an error. place = (work, section, commentator or None).
Texts are read with GET /api/section and kept in a cache folder (VIS_CACHE)."""
import json, os, re, time, unicodedata, urllib.parse, urllib.request
SITE = os.environ.get('VIS_SITE', 'https://torah-world.yosefrosner39.workers.dev')
CACHE = os.environ.get('VIS_CACHE', '/tmp/vis-cache')
_mem = {}
LOG = []

def clean(s):
    # NFD: the same order of vowel signs on both sides
    return unicodedata.normalize('NFD', re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s)).strip())

def section(work, sec):
    k = f'{work}__{sec}'
    if k not in _mem:
        os.makedirs(CACHE, exist_ok=True)
        f = os.path.join(CACHE, k + '.json')
        if not os.path.exists(f):
            u = f'{SITE}/api/section?' + urllib.parse.urlencode({'work': work, 'sec': sec})
            for i in range(4):
                try:
                    b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'curl/8'}), timeout=60).read()
                    break
                except Exception:
                    time.sleep(1 + i)
            open(f, 'wb').write(b)
        _mem[k] = json.load(open(f, encoding='utf8'))
    return _mem[k]

# The site's text has a slip in vowelled text: the name Shmuel is written with a kuf (a run for the holy names changed it).
SLIP = [('שְׁמוּקֵל', 'שְׁמוּאֵל')]

def Q(place, words):
    work, sec, who = place
    d = section(work, sec)
    if who:
        texts = [clean(c['he']) for c in d['comments'] if c['who'] == who]
    else:
        texts = [clean(s['he']) for s in d['segments']]
    words = clean(words)
    for part in words.split(' … '):
        ok = False
        for t in texts:
            for a, b in SLIP:
                t = t.replace(clean(a), clean(b))
            if part.strip() in t:
                ok = True
                break
        if not ok:
            raise SystemExit(f'NOT IN THE TEXT {place}: {part}')
    LOG.append((place, words))
    return words
