"""Polite HTTP for the source crawler: one request per second per host, robots.txt obeyed, size caps, no block evasion."""
import html, json, os, re, threading, time, urllib.error, urllib.parse, urllib.request, urllib.robotparser
UA = 'TorahWorldBot/1.0 (nonprofit)'
# Documented public APIs made for programs; robots.txt there is about page crawling. Everything else goes through robots.txt.
API_HOSTS = {'api.github.com', 'raw.githubusercontent.com', 'huggingface.co', 'zenodo.org', 'gitlab.com', 'api.datacite.org', 'commons.wikimedia.org'}
_lock, _hosts, _robots, _blocked, _why = threading.Lock(), {}, {}, {}, {}
STATS = {'requests': 0}

class Refused(Exception):
    """The site does not want this request (robots.txt, 401, 403, 429). Callers record ASK and move on."""

def host(u): return urllib.parse.urlsplit(u).netloc.lower()

def _raw(u, cap, timeout, accept=None):
    h = host(u)
    with _lock: st = _hosts.setdefault(h, {'lock': threading.Lock(), 'next': 0.0, 'delay': (2.2 if os.environ.get('GITHUB_TOKEN') else 6.5) if h == 'api.github.com' else 1.0})
    with st['lock']:
        time.sleep(max(0, st['next'] - time.time()))
        hd = {'User-Agent': UA}
        if accept: hd['Accept'] = accept
        if h == 'api.github.com' and os.environ.get('GITHUB_TOKEN'): hd['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
        STATS['requests'] += 1
        try:
            with urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u, safe=":/?&=#%+,;@()[]!*'~$"), headers=hd), timeout=timeout) as r:
                b = r.read(cap); cs = r.headers.get_content_charset() or 'utf-8'
                try: t = b.decode(cs, 'replace')
                except LookupError: t = b.decode('utf-8', 'replace')
                return r.status, r.geturl(), (r.headers.get('content-type') or ''), t
        finally: st['next'] = time.time() + st['delay']

def _raw2(*a, **k):
    """One retry when the connection itself breaks. Never after an answer such as 403 or 429."""
    try: return _raw(*a, **k)
    except urllib.error.HTTPError: raise
    except (OSError, ValueError): time.sleep(4); return _raw(*a, **k)

def allowed(u):
    h = host(u)
    if h in API_HOSTS: return True
    if h not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try: rp.parse(_raw2(f'{urllib.parse.urlsplit(u).scheme}://{h}/robots.txt', 200000, 15)[3].splitlines())
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 429) or e.code >= 500: rp.disallow_all = True; _why[h] = f'robots.txt answered HTTP {e.code}'
            else: rp.allow_all = True
        except Exception as e: rp.disallow_all = True; _why[h] = f'site could not be reached ({type(e).__name__})'     # robots.txt unreachable: RFC 9309 says treat as disallowed
        rp.modified(); d = rp.crawl_delay('TorahWorldBot')
        if d:
            if float(d) > 10: rp.disallow_all = True  # too slow for our small budget: leave it for a human
            else: _hosts[h]['delay'] = max(1.0, float(d))
        _robots[h] = rp
    return _robots[h].can_fetch('TorahWorldBot', u)

def get(u, cap=700000, timeout=20, accept=None):
    """-> (final_url, content_type, text). Raises Refused / other errors."""
    h = host(u)
    if h in _blocked: raise Refused(_blocked[h])
    if not allowed(u): raise Refused(_why.get(h) or 'robots.txt does not allow our bot')
    try: _, fu, ct, t = _raw2(u, cap, timeout, accept)
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 429):
            if e.code == 429 or h not in API_HOSTS: _blocked[h] = f'HTTP {e.code}'
            raise Refused(f'HTTP {e.code}')
        raise
    if host(fu) != h and host(fu) not in API_HOSTS and not allowed(fu): raise Refused('redirect target disallows robots')
    return fu, ct, t

def get_json(u, **k): return json.loads(get(u, cap=8000000, timeout=60, **k)[2])

CCURL = re.compile(r'(?:creativecommons\.org/(?:licenses|publicdomain)/|rightsstatements\.org/(?:vocab|page)/)[A-Za-z0-9./-]+')
def to_text(h):
    """HTML -> plain text lines. License links and license-badge images are kept inline as [url] so the detector sees them in context."""
    h = re.sub(r'(?is)<(script|style|noscript|svg)\b.*?</\1>', ' ', h); h = re.sub(r'\s+', ' ', re.sub(r'(?s)<!--.*?-->', ' ', h))
    def tag(m):
        s = m.group(0); c = CCURL.search(s)
        if c and re.match(r'<(a|link|img)\b', s, re.I): return f' [{c.group(0)}] '
        return '\n' if re.match(r'</?(p|div|li|ul|ol|h\d|br|tr|td|table|section|footer|header|article|dt|dd|title)\b', s, re.I) else ' '
    h = html.unescape(re.sub(r'(?s)<[^>]+>', tag, h))
    return '\n'.join(x for x in (re.sub(r'\s+', ' ', l).strip() for l in h.splitlines()) if x)

def links(h, base):
    out = []
    for m in re.finditer(r'(?is)<a\b[^>]*?href=["\']([^"\'#]+)[^>]*>(.*?)</a>', h):
        u = urllib.parse.urljoin(base, html.unescape(m.group(1)).strip())
        if u.startswith('http'): out.append((u, re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m.group(2)))).strip()[:120]))
    return out
