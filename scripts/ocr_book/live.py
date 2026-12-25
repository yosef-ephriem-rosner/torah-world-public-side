"""Reads sections from the live site into a cache directory (fast, no limit), and a word list made from them."""
import collections, json, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
SITE = 'https://torah-world.yosefrosner39.workers.dev'
def fetch(u):
    for i in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(SITE + u, headers={'User-Agent': 'TorahWorldBot/1.0'}), timeout=60).read()
        except Exception:
            if i == 4: raise
def sections(jobs, cache):
    """[(work, sec)] -> {(work, sec): section}"""
    def one(j):
        p = os.path.join(cache, j[0], j[1] + '.json')
        if not os.path.exists(p):
            os.makedirs(os.path.dirname(p), exist_ok=True); d = fetch(f'/api/section?work={j[0]}&sec={j[1]}'); open(p + '.part', 'wb').write(d); os.replace(p + '.part', p)
        return j, json.load(open(p, encoding='utf-8'))
    with ThreadPoolExecutor(12) as ex: return dict(ex.map(one, jobs))
strip = lambda s: re.sub(r'[\u0591-\u05bd\u05bf-\u05c7]', '', re.sub(r'<[^>]*>', '', s)).replace('\u05be', ' ')
WORD = re.compile(r'[א-ת]+(?:["״׳\'][א-ת]*)*')
def lexicon(secs):
    c = collections.Counter()
    for d in secs.values():
        for x in d['segments'] + d.get('comments', []): c.update(w for w in WORD.findall(strip(x['he'])))
    return c
