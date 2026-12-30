#!/usr/bin/env python3
"""Every week (Wednesday, Israel): put this week's Toras Avigdor booklets, Hebrew first, on that parsha's card of Torah World. A script, no AI.

Source: the public parsha pages of torasavigdor.org, which carry the same PDF files as their Wednesday mail.
Permission in writing from Toras Avigdor, 27.12.2026: "you may absolutely share our material on your site, as long as it is unaltered & attributed
to Toras Avigdor." So we only link to their own PDF files, unchanged; nothing is copied or extracted.

Usage:
  weekly_toras_avigdor.py [--date YYYY-MM-DD] [--force]      find, check and add this week's booklets to public/toras-avigdor.json
  weekly_toras_avigdor.py --verify https://SITE [--date ...]  after a deploy: does the live site carry this week's Hebrew booklet?
  testing: --html-dir DIR (listing.html + booklet.html instead of the network), --no-link-check
Exit 0: done, or nothing to do (Shabbat, Yom Tov, week already done). Exit 1: not found yet or a link failed; the next run tries again.
Writes public/toras-avigdor.json and data/gilyonos/toras_avigdor_weekly.json (what was done + the last 60 runs). Commits nothing.
Needs: pip install pyluach (parsha of the week and Yom Tov, without the network)."""
import argparse, datetime as dt, json, os, re, sys, time, urllib.parse, urllib.request
from zoneinfo import ZoneInfo
from pyluach import dates, parshios

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
DATA = os.path.join(ROOT, 'public', 'toras-avigdor.json')
STATE = os.path.join(ROOT, 'data', 'gilyonos', 'toras_avigdor_weekly.json')
SITE = 'https://torasavigdor.org'
UA = {'User-Agent': 'torah-world-weekly/1.0 (free Torah library; links to the booklets)'}
ORDER = ['he', 'hej', 'en', 'enj', 'yi', 'yij']          # the card shows them in this order: Hebrew first
k = lambda s: re.sub('[^a-z]', '', s.lower())
# pyluach's spelling -> the name in toras-avigdor.json (the rest are spelled the same)
ALIAS = {'Vayeira': 'Vayera', "Va'eira": 'Vaera', 'Nasso': 'Naso', "Beha'aloscha": 'Behaaloscha', 'Mattos': 'Matos', "Va'eschanan": 'Vaeschanan', "Re'eh": 'Reeh'}
# other spellings in Toras Avigdor's own page addresses
SLUG = {'Vayera': ['vayeira'], 'Vaera': ['vaeira'], 'Mikeitz': ['miketz'], 'Beshalach': ['bshalach'], 'Ki Sisa': ['kitisa'], 'Behaaloscha': ['behaalosecha'],
        'Chukas': ['chukkas'], 'Vaeschanan': ['vaetchanan'], 'Eikev': ['ekev'], 'Naso': ['nasso'], 'Matos': ['mattos'], 'Chayei Sarah': ['chayeisara']}


def log(msg): print(msg, flush=True)


def get(url, tries=3, rng=None):
    err = None
    for t in range(tries):
        try:
            h = dict(UA)
            if rng: h['Range'] = rng
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=40) as r:
                return r.status, r.headers.get('content-type', ''), r.read(rng and 2048 or 5_000_000)
        except urllib.error.HTTPError as e:
            if e.code in (404, 410): return e.code, '', b''
            err = e
        except Exception as e: err = e
        time.sleep(4 * (t + 1))                               # wait between calls to their server
    raise RuntimeError(f'{url}: {err}')


def week(today):
    """The coming Shabbat, its parsha(s) by the names in toras-avigdor.json, and its Hebrew year. None on a Shabbat with no parsha (Yom Tov)."""
    sat = today + dt.timedelta(days=(5 - today.weekday()) % 7)
    g = dates.GregorianDate(sat.year, sat.month, sat.day)
    names = []
    for israel in (False, True):                              # Toras Avigdor follows the diaspora order; Israel is accepted too when they differ
        for i in parshios.getparsha(g, israel=israel) or []:
            n = ALIAS.get(parshios.PARSHIOS[i], parshios.PARSHIOS[i])
            if n not in names: names.append(n)
    return sat, names, g.to_heb().year


def skip_today(today):
    g = dates.GregorianDate(today.year, today.month, today.day)
    if today.weekday() == 5: return 'Shabbat'
    f = g.festival(israel=True, include_working_days=False)
    return f'Yom Tov ({f})' if f else None


def kind(fname):
    f = urllib.parse.unquote(fname)
    if re.search(r'(?i)easy.?print|הדפסה', f): return None
    if re.match(r'(?i)TA[-_](JR|Junior)[-_]', f): return 'enj'
    if re.match(r'(?i)TA[-_]', f): return 'en'
    if 'ילדים' in f: return 'hej'
    if re.search('[א-ת]', f): return 'he'
    return None


def find_page(listing, names, year):
    """The booklet page of this parsha and year, from their /parshah/ list."""
    want = set()
    for n in names: want |= {k(n), *SLUG.get(n, [])}
    for slug in dict.fromkeys(re.findall(r'/parshah-booklets/([a-z0-9-]+)/', listing)):
        if str(year) in slug and any(k(slug.split(str(year))[0]).startswith(w) for w in want):
            return f'{SITE}/parshah-booklets/{slug}/'
    return None


def pdfs(html):
    out = []
    for u in dict.fromkeys(re.findall(r'href="(https://torasavigdor\.org/wp-content/uploads/[^"]+?\.pdf)"', html)):
        t = kind(u.rsplit('/', 1)[1])
        if t and t not in [x[0] for x in out]: out.append([t, urllib.parse.unquote(u)])
    return out


def is_pdf(url):
    s, ct, body = get(urllib.parse.quote(url, safe=':/%'), rng='bytes=0-1023')
    return s in (200, 206) and body[:5] == b'%PDF-'


def load(p, d): return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else d


def save_state(st, entry):
    st.setdefault('runs', []).append(entry); st['runs'] = st['runs'][-60:]
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(st, open(STATE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def main():
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    a.add_argument('--date'); a.add_argument('--force', action='store_true'); a.add_argument('--verify')
    a.add_argument('--html-dir'); a.add_argument('--no-link-check', action='store_true')
    o = a.parse_args()
    now = dt.datetime.now(ZoneInfo('Asia/Jerusalem'))
    today = dt.date.fromisoformat(o.date) if o.date else now.date()
    sat, names, year = week(today); wid = f'{year} {" + ".join(names) or "none"}'
    st = load(STATE, {'done': {}, 'runs': []})
    run = {'at': now.isoformat(timespec='minutes'), 'for': str(today), 'week': wid}

    if o.verify:                                              # after a deploy: the live file must carry this week's Hebrew booklet
        want = st['done'].get(wid, {}).get('he')
        if not want: log(f'nothing to verify for {wid}'); return 0
        s, _, body = get(o.verify.rstrip('/') + '/toras-avigdor.json?v=' + str(int(time.time())))
        ok = s == 200 and want in body.decode('utf-8')
        s2, _, js = get(o.verify.rstrip('/') + '/avigdor.js')
        ok = ok and b"he: ['Hebrew'" in js
        log(('OK: live site shows ' if ok else 'PROBLEM: live site does not show ') + want)
        log(f'CARD {st["done"][wid].get("card", "")} {want}'); return 0 if ok else 1

    why = skip_today(today)
    if why: log(f'{today}: {why}, nothing done; the next run tries.'); save_state(st, {**run, 'result': 'skipped: ' + why}); return 0
    if not names: log(f'{sat}: no parsha this Shabbat (Yom Tov).'); save_state(st, {**run, 'result': 'no parsha'}); return 0
    if wid in st['done'] and not o.force: log(f'{wid}: already done on {st["done"][wid]["at"]}.'); return 0

    def fail(msg):
        log('NOT YET: ' + msg); save_state(st, {**run, 'result': 'not yet: ' + msg}); return 1
    try:
        listing = open(os.path.join(o.html_dir, 'listing.html'), encoding='utf-8').read() if o.html_dir else get(SITE + '/parshah/')[2].decode('utf-8', 'replace')
        page = find_page(listing, names, year)
        if not page: return fail(f'no booklet page for {wid} on {SITE}/parshah/ yet')
        html = open(os.path.join(o.html_dir, 'booklet.html'), encoding='utf-8').read() if o.html_dir else get(page + 'hebrew/')[2].decode('utf-8', 'replace')
    except RuntimeError as e: return fail(str(e))
    found = pdfs(html)
    if not o.no_link_check: found = [x for x in found if is_pdf(x[1]) or log(f'  link does not open as a PDF, left out: {x[1]}')]
    if 'he' not in [x[0] for x in found]: return fail(f'{page}hebrew/ has no working Hebrew booklet yet')

    d = load(DATA, {}); changed = []
    slug = k(page.rsplit('/parshah-booklets/', 1)[1].split(str(year))[0])
    names = [n for n in names if any(w in slug for w in {k(n), *SLUG.get(n, [])})] or names   # Israel and abroad can differ: only the parsha(s) the page is for
    for n in names:
        if n not in d: log(f'  {n} is not in toras-avigdor.json, left out'); continue
        cur = {x[0]: x for x in d[n][4]}
        for t, u in found:
            if t not in cur or cur[t][1] <= year:
                if not cur.get(t) or cur[t][2] != u: changed.append(f'{n} {t}')
                cur[t] = [t, year, u]
        d[n][4] = [cur[t] for t in ORDER if t in cur]
    for n in d: d[n][4].sort(key=lambda x: ORDER.index(x[0]) if x[0] in ORDER else 99)
    json.dump(d, open(DATA, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    rec = {'at': now.isoformat(timespec='minutes'), 'page': page, 'card': f'{d[names[0]][1]}/{d[names[0]][2]}' if names[0] in d else '', **{t: u for t, u in found}}
    st['done'][wid] = rec; save_state(st, {**run, 'result': f'added {len(changed)}: ' + ', '.join(changed)})
    log(f'{wid}: {page}'); log(f'CARD {rec["card"]} {rec["he"]}'); [log(f'  {t}: {u}') for t, u in found]; log(f'changed: {", ".join(changed) or "nothing (already there)"}')
    return 0


if __name__ == '__main__': sys.exit(main())
