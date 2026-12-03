#!/usr/bin/env python3
"""Runs example queries against /api/topics (local harness or live) and prints a markdown table: query -> topics (score, how) -> top passage per corpus.
python3 tests/topics_examples.py [base]"""
import sys, json, urllib.request, urllib.parse
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8799'
Q = ['honoring parents', 'כיבוד אב ואם', 'free will', 'בחירה חפשית', 'lost objects', 'השבת אבידה', 'ביאת המשיח', 'the messiah', 'kiddush hashem', 'קידוש השם', 'martyrdom',
     'lashon hara', 'gossip', 'לשון הרע', 'shabbat candles', 'interest on loans', 'ריבית', 'resurrection of the dead', 'תחיית המתים', 'afterlife', 'charity', 'צדקה',
     'meat and milk', 'בשר בחלב', 'repentance', 'תשובה', 'divorce', 'גט', 'mourning', 'שבעה', 'passover seder', 'ליל הסדר', 'why do the righteous suffer', 'love your neighbor as yourself',
     'tzitzis', 'תפילין', 'saving a life on shabbat', 'פיקוח נפש', 'sabbatical year', 'idolatry', 'עבודה זרה', 'kibud av', 'kidush hashem', 'lashon harah', 'when will the messiah come', 'giving money to poor people']
def get(p):
    return json.load(urllib.request.urlopen(urllib.request.Request(BASE + p, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60))
print('| query | matched topics (score, how) | top passages |\n|---|---|---|')
for q in Q:
    r = get('/api/topics?passages=1&per=2&q=' + urllib.parse.quote(q)); T = [t for t in r['topics'] if t['score'] >= 0.6][:3]
    if not T: print(f'| {q} | - (no topic) | |'); continue
    top = T[0]; P = r['passages'].get(top['id'], {}); cells = []
    for c in ('Tanakh', 'Mishnah', 'Talmud', 'Halacha', 'Rishonim'):
        for p in (P.get(c) or [])[:1]:
            ref = f"{p['en']} {p['s']}" + (f"–{p['e']}" if p.get('e') and p['e'] != p['s'] else '') + (f":{p['i']}" + (f"–{p['j']}" if p.get('j') and p['j'] != p['i'] else '') if p.get('i') else '')
            cells.append(f"{c[:3]}: {ref} ({p['p']})")
    print(f"| {q} | " + '; '.join(f"{t['en']} ({t['score']}, {t.get('how','words')})" for t in T) + ' | ' + '; '.join(cells) + ' |')
