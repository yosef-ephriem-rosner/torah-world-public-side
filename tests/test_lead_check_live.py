"""lead_check.live() without network. Run: python3 -m unittest tests/test_lead_check_live.py"""
import csv, json, os, sys, threading, time, unittest, urllib.error, urllib.parse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
import lead_check as L

with open(os.path.join(L.ROOT, 'docs/ledger/ledger.csv'), encoding='utf-8') as fh: LEDGER = sorted({x['book_id'] for x in csv.DictReader(fh) if x['license']})
IDS = LEDGER[:40]; WORKS = dict(L.SEARCHES)

class Site:
    """stand-in for get; fault(key, n) runs before the n-th answer for one address and may raise, wait or return another answer"""
    def __init__(self, fault=lambda key, n: None, ids=IDS): self.fault, self.ids, self.asked, self.lock = fault, ids, {}, threading.Lock()
    def __call__(self, url, t=15):
        u = urllib.parse.urlparse(url); q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        key = 'catalog' if u.path == '/api/catalog' else 'search ' + WORKS[q['q']] if u.path == '/api/search' else f"{q['work']}/{q['sec']}"
        with self.lock: n = self.asked[key] = self.asked.get(key, 0) + 1
        x = self.fault(key, n)
        if x is None: x = {'books': [{'id': i, 'secs': ['1', '2']} for i in self.ids]} if key == 'catalog' else {'text': [{'work': WORKS[q['q']]}]} if 'q' in q else {'text': 'x' * 600}
        return json.dumps(x).encode()
def down(*_): raise urllib.error.URLError('down')

class T(unittest.TestCase):
    def setUp(self):
        old = L.get, L.WAIT, L.LIMIT, L.EACH; self.addCleanup(lambda: [setattr(L, k, v) for k, v in zip(('get', 'WAIT', 'LIMIT', 'EACH'), old)])
        L.WAIT = 0.05
    def run_live(self, site, state=None):
        L.get = site; self.state = {'ids': list(IDS)} if state is None else state
        lines, n = L.live(self.state); return '\n'.join(lines), n
    def test_healthy(self):
        s = Site(); txt, n = self.run_live(s)
        self.assertEqual(n, 0, txt); self.assertNotIn('**', txt); self.assertIn('28 of 28', txt); self.assertEqual(set(s.asked.values()), {1})
    def test_short_failure(self):
        for hit in ('catalog', L.PLACES[1], 'search tanakh-proverbs'):
            with self.subTest(hit):
                s = Site(lambda k, n: down() if k == hit and n == 1 else None); txt, n = self.run_live(s)
                self.assertEqual(n, 0, txt); self.assertNotIn('**', txt); self.assertEqual({k for k, v in s.asked.items() if v > 1}, {hit}); self.assertEqual(s.asked[hit], 2)
    def test_short_wrong_answer(self):
        s = Site(lambda k, n: {} if k == L.PLACES[0] and n == 1 else None); txt, n = self.run_live(s); self.assertEqual(n, 0, txt)
    def test_waits_before_second_look(self):
        L.WAIT = 0.4; at = []
        self.run_live(Site(lambda k, n: (at.append(time.monotonic()), down() if n == 1 else None)[1] if k == L.PLACES[0] else None))
        self.assertEqual(len(at), 2); self.assertGreaterEqual(at[1] - at[0], 0.4)
    def test_one_place_down(self):
        txt, n = self.run_live(Site(lambda k, n: down() if k == L.PLACES[2] else None)); self.assertEqual(n, 1, txt); self.assertIn(f'**{L.PLACES[2]}: no answer (URLError)**', txt)
    def test_wrong_answers_stay_faults(self):
        txt, n = self.run_live(Site(lambda k, n: {} if k == L.PLACES[0] else {'text': []} if k == 'search tanakh-proverbs' else None))
        self.assertEqual(n, 2, txt); self.assertIn('almost empty', txt); self.assertIn('not on the first page', txt)
    def test_all_down(self):
        s = Site(down); txt, n = self.run_live(s)
        self.assertEqual(n, 1); self.assertIn('**the catalog does not answer**', txt); self.assertEqual(s.asked, {'catalog': 2}); self.assertEqual(self.state['ids'], IDS)
    def test_places_down(self):
        txt, n = self.run_live(Site(lambda k, n: None if k == 'catalog' else down())); self.assertEqual(n, 28, txt)
    def test_time_limit(self):
        """the real numbers, 50 times faster; the site takes the question and never answers"""
        self.assertLessEqual(L.LIMIT, 110); L.WAIT, L.LIMIT, L.EACH = 20 / 50, L.LIMIT / 50, L.EACH / 50; hang = threading.Event(); self.addCleanup(hang.set)
        for name, f in (('all', lambda k, n: hang.wait(30)), ('places', lambda k, n: None if k == 'catalog' else hang.wait(30)), ('catalog once, then places', lambda k, n: None if k == 'catalog' and n == 2 else hang.wait(30))):
            with self.subTest(name):
                a = time.monotonic(); txt, n = self.run_live(Site(f)); self.assertGreater(n, 0, txt); self.assertLess(time.monotonic() - a, 120 / 50)
    def test_sefer_gone(self):
        s = Site(ids=IDS[1:]); txt, n = self.run_live(s)
        self.assertEqual(n, 1, txt); self.assertIn(f'**GONE: {IDS[0]}**', txt); self.assertEqual(s.asked['catalog'], 2); self.assertEqual(self.state['ids'], IDS)
    def test_sefer_back_in_second_look(self):
        short = {'books': [{'id': i, 'secs': ['1']} for i in IDS[1:]]}
        txt, n = self.run_live(Site(lambda k, n: short if k == 'catalog' and n == 1 else None)); self.assertEqual(n, 0, txt)
    def test_not_in_ledger(self):
        txt, n = self.run_live(Site(ids=IDS + ['no-such-sefer'])); self.assertEqual(n, 1, txt); self.assertIn('not in the license ledger: no-such-sefer', txt)
if __name__ == '__main__': unittest.main()
