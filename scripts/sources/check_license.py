#!/usr/bin/env python3
"""License detector + per-candidate checker. Verdicts: ALLOWED, NOT_ALLOWED, ASK. It never guesses: anything unclear is ASK.
Page text is only matched against patterns; nothing on a page is ever followed as an instruction."""
import datetime, re, sys, urllib.parse, xml.etree.ElementTree as ET
from collections import Counter
import net
OPEN = {'PD', 'CC0', 'CC-BY', 'CC-BY-SA', 'CC-BY-NC', 'CC-BY-NC-SA'}
DENY = {'CC-BY-ND', 'CC-BY-NC-ND', 'ARR', 'PRIVATE', 'IN-COPYRIGHT'}
I = re.I
def _cc(parts):
    p = set(re.findall(r'nc|nd|sa', parts.lower())); return 'CC-BY' + ''.join('-' + x.upper() for x in ('nc', 'nd', 'sa') if x in p)
def _long(m):
    s = m.group(0).lower(); return 'CC-BY' + ('-NC' if re.search(r'non.?commercial', s) else '') + ('-ND' if re.search(r'no.?deriv', s) else '') + ('-SA' if re.search(r'share.?alike', s) else '')
RS = {'noc-nc': 'NOC-NC', 'noc-us': 'CUSTOM', 'noc-cr': 'CUSTOM', 'noc-oklr': 'CUSTOM', 'inc': 'IN-COPYRIGHT', 'inc-edu': 'IN-COPYRIGHT', 'inc-nc': 'IN-COPYRIGHT', 'inc-ruu': 'IN-COPYRIGHT', 'inc-ow-eu': 'IN-COPYRIGHT'}
PATTERNS = [
    (re.compile(r'creativecommons\.org/publicdomain/zero', I), 'CC0'),
    (re.compile(r'creativecommons\.org/publicdomain/mark', I), 'PD'),
    (re.compile(r'creativecommons\.org/licenses/publicdomain', I), 'PD'),
    (re.compile(r'creativecommons\.org/licenses/(by[a-z-]*)', I), lambda m: _cc(m.group(1))),
    (re.compile(r'rightsstatements\.org/(?:vocab|page)/([A-Za-z-]+)', I), lambda m: RS.get(m.group(1).lower(), 'CUSTOM')),
    (re.compile(r'\b(?:cc|creative[ -]commons)[ -]*(?:licen[sc]e )?(by(?:[ -]+(?:nc|sa|nd))*)\b(?![ -]+(?:nc|sa|nd)\b)', I), lambda m: _cc(m.group(1))),
    (re.compile(r'\bcc[ -]?0\b|\bcc[ -]zero\b|creative commons zero', I), 'CC0'),
    (re.compile(r'(?<!\w)attribution(?:[ -]*non.?commercial)?(?:[ -]*share.?alike|[ -]*no.?deriv\w*)?(?=[ ,.)\d-]*(?:\d\.\d|international|unported|licen[sc]e|creative commons))', I), _long),
    (re.compile(r'public domain mark', I), 'PD'),
    (re.compile(r'(?:dedicated|released|placed|donated)[^.\n]{0,30} (?:in)?to the public domain|(?:is|are|being|now|all|entirely) (?:believed to be )?(?:in |now in )?(?:the )?public domain|public domain (?:texts?|works?|books?|images?|scans?)|\bgemeinfrei|domena publiczna|domaine public|נחלת הכלל|רשות הציבור', I), 'PD'),
    (re.compile(r'all rights? (?:are )?reserved|alle rechte vorbehalten|tous droits r[ée]serv[ée]s|wszelkie prawa zastrze[żz]one|כל הזכויות (?:ה?שמורות|שמורים)|©\s*כל הזכויות', I), 'ARR'),
    (re.compile(r'(?:only )?for (?:your )?(?:own )?(?:private|personal)(?:[ ,/-]+(?:and |or )?(?:private|personal|non.?commercial|educational|scholarly|research))* (?:study|use|research|purposes?)(?: only)?|(?:private|personal) (?:study|use)(?: and [a-z]+)? only|(?:research|study) (?:use|purposes) only|only for research|nur (?:für|zum) (?:den )?(?:privaten|persönlichen|eigenen)|usage priv[ée]|ל?שימוש (?:אישי|פרטי|עצמי)(?: ו?לא מסחרי)? בלבד|ללימוד (?:אישי|פרטי|עצמי)', I), 'PRIVATE'),
    (re.compile(r'(?:may|must|can|shall) ?not be (?:re)?(?:produced|copied|published|distributed|used)|(?:reproduction|copying|republication|redistribution)[^.\n]{0,50}(?:prohibited|forbidden|not permitted|not allowed)|(?:written|prior|explicit) (?:permission|consent)|אין ל(?:העתיק|שכפל|פרסם|הפיץ)|אסור ל(?:העתיק|שכפל|פרסם|הפיץ)|ללא (?:אישור|רשות)[^.\n]{0,15}(?:בכתב|מפורש)', I), 'PERMISSION'),
    (re.compile(r'non.?commercial (?:use|purposes)|(?:free(?:ly)?|copied|used?) (?:to (?:use|copy|share) )?(?:for any purpose|without (?:any )?restrictions?)|freely (?:available|distribut\w+|copied)|לשימוש חופשי|מותר להעתיק|no known copyright|kein urheberrechtsschutz', I), 'CUSTOM'),
    (re.compile(r'\bMIT licen[sc]e|apache licen[sc]e|gnu (?:general|lesser|affero)[^.\n]{0,30}licen[sc]e|\b[AL]?GPL|\bbsd[ -]\w*[ -]?(?:clause )?licen[sc]e|mozilla public licen[sc]e|permission is hereby granted, free of charge', I), 'CODE'),
]
NEG = re.compile(r"(?:\bnot|n't|\bnever|\bno longer|\bneither|\bunless|\bif|\bwhether|\bnicht|\bאינ[והםן]|\bלא)(?:\W+\w+){0,4}\W*$", I)
CODE_W = re.compile(r'\b(?:source code|code|software|scripts?|program|plugins?|engine|application|fonts?|website (?:code|template|design)|theme)\b', I)
META_W = re.compile(r'\bmeta-?(?:data|daten|dane)\b|catalog(?:ue)?(?:ing)? (?:data|records?)|bibliographic|finding aids?', I)
TEXT_W = re.compile(r'\b(?:texts?|books?|works?|images?|scans?|digiti[sz]\w+|digitalis\w+|manuscripts?|contents?|materials?|collections?|editions?|translations?|dataset|corpus|seforim|sefarim|items?|transcriptions?|objects?|facsimiles?|werke|inhalte|bilder)\b|ספרים|הספרים|טקסט|תוכן|תכנים|חומר|כתבי.?יד', I)
SMALL_W = re.compile(r'\b(?:photo(?:graph)?s? (?:by|credit|courtesy)|icons?|logo|cover (?:image|art)|wikipedia|blog posts?|map data)\b', I)

def find(text, url=''):
    """All license statements in a text: [{label, quote, scope, url}]."""
    out, seen = [], set()
    for line in text.splitlines():
        for part in re.split(r'(?<=[.!?])\s+(?=[A-Zא-ת\[])', line) if len(line) > 300 else [line]:
            spans = []
            for rx, lab in PATTERNS:
                for m in rx.finditer(part):
                    l = lab(m) if callable(lab) else lab
                    if l in OPEN and NEG.search(part[max(0, m.start() - 60):m.start()]): l = 'NEGATED'
                    if l == 'ARR' and re.search(r'\b(?:not|no longer)\W+$', part[max(0, m.start() - 12):m.start()], I): continue
                    if (l, part) in seen: continue
                    seen.add((l, part)); q = part if len(part) <= 320 else part[max(0, m.start() - 150):m.end() + 160]
                    scope = 'code' if CODE_W.search(q) and not TEXT_W.search(q) else 'metadata' if META_W.search(q) and not re.search(r'\b(?:images?|scans?|texts?|books?|digiti[sz]ed|digitalis\w+)\b', q, I) else 'small' if SMALL_W.search(q) else 'content' if TEXT_W.search(q) else 'unclear'
                    spans.append({'label': l, 'quote': q.strip(), 'scope': scope, 'url': url})
            out += spans
    return out

def _pick(fs, labels, scopes=None):
    c = [f for f in fs if f['label'] in labels and (not scopes or f['scope'] in scopes)]
    return min(c, key=lambda f: (f['scope'] != 'content', not re.search(r'\b(?:all|most|our|this (?:site|website|collection|dataset|repository)|these|unser\w*|sämtliche)\b', f['quote'], I), 'about' in f['url'], len(f['quote']) < 25, len(f['quote']))) if c else None

def verdict_page(fs):
    """Web site: findings from all its pages -> (verdict, reason, license, evidence finding)."""
    good = [f for f in fs if f['label'] in OPEN and f['scope'] == 'content']
    weak = [f for f in fs if f['label'] in OPEN and f['scope'] != 'content']
    deny = [f for f in fs if f['label'] in DENY or f['label'] == 'PERMISSION']
    strong = [f for f in deny if f['label'] != 'PERMISSION']
    if good and deny: return 'ASK', 'contradictory statements: ' + ', '.join(sorted({f['label'] for f in good + deny})), '', _pick(good, OPEN)
    if good:
        labs = {f['label'] for f in good}
        if any(f['label'] in ('NEGATED', 'NOC-NC') for f in fs): return 'ASK', 'open statement plus a qualification that must be read', '', _pick(good, OPEN)
        # A page that merely talks about the public domain is not a grant.
        firm = [f for f in good if f['label'] != 'PD' or re.search(r'creativecommons|public domain mark|\b(?:is|are) (?:all )?(?:in )?(?:the )?public domain|to the public domain|gemeinfrei|domena publiczna', f['quote'], I)]
        if firm: f = _pick(firm, OPEN); return 'ALLOWED', 'open statement about the content' + (' (several licenses: check each item)' if len(labs) > 1 else ''), f['label'], f
        return 'ASK', 'mentions the public domain, but it is not a clear statement about its own texts', '', good[0]
    if weak and not strong: return 'ASK', 'open license found, but it is not clear that it covers the texts (' + weak[0]['scope'] + ')', '', weak[0]
    if strong and weak: return 'ASK', 'contradictory statements', '', strong[0]
    if strong: f = _pick(strong, DENY); return 'NOT_ALLOWED', {'ARR': 'all rights reserved', 'PRIVATE': 'private / personal use only', 'IN-COPYRIGHT': 'in copyright'}.get(f['label'], 'no-derivatives license'), f['label'], f
    for f in fs:
        if f['label'] in ('NOC-NC', 'PERMISSION', 'CUSTOM', 'NEGATED'): return 'ASK', {'NOC-NC': 'not in copyright, but the library limits commercial use', 'PERMISSION': 'permission needed for some uses'}.get(f['label'], 'own wording, not a standard license'), '', f
    return 'ASK', 'no license statement found', '', (fs[0] if fs else None)

ORIGINS = re.compile(r'sefaria|wikisource|hebrew ?books|mechon.?mamre|torat?.?emet|otzaria|bar.?ilan|judaic (?:classics|library)|soncino|artscroll|chabad|westminster leningrad|openscriptures|\bWLC\b|ETCBC|BHSA|gutenberg|internet archive|archive\.org|google books|(?:various|multiple|several|many|different|public|online|open) (?:\w+ )?sources|(?:collected|scraped|crawled|aggregated|compiled|downloaded|taken|sourced) from', I)
# Without words on where the text comes from, the uploader's label is not enough.
PROVENANCE = re.compile(r'transcri(?:bed|ption|bing)|manuscripts?|\bscans?\b|scanned|print(?:ed|ing)|edition|author|published|public domain|digiti[sz]ed|\b(?:1[4-9]|20)\d\d\b.{0,40}(?:edition|print)|כתב.?יד|מהדורת|דפוס', I)
PERTEXT = re.compile(r'(?:each|every|per|individual)[ -](?:text|book|version|work|file|item)s?[^.\n]{0,80}licen[sc]e|licen[sc]es? (?:vary|varies|differ)|licen[sc]e (?:field|for each|per)', I)
def verdict_repo(spdx, license_text, readme, desc=''):
    """Repository or dataset. The label is what the uploader chose, so it proves nothing about texts copied from elsewhere."""
    lab = {'CC0-1.0': 'CC0', 'CC-BY-4.0': 'CC-BY', 'CC-BY-SA-4.0': 'CC-BY-SA'}.get(spdx or '')
    s = (spdx or '').lower().replace('_', '-')
    if not lab and s.startswith('cc-by'): lab = _cc(s[5:])
    if not lab and s in ('cc0-1.0', 'cc0', 'cc-zero'): lab = 'CC0'
    if not lab and s in ('pddl', 'unlicense', 'wtfpl'): lab = 'CC0' if s == 'pddl' else 'CODE'
    lf = [f for f in find((license_text or '')[:3000]) if f['label'] in OPEN | DENY | {'CODE'}]
    if not lab and lf: lab = lf[0]['label']
    if not lab and re.search(r'mit|apache|gpl|bsd|mpl|isc', s): lab = 'CODE'
    rf = find(readme or ''); body = (readme or '') + ' ' + (desc or '')
    rgood, rdeny = _pick(rf, OPEN, {'content'}), _pick(rf, DENY)
    ev = {'label': lab or '', 'quote': f'license field/file: {spdx or (lf[0]["quote"][:200] if lf else "none")}', 'scope': 'repo', 'url': ''}
    orig = ORIGINS.search(body); pt = PERTEXT.search(body)
    if pt: return 'ASK', 'licenses differ per text: import only texts whose own license passes', '', {'label': '', 'quote': body[max(0, pt.start() - 80):pt.end() + 80].replace('\n', ' '), 'scope': 'content', 'url': ''}
    if rdeny and (rgood or lab in OPEN): return 'ASK', 'contradictory: label and README differ', '', rdeny
    if lab in DENY: return 'NOT_ALLOWED', 'license forbids adaptation or reuse', lab, ev
    if rdeny: return 'NOT_ALLOWED', 'README forbids reuse', rdeny['label'], rdeny
    if lab == 'CODE' and not rgood: return 'ASK', 'software license only: covers the code, says nothing about the texts', '', ev
    pick = rgood or (ev if lab in OPEN else None)
    if not pick: return 'ASK', 'no license found', '', None
    if orig: return 'ASK', f'one label over texts taken from elsewhere ("{orig.group(0)}"): check each text\'s origin', '', pick
    if len((readme or '').strip()) < 200 or not PROVENANCE.search(readme): return 'ASK', 'open label, but the origin of the texts is not described', '', pick
    return 'ALLOWED', 'open license, no sign of copied third-party texts (confirm the edition by hand)', pick['label'], pick

def verdict_items(rights, sample):
    """Library set: the rights fields of sampled records (list of strings, '' = none)."""
    labs = Counter(); ev = {}
    for r in rights:
        fs = find(r) if r else []; l = 'none'
        if fs:
            ls = [f['label'] for f in fs]; l = next((x for x in ls if x in DENY), None) or next((x for x in ls if x in OPEN), ls[0])
        labs[l] += 1; ev.setdefault(l, r)
    if not sample: return 'ASK', 'no records could be read', '', None
    top = ', '.join(f'{k} {v}/{sample}' for k, v in labs.most_common(4)); n_open = sum(v for k, v in labs.items() if k in OPEN)
    best = max((k for k in labs if k in OPEN), key=lambda k: labs[k], default='')
    f = lambda k: {'label': k, 'quote': ev[k][:300], 'scope': 'content', 'url': ''} if ev.get(k) else None
    if n_open == sample: return 'ALLOWED', f'every sampled record has an open license ({top})', best, f(best)
    if n_open * 2 >= sample: return 'ALLOWED', f'per-item licenses, import only records whose own license passes ({top})', best, f(best)
    if sum(v for k, v in labs.items() if k in DENY) == sample: k = labs.most_common(1)[0][0]; return 'NOT_ALLOWED', f'records are not open ({top})', k, f(k)
    k = labs.most_common(1)[0][0]; return 'ASK', f'record rights: {top}', '', f(best or k)

LEGAL = [(re.compile(p, I), w) for p, w in [
    (r'licen[sc]|lizenz|copyright|copy\.htm|rights|nutzungsbed|terms|conditions|רישיון|זכויות|תנאי|reuse|re-use|droits|urheber|mentions.l|prawa|permissions?\b', 3), (r'legal|policy|policies|rechtlich|nutzung|impressum|faq|regulamin', 2), (r'about|über|ueber|אודות|a.propos|o.nas', 1)]]
def check_site(url, extra=(), max_pages=6):
    """Fetch homepage + likely license pages. -> dict(verdict, reason, license, quote, evidence_url, text, title, pages)."""
    fs, pages, text, title, err, out = [], [], '', '', '', []
    todo, seen = [url, *extra], set()
    while todo and len(pages) < max_pages:
        u = todo.pop(0)
        if u.rstrip('/') in seen: continue
        seen.add(u.rstrip('/'))
        try: fu, ct, h = net.get(u)
        except net.Refused as e: err = err or str(e); continue
        except Exception as e: err = err or type(e).__name__ + ' ' + str(getattr(e, 'code', '')); continue
        if not re.search(r'html|text/plain|xml', ct): continue
        t = net.to_text(h) if 'html' in ct else h; pages.append(fu); fs += find(t, fu)
        if len(pages) == 1:
            m = re.search(r'(?is)<title[^>]*>(.*?)</title>', h); title = re.sub(r'\s+', ' ', net.html.unescape(m.group(1))).strip()[:120] if m else ''; base = net.host(fu)
        text += t[:20000] + '\n'
        rank = {}
        for l, a in net.links(h, fu):
            if net.host(l) != net.host(fu) and len(out) < 300: out.append((l, a))
            if net.host(l) != net.host(fu) or re.search(r'\.(pdf|jpe?g|png|zip|docx?)$', l, I): continue
            w = max((w for rx, w in LEGAL if rx.search(a) or rx.search(urllib.parse.unquote(urllib.parse.urlsplit(l).path[-60:]))), default=0)
            if w and len(a) < 80: rank[l] = max(w, rank.get(l, 0))
        if len(pages) <= 2: todo += sorted((l for l in rank if l.rstrip('/') not in seen), key=lambda l: -rank[l])[:4]
    if not pages: return {'verdict': 'ASK', 'reason': 'site not readable by our bot: ' + (err or 'unknown'), 'license': '', 'quote': '', 'evidence_url': url, 'text': '', 'title': '', 'pages': 0}
    v, r, lic, f = verdict_page(fs)
    return {'verdict': v, 'reason': r, 'license': lic, 'quote': f['quote'] if f else '', 'evidence_url': f['url'] if f else pages[0], 'text': text, 'title': title, 'pages': len(pages), 'out': out}

NS = '{http://www.openarchives.org/OAI/2.0/}'; DC = '{http://purl.org/dc/elements/1.1/}'
def oai_sets(ep):
    out, tok = {}, None
    for _ in range(6):
        root = ET.fromstring(net.get(ep + '?verb=ListSets' + ('&resumptionToken=' + urllib.parse.quote(tok) if tok else ''), cap=4000000, timeout=40)[2])
        for s in root.iter(NS + 'set'): out[s.findtext(NS + 'setSpec')] = s.findtext(NS + 'setName') or ''
        t = root.find('.//' + NS + 'resumptionToken'); tok = t.text if t is not None and t.text else None
        if not tok: break
    return out
def check_oai(ep, spec):
    """Sample one page of a set from an OAI-PMH endpoint; read each record's rights. If oai_dc has none, look in METS/MODS."""
    u = f'{ep}?verb=ListRecords&metadataPrefix=oai_dc&set={urllib.parse.quote(spec)}'
    root = ET.fromstring(net.get(u, cap=6000000, timeout=60)[2]); size = None
    t = root.find('.//' + NS + 'resumptionToken')
    if t is not None and (t.get('completeListSize') or '').isdigit(): size = int(t.get('completeListSize'))
    recs = [r for r in root.iter(NS + 'record') if r.find(NS + 'metadata') is not None]
    rights = [' '.join(x.text or '' for x in r.iter(DC + 'rights')) for r in recs]; size = size or len(recs)
    langs = Counter(x.text for r in recs for x in r.iter(DC + 'language')); titles = [r.findtext('.//' + DC + 'title') or '' for r in recs][:5]
    if recs and not any(rights):
        try:
            mu = u.replace('oai_dc', 'mets'); x = net.get(mu, cap=9000000, timeout=60)[2]; mr = re.split(r'<(?:\w+:)?record>', x)[1:]
            r2 = [' '.join(net.CCURL.findall(p) + re.findall(r'<(?:\w+:)?(?:accessCondition|license|rights)\b[^>]*>([^<]+)<', p)) for p in mr]
            if any(r2): rights, u, recs = r2, mu, mr
        except Exception: pass
    v, r, lic, f = verdict_items(rights, len(recs))
    if not any(rights) and recs: r = 'the records carry no rights field'
    return {'verdict': v, 'reason': r, 'license': lic, 'quote': f['quote'] if f else '', 'evidence_url': u, 'size': size, 'languages': dict(langs.most_common(4)), 'titles': titles}

if __name__ == '__main__':
    r = check_site(sys.argv[1]); r.pop('text'); r.pop('out', 0); print(datetime.date.today(), r)
