"""Which seforim are in which size of the offline library, and which version (general / haredi / strict) leaves out what."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
OFFLINE_ONLY = os.path.join(ROOT, 'docs', 'offline_only.json')

SA = 'orach-chayim|yoreh-de-?ah|even-haezer|choshen-mishpat'
MT = 'maggid-mishneh|kessef-mishneh|lechem-mishneh|hasagot-hara-avad|peirush'
BASIC = [re.compile(p) for p in (
    r'^mishnah-(?!.*(-on-|dicta|achrona|mishnat-eretz))', r'^yerushalmi-(?!.*(-on-|dicta))',
    r'^halakhah-mishneh-torah-', r'^halakhah-(%s)-on-mishneh-torah-' % MT,
    r'^halakhah-tur-(%s)$' % SA, r'^halakhah-(beit-yosef|bach|darkhei-moshe)$',
    r'^halakhah-shulchan-arukh-(%s)$' % SA, r'^halakhah-(magen-avraham|mishnah-berurah|beit-shmuel|chelkat-mechokek)$', r'^halakhah-siftei-kohen-on-shulchan-arukh-(%s)$' % SA,
    r'^halakhah-(kitzur-shulchan-arukh|chayyei-adam|chafetz-chaim)$',
    r'^musar-(mesillat-yesharim|sha-arei-teshuvah|orchot-tzadikim|menorat-hamaor|pele-yoetz|iggeret-haramban|iggeret-hagra|orchot-chaim-l-harosh|tomer-devorah|shemirat-halashon|sefer-hayirah)$',
    r'^jewishthought-(duties-of-the-heart|derekh-hashem|nefesh-hachayim|eight-chapters)$')]

# modern works that are not the "main mefarshim" of the small size (the full size follows the version rules only)
BASIC_WITHOUT = ['Mishnat Eretz Yisrael', 'A New Israeli Commentary', 'Reshimot Shiurim']
# not in basic: Kav HaYashar (the library has 1 chapter of it) and Shevet Musar (26 chapters, from 4:23)
# held back until the permission says that they may go on a memory card (the owner's rule: unclear = hold). The gilyonos were permitted
# to be taken from their site; copies passed on from hand to hand were not asked about.
HOLD = {'halakhah-azamra-lishmecha',
        'chasidut-likutei-tefilot',      # Wikisource says the text was taken from a Breslev site; no permission of that site was seen (docs/gaps/WIKISOURCE_SCAN_2026-12-27.md)
        'talmud-imrei-bemaarava'}        # the title page says only "by the courtesy of" the living author, not what may be done with it
# Allowed: Chevel Nachalato, Neta BeTokhenu, Orah Shel Rut (copied to Wikisource "with the author's approval", so under its license CC BY-SA, which lets everybody copy on);
# Mikra Mevoar ("belongs to everybody, please use it freely").
def in_basic(b): return b['type'] in ('chumash', 'daf') or any(p.search(b['id']) for p in BASIC)

def catalog(r):
    """same merge as the site: catalog.json, then every catalog/<group>.json by name; plus docs/offline_only.json (only in this version)"""
    out = {}
    for k in ['catalog.json'] + sorted(k for k, _ in r.list('catalog') if k.startswith('catalog/')):
        for b in (r.json(k) or {}).get('books', []): out[b['id']] = b
    if os.path.exists(OFFLINE_ONLY):
        for b in json.load(open(OFFLINE_ONLY, encoding='utf-8'))['books']: out[b['id']] = {**b, 'offline_only': 1}
    for i in (r.json('config/withdrawn.json') or {}).get('books', []): out.pop(i, None)      # permission withdrawn: not on the site and not in this version
    return out

def choose(cat, size):
    ids = [i for i, b in cat.items() if not b.get('photo') and b.get('secs') and i not in HOLD]
    first = [i for i in ids if in_basic(cat[i])]
    return first if size == 'basic' else first + [i for i in ids if not in_basic(cat[i])]

def where(r):
    """books stored as packs, and the rest (one file per section)"""
    p = {k.split('/')[1] for k, _ in r.list('packs/') if k.endswith('/index.json')}
    return p, None
