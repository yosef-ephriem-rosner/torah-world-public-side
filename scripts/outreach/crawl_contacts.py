#!/usr/bin/env python3
"""Crawl seed directory pages of free-sefarim sites; for each linked site collect ONLY emails shown on its own pages (mailto: or plain text on /contact-like pages). Output outreach/contacts.csv: site,url,email,found_on. No guessing, no sending. Polite: UA with project name, 1 req/s, robots.txt respected, max pages per site."""
import csv, re, sys, time, urllib.parse, urllib.request, urllib.robotparser
UA = 'TorahWorldBot/1.0 (non-commercial Torah library; permission research)'
SEEDS = [l.strip() for l in open(sys.argv[1]) if l.strip() and not l.startswith('#')]
MAXSITES = int(sys.argv[3]) if len(sys.argv) > 3 else 150
EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
BAD = ('example.', 'sentry', 'wixpress', '.png', '.jpg', 'noreply', 'no-reply', 'godaddy', 'domain.com')
def get(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=25)
        if 'html' not in (r.headers.get('content-type') or ''): return ''
        return r.read(600000).decode('utf-8', 'ignore')
    except Exception: return ''
robots = {}
def ok(u):
    h = urllib.parse.urlsplit(u).netloc
    if h not in robots:
        rp = urllib.robotparser.RobotFileParser(); rp.set_url(f'https://{h}/robots.txt')
        try: rp.read()
        except Exception: rp = None
        robots[h] = rp
    return robots[h] is None or robots[h].can_fetch(UA, u)
sites = {}
for s in SEEDS:
    if not ok(s): continue
    html = get(s); time.sleep(1)
    for h in re.findall(r'href=["\'](https?://[^"\'#]+)', html):
        h = h.replace('&amp;', '&')
        if 'google.com/url?' in h: h = urllib.parse.parse_qs(urllib.parse.urlsplit(h).query).get('q', [''])[0]
        if not h.startswith('http'): continue
        d = urllib.parse.urlsplit(h).netloc.lower().removeprefix('www.')
        if d and d not in urllib.parse.urlsplit(s).netloc and d not in sites and not any(x in d for x in ('google.', 'facebook.', 'youtube.', 'amazon.', 'twitter.', 'wikipedia.', 'archive.org', 'sefaria.org', 'hebrewbooks.org')):
            sites[d] = h
rows = []
for d, u in list(sites.items())[:MAXSITES]:
    base = f'{urllib.parse.urlsplit(u).scheme}://{urllib.parse.urlsplit(u).netloc}'
    for p in ('', '/contact', '/contact-us', '/about', '/צור-קשר', '/צור_קשר'):
        pu = base + p
        if not ok(pu): continue
        html = get(pu); time.sleep(1)
        em = {e.lower() for e in EMAIL.findall(html) if not any(b in e.lower() for b in BAD)}
        for e in sorted(em)[:3]: rows.append([d, u, e, pu])
        if em: break
with open(sys.argv[2], 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['site', 'url', 'email', 'found_on']); w.writerows(rows)
print(len(sites), 'sites seen;', len({r[0] for r in rows}), 'with a shown email')
