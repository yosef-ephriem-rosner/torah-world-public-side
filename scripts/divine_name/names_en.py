"""Holy names in ENGLISH text (owner's rule: never carry over a holy name, write the accepted changed form).
  God -> G-d, GOD -> G-D (God's, Godly, Godhead ...; lowercase god/gods = idols, untouched)   Lord -> L-rd, LORD -> L-RD (lowercase lord untouched)
  four-letter name in Latin letters, Jehovah, Yahweh, Adonai -> Hashem   Eloh... -> Elok...   Shaddai -> Shakkai   El (as a name) -> Kel   Yah -> Kah
Hebrew letters inside the English go through names.rewrite. Tags inside a word (L<small>ORD</small>) are tolerated and kept.
  rewrite_en(s) -> new string      scan(s) -> list of forbidden forms still present (upload must fail if not empty)
Tests: python3 scripts/divine_name/names_en.py"""
import html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import names

T = r'(?:<[^>]*>)*'                                  # tags between letters
NB = r'(?<![A-Za-zÀ-ɏ])'; NE = r'(?![A-Za-zÀ-ɏ])'   # word borders that treat accented letters as letters
def _w(w): return T.join(w)                           # literal word, tags allowed between letters
def _g(w): return ''.join('(' + T + ')' + c if i else c for i, c in enumerate(w))
SUF = r"(?:s|ly|lier|liest|liness|like|head|hood|ship|less|fearing|given|forsaken|self|send|ward|man|S|LY|LIKE|HEAD|FEARING|LINESS)?"
NB2 = '(?:' + NB + '|(?<=[ >]the)|(?<=The))'   # OCR: "theLord"
GOD = re.compile(NB2 + '(Un|un|Non|non)?(G)(' + T + ')([oO])(' + T + ')([dD])(?=' + T + SUF + NE + ')')
LORD = re.compile(NB2 + '(L)(' + T + ')([oO])(' + T + ')([rR])(' + T + ')([dD])(?=' + NE + ')')
SEP = r'[\s\-‑–.·\'’"״]?'
FOUR = re.compile(NB + '[YJ]' + T + SEP + T + '[Hh]' + T + SEP + T + '[VWvw]' + T + SEP + T + '[Hh]' + NE + '|' + NB + 'y' + SEP + 'h' + SEP + '[vw]' + SEP + 'h' + NE)
JEH = re.compile('(?i)' + NB + r'(?:[yji][eə]?h?[oō]v[aā]h?|[yj]eh[oō]w[aā]h?|[yj]ah?[vw]eh?|[yj]ahu?[vw][aā]h)' + NE)
JEHT = re.compile('(?i)' + NB + '(?:' + _w('jehovah') + '|' + _w('yahweh') + ')' + NE)
ADON = re.compile(r"(?i)(?<![A-Za-z])((?:ha|la|ba|va|v|l|b)['’\-]?)?" + '[ʾʼ]?' + 'a' + T + 'd' + T + '[oō]' + T + '[\'’ʾʼ]?n' + T + r'(?:[aāá]' + T + '[iyï]|o' + T + '[iy]|(?<=n)y)(?:' + NE + '|(?=jireh|Y' + NE + '))')
ELOH = re.compile(r'(?i)(el' + T + '[oōu]' + T + ")(h)(?=" + T + '[aeiāēīyo])')
ELOAH = re.compile('(?i)' + NB + r"(elo['’]?)(?=ah" + NE + ')')
SHAD = re.compile(r"(?i)(?<![A-Za-z])((?:ha|b|v)['’\-])?(s)(h)" + '(' + T + ')([aā])(' + T + ')(d)(' + T + ')(d?)(' + T + ')([aā][iyï]|dai|day)' + NE)
_after = '(?=' + T + r"[”’\"']?[\s\-‑–]+(?:<[^>]*>)*(?:Sha[dk]+a[iy]|Ely[oō]n|Olam|[‘'’ʿ]?Elyon|Elo[hk]|Roi|Ro[’']i|Chai\b|[CḤH]h?ai\b|Hay\b|R[ae][ck]?h[uo]m|Gadol|HaGadol|[KQ]ann?[ao]|Gibb?or|Emunah|Male[hi]?\b|Mele[ck]h|Adon\b|Ne[kq]amot|E[ck]?had|[CḤH]h?anun|[CḤH]h?annun|Mistater|Mistatter|Nora\b|De[iy]ot|De[’']ot|Barukh|Baruch|Berit|Brit\b|Na\b|Yisra|Israel\b))"
EL = re.compile(NB + r'([Ee]l|EL)' + _after)
ELNAME = re.compile(r"((?:\b[Nn]ames?|\b[Tt]itle|\bcalled|\bword|\b[Dd]ivine|\bnames? of|\b[Hh]oly)(?: of G-d)?(?: is| was)?\]?[\s,:]+(?:<[^>]*>)*[“\"'‘(\[]?(?:<[^>]*>)*)(E)(?=l" + NE + ')')
HAEL = re.compile(NB + r"([Hh]a[-‑'’]?)El" + NE + r"(?![-‑–'’])")
YAH = re.compile(NB + r'(?:Y|J)(ah|AH)' + NE)
INNER = re.compile('(?i)(?<=[a-z])(ya)h(?=[wv]e)')   # the name inside a longer letter string (kabbalistic lists)
HEB = re.compile('[\u05d0-\u05ea]')
HE4 = re.compile((names.M + T + names.M).join(map(chr, (0x5d9, 0x5d4, 0x5d5, 0x5d4))) + names.M)   # Hebrew four-letter name with tags between its letters
INVIS = re.compile('[\u00ad\u200b\u200c\u2060\ufeff]')

def rewrite_en(s):
    if not s: return s
    s = INVIS.sub('', s)
    if HEB.search(s): s = names.rewrite(HE4.sub(lambda m: names.four(re.sub(r'<[^>]*>', '', m[0])) + _tags(m[0]) if '<' in m[0] else m[0], s))[0]
    s = GOD.sub(lambda m: (m[1] or '') + m[2] + m[3] + '-' + m[5] + m[6], s)
    s = LORD.sub(lambda m: m[1] + m[2] + '-' + m[4] + m[5] + m[6] + m[7], s)
    def hashem(m): return (m[1] or '' if m.re is ADON else '') + 'Hashem' + _tags(m[0])
    s = FOUR.sub(hashem, s); s = JEH.sub(hashem, s); s = JEHT.sub(hashem, s); s = ADON.sub(hashem, s)
    s = SHAD.sub(lambda m: (m[1] or '') + m[2] + m[3] + _tags(m[0]) + ('AKKAI' if m[5].isupper() else 'akkai'), s)
    s = EL.sub(lambda m: 'KEL' if m[1] == 'EL' else 'Kel', s)
    s = HAEL.sub(lambda m: m[1] + 'Kel', s); s = ELNAME.sub(lambda m: m[1] + 'Ke', s)
    s = ELOH.sub(lambda m: m[1] + ('K' if m[2] == 'H' else 'k'), s); s = ELOAH.sub(lambda m: m[1] + 'k', s)
    s = YAH.sub(lambda m: 'K' + m[1], s)
    s = INNER.sub(lambda m: m[1] + 'k', s)
    return s

def _tags(x):
    """tags that sat inside a replaced word: kept after it, so the markup stays balanced"""
    return ''.join(re.findall(r'<[^>]*>', x))

BAD = [re.compile(p) for p in (
    r'(?:(?<![A-Za-z])|(?<=[tT]he))(?:G[oO][dD]|GOD)(?:s|ly|liness|like|head|hood|less|S|LY|HEAD)?(?![A-Za-z])', r'(?:(?<![A-Za-z])|(?<=[tT]he))L(?:ord|ORD)(?![A-Za-z])',
    r'(?i)jehov|yahw|yahve|jahve|yehovah', r'(?i)(?<![a-z])[yj][-.\s]?h[-.\s]?[vw][-.\s]?h(?![a-z])', r'(?i)(?<![a-z])adon(?:a[iy]|o[iy]|y)(?![a-z])',
    r'(?i)eloh[aeiy]|(?<![a-z])eloah', r'(?i)(?<![a-z])shadd?a[iy](?![a-z])', r'(?<![A-Za-z])El (?:Shad|Shak|Elyon|Elo)', r'(?<![A-Za-z])[YJ]ah(?![A-Za-z])')]
def scan(s):
    p = INVIS.sub('', html.unescape(re.sub(r'<[^>]*>', '', s)))
    out = [m.group(0) for r in BAD for m in r.finditer(p)]
    if HEB.search(p) and names.FOUR.search(p): out.append('hebrew four-letter name')
    return out

TESTS = [
    ('In the beginning God created', 'In the beginning G-d created'), ("God's word, GOD!", "G-d's word, G-D!"), ('no other gods, a god', 'no other gods, a god'),
    ('the God-fearing, Godly Godhead', 'the G-d-fearing, G-dly G-dhead'), ('Godfrey, Goddess, Godwin', 'Godfrey, Goddess, Godwin'), ('ungodly godly', 'ungodly godly'),
    ('the LORD God', 'the L-RD G-d'), ('the Lord’s house', 'the L-rd’s house'), ('L<small>ORD</small>', 'L<small>-RD</small>'), ('my lord the landlord, warlord', 'my lord the landlord, warlord'),
    ('the lords; Lordship', 'the lords; Lordship'), ('YHWH YHVH Y-H-V-H Yhwh JHVH', 'Hashem Hashem Hashem Hashem Hashem'), ('Jehovah, Yahweh, Yahveh', 'Hashem, Hashem, Hashem'),
    ('Barukh atah Adonai Eloheinu', 'Barukh atah Hashem Elokeinu'), ('Adonoy, Adonoi', 'Hashem, Hashem'), ('Adonijah and Adoniram', 'Adonijah and Adoniram'),
    ('Elohim, ELOHIM, elohim', 'Elokim, ELOKIM, elokim'), ('Eloah', 'Elokah'), ('El Shaddai', 'Kel Shakkai'), ('Shaddai SHADDAI', 'Shakkai SHAKKAI'), ('Zurishaddai', 'Zurishaddai'),
    ('El Elyon; El-Elohe-Israel', 'Kel Elyon; Kel-Eloke-Israel'), ('Beth El, El Al, El-paran, Bethel', 'Beth El, El Al, El-paran, Bethel'), ('the name El', 'the name Kel'), ('Yah is my strength', 'Kah is my strength'),
    ('command of Adony', 'command of Hashem'), ("[The name] El; [The name] Elo'ah", "[The name] Kel; [The name] Elo'kah"),
    ('Adonaijireh, ADoNaiY', 'Hashemjireh, HashemY'),
    ('<i>El</i> Shaddai, MeyahWehu', '<i>Kel</i> Shakkai, MeyakWehu'),
    (chr(0x5d9) + '<b>' + chr(0x5d4) + '</b>' + chr(0x5d5) + chr(0x5d4), chr(0x5d3) + "'<b></b>"),
    ('TheLORD and theLord', 'TheL-RD and theL-rd'),
    ('Hallelujah', 'Hallelujah'), ('Yohai, Yehovadah, Yahya', 'Yohai, Yehovadah, Yahya'), ('Mt. Ebal; Elohist', 'Mt. Ebal; Elokist'), ('<b>God</b> said', '<b>G-d</b> said'), ('G-d and L-rd', 'G-d and L-rd'),
    (''.join(map(chr, (0x5d9, 0x5d4, 0x5d5, 0x5d4))) + ' said', chr(0x5d3) + "' said"), ('Israel, Elijah, Eliezer', 'Israel, Elijah, Eliezer'),
]
def main():
    bad = 0
    for a, want in TESTS:
        got = rewrite_en(a)
        if got != want or scan(got) or rewrite_en(got) != got: bad += 1; print('FAIL', repr(a), '->', repr(got), 'want', repr(want), scan(got))
    for a in ('the Lord said', 'God', 'G<b>o</b>d', 'YHVH', 'El Shaddai', 'Elohim', 'Adonai'):
        if not scan(a): bad += 1; print('FAIL scan misses', a)
    print(f'{len(TESTS) + 7 - bad}/{len(TESTS) + 7} passed'); return bad
if __name__ == '__main__': sys.exit(1 if main() else 0)
