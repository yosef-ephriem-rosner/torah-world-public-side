"""Builds section 2 of public/visuals/mishnah-shabbat.json (Bameh Madlikin).
Every Hebrew quotation goes through Q() and stops the build when it is not literally in our site's text.
Run: python3 scripts/visuals/build_shabbat2.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from quotes import Q
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CR = json.load(open(os.path.join(HERE, 'credits_shabbat2.json'), encoding='utf8'))

# places
def G(d): return ('bavli-shabbat', d, None)
def R(d): return ('bavli-shabbat', d, 'Rashi')
def T(d): return ('bavli-shabbat', d, 'Tosafot')
def M(who): return ('mishnah-shabbat', '2', who)
def Y(s, who=None): return ('yerushalmi-shabbat', s, who)
def A(s): return ('reference-sefer-hearukh', s, None)
RMB = ('halakhah-mishneh-torah-sabbath', '5', None)
SA = ('halakhah-shulchan-arukh-orach-chayim', '264', None)
B, RM, YK, MS = M('Bartenura'), M('Rambam'), M('Yachin'), M('Melekhet Shelomoh')

LIC = {'cc0': 'CC0', 'cc-by': 'CC BY 4.0', 'cc-by-sa': 'CC BY-SA 4.0'}
def credit(f):
    c = CR[f]
    return {'author': c['author'], 'url': c['url'], 'license': LIC.get(c['license'], c['license']), 'read': c['read']}
def made(f):
    if f.endswith('.svg'): return 'ai-drawing'
    return 'old-drawing' if CR[f].get('old') else 'photo'
def bi(he, en): return {'he': he, 'en': en}
CERT = {'certain': bi('ודאי', 'certain'), 'probable': bi('קרוב לוודאי', 'probable'), 'disputed': bi('במחלוקת', 'disputed'),
        'unknown': bi('לא ידוע', 'not known')}
def pic(f, he='', en=''):
    d = {'file': '/visuals/img/' + f, 'made': made(f), 'caption': bi(he, en)}
    if not f.endswith('.svg'): d['credit'] = credit(f)
    return d
def view(who, source, quote, file, text, more=(), also=(), status=None, caption=None):
    """also = more mefarshim of the same opinion: (who_he, who_en, source, quote)."""
    v = {'who': bi(*who), 'source': source, 'quote': quote, 'text': bi(*text)}
    if file:
        p = pic(file, *(caption or ('', '')))
        v['file'] = p['file']; v['made'] = p['made']
        if caption: v['caption'] = p['caption']
        if 'credit' in p: v['credit'] = p['credit']
    if status: v['status'] = CERT[status]
    more = [m for m in more if m[0]]
    if more: v['more'] = [pic(*m) for m in more]
    if also: v['also'] = [{'who': bi(a[0], a[1]), 'source': a[2], 'quote': a[3]} for a in also]
    return v
CHECKED = {}
def O(f):
    'a picture that may still be missing'
    return f if os.path.exists(ROOT + '/public/visuals/img/' + f) else None
def item(id, at, kind, title, text, views, status, checked=False, held=''):
    first = next((v for v in views if v.get('credit')), None)
    d = {'id': id, 'at': at, 'kind': kind, 'title': bi(*title), 'text': bi(*text), 'status': CERT[status] if status else None, 'views': views,
         'credit': first['credit'] if first else {'author': 'Torah World', 'url': '', 'license': ''},
         'made': first['made'] if first else 'ai-drawing', 'checked': bool(CHECKED.get(id, False))}
    if status is None: d.pop('status')
    if id in HELD: d['checked'] = False; d['held'] = HELD[id]
    return d
HELD = {}
from shabbat2_items import items
if __name__ == '__main__':
    cf = os.path.join(HERE, 'checked_shabbat2.json')
    if os.path.exists(cf):
        c = json.load(open(cf, encoding='utf8')); CHECKED.update(c['checked']); HELD.update(c['held'])
    out = items()
    ids = [i['id'] for i in out]; assert len(ids) == len(set(ids))
    tot = 0
    for i in out:
        for v in i['views']:
            for p in [v] + v.get('more', []):
                if p.get('file'):
                    f = ROOT + '/public' + p['file']; assert os.path.exists(f), f
                    assert os.path.getsize(f) <= 150 * 1024, (f, os.path.getsize(f))
    f = ROOT + '/public/visuals/mishnah-shabbat.json'
    d = json.load(open(f, encoding='utf8')) if os.path.exists(f) else {}
    d['2'] = out
    json.dump(d, open(f, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    from quotes import LOG
    print(len(out), 'items', sum(len(i['views']) for i in out), 'views', len(LOG), 'quotations, all in the text;', sum(i['checked'] for i in out), 'checked;', os.path.getsize(f), 'bytes')
