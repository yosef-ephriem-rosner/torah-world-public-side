#!/usr/bin/env python3
"""public/finder.json for the page "Find a sefer" (public/finder.js): authors, what each sefer explains, century, and in which seforim each mefaresh stands on the page.
From data/authors.json (build_authors.py) and docs/ledger/ledger.csv. Run after both."""
import csv, json, os, re, collections, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path.insert(0, os.path.join(R, 'scripts', 'divine_name')); import names
D = json.load(open(R + '/data/authors.json', encoding='utf-8')); A, B = D['authors'], D['books']
ALIAS = {'rambam': 'rambam maimonides רמבם', 'ramban': 'ramban nachmanides רמבן', 'rif': 'rif alfasi ריף', 'rosh': 'rosh asher ben yechiel ראש', 'vilna-gaon': 'gra vilna gaon הגרא הגאון מוילנא', 'hayyim-joseph-david-azulai': 'chida חידא', 'raavad': 'raavad ראבד', 'maharshal': 'maharshal rashal מהרשל',
 'rashba1': 'rashba רשבא', 'maharal': 'maharal מהרל', 'moses-chaim-luzzatto-(ramchal)': 'ramchal רמחל', 'israel-meir-kagan': 'chafetz chaim chofetz חפץ חיים', 'yehezkel-landau': 'noda biyehuda nodah נודע ביהודה', 'yaakov-emden': 'yaavetz יעבץ', 'yosef-hayyim': 'ben ish chai בן איש חי', 'chaim-ibn-attar': 'ohr hachaim אור החיים',
 'joseph-karo': 'beit yosef mechaber caro בית יוסף המחבר', 'menachem-meiri': 'meiri מאירי', 'yom-tov-lipmann-heller': 'tosfos yom tov תוספות יום טוב', 'bachya-ben-asher': 'rabbeinu bachya רבינו בחיי', 'isaiah-dtrani': 'rid ריד', 'david-ben-solomon-ibn-(abi)-zimra': 'radbaz רדבז', 'shneur-zalman-of-liadi': 'baal hatanya alter rebbe בעל התניא',
 'jacob-ben-asher': 'baal haturim tur בעל הטורים', 'menachem-mendel-schneersohn-(third-lubavitcher-rebbe)': 'tzemach tzedek צמח צדק', 'jonathan-eybeschutz': 'eibeshitz אייבשיץ', 'tzadok-hakohen-of-lublin': 'tzadok lublin צדוק מלובלין', 'isaac-abarbanel': 'abarbanel אברבנאל', 'abraham-isaac-hacohen-kook': 'kook קוק', 'chaim-vital': 'maharchu vital מהרחו'}
# the same author under two keys (Dicta's name -> Sefaria's record); only sure ones
SAME = {"רבי אריה ליב הכהן הלר (ה'קצות')": 'aryeh-leib-heller', 'רבי אריה לייב ליפקין הורוויץ (סלנטר)': 'aryeh-leib-lifkin', 'רבי גרשון חנוך ליינר': 'gershon-henoch-leiner-of-radzin', 'רבי חיים יוסף דוד אזולאי (חיד"א)': 'hayyim-joseph-david-azulai', 'רבי י-הודה החסיד': 'yehuda-hechasid',
 'רבי יהונתן בן אייבשיץ': 'jonathan-eybeschutz', 'רבי יואל סירקיש (הב"ח)': 'yoel-ben-shmuel-sirkes', 'רבי יוסף הלוי אבן מיגאש': 'joseph-ibn-migash', "רבי יוסף תאומים (ה'פרי מגדים')": 'joseph-ben-meir-teomim', 'רבי יחזקאל הלוי לנדא (נוב"י)': 'yehezkel-landau', 'רבי יעקב הלוי מולין': 'yaakov-levi-moelin',
 'רבי ישראל איסר איסרלן': 'israel-isserlin', "רבי ישראל איסרלן אשכנזי ('תרומת הדשן')": 'israel-isserlin', 'רבי מאיר אבן גבאי (מהר"ם גבאי)': 'meir-ben-ezekiel-ibn-gabbai', 'רבי מאיר דן פלוצקי': 'meir-dan-plotsky', 'רבי משה טייטלבוים': 'moshe-teitelbaum-of-ujhel', 'רבי נתן נטע שפירא מקרקוב': 'nathan-nota-spira',
 'רבי פנחס הלוי הורוויץ': 'pinchas-horowitz', 'רבי שלום מרדכי שבדרון': 'sholom-mordechai-schwadron-(maharsham)'}
JOIN = {k: SAME[A[k]['he']] for k in A if k.startswith('dicta:') and A[k].get('he') in SAME and SAME[A[k]['he']] in A}
for b in B.values():
    if b.get('authors'): b['authors'] = list(dict.fromkeys(JOIN.get(k, k) for k in b['authors']))
for k, j in JOIN.items(): ALIAS[j] = (ALIAS.get(j, '') + ' ' + A[k]['he'].replace('י-הודה', 'יהודה').replace('"', '')).strip()
HE = {'Rav Amram Fried': 'הרב עמרם פריד', 'Yosef David Sinzheim': 'יוסף דוד זינצהיים', 'Yosef Zechariah Stern': 'יוסף זכריה שטרן', 'Shmuel Laniado': 'שמואל לאנייאדו', 'Yehoshua Isaac Shapira': "רבי יהושע איזיק שפירא (ר' אייזל חריף)", 'Meir Eisenstadt': 'מאיר אייזנשטט (פנים מאירות)', 'R. Yosef Corcos': 'יוסף קורקוס (מהר"י קורקוס)', 'Aryeh Leib Tzintz': 'אריה לייב צינץ',
 'R. Yedaiah HaPenini': 'ידעיה הפניני', 'R. Dov Ber Ratner': 'דב בר רטנר', 'Avraham Chaim Schor': 'אברהם חיים שור', 'Yoav Yehoshua Weingarten': 'יואב יהושע וינגרטן', 'Aviad Sar Shalom Basilea': 'אביעד שר שלום באזילה', 'Yosef ibn Nachmias': 'יוסף אבן נחמיאש', 'R. Nathan Adler': 'נתן אדלר', 'Menachem Rava': 'מנחם ראבא', 'R. David Adani': 'דוד עדני', 'Moshe ben Yaakov of Kiev': 'משה בן יעקב מקיוב', 'Moshe ben Yaakov of Satanov': 'משה בן יעקב מסטנוב'}
for k in A:
    if k.startswith('line:') and not A[k].get('he') and k[5:] in HE: A[k]['he'] = HE[k[5:]]
KEYS = [k for k in A if any(k in b.get('authors', []) for b in B.values())]; ix = {k: i for i, k in enumerate(KEYS)}
def title(k):
    h = (A[k].get('he') or '').replace('י-הודה', 'יהודה').strip()
    if h and ' ' in h and not re.match(r"(רבי|רבנו|רבינו|הרב|רב|ר'|ר׳|כולל|אבן|ה|מכון|בעל|יוסף בן מתתיהו|פילון)", h) and not re.search('["״]', h): h = 'ר׳ ' + h
    return h
out = {'authors': [], 'books': {}, 'who': {}}
for k in KEYS:
    a = A[k]; en = re.sub(r'^line:', '', a.get('en') or (k if k.startswith('line:') else '')); out['authors'].append([title(k), en, a.get('born') or 0, a.get('died') or 0, ', '.join(a.get('lands') or []), ALIAS.get(k, '')])
for i, b in B.items():
    r = [[ix[k] for k in b.get('authors', []) if k in ix], b.get('century') or 0, b.get('explains') or []]
    while r and not r[-1]: r.pop()
    if r: out['books'][i] = r
W = collections.defaultdict(set)
for r in csv.DictReader(open(R + '/docs/ledger/ledger.csv', encoding='utf-8')):
    if r['role'] == 'commentary' and r['commentator'] and r['commentator'] not in ('missing parts of the text',): W[r['commentator']].add(r['book_id'])
out['who'] = {names.rewrite(w)[0]: sorted(s) for w, s in sorted(W.items(), key=lambda x: -len(x[1]))}
s = json.dumps(out, ensure_ascii=False, separators=(',', ':')); assert sum(names.rewrite(s)[1].values()) == 0; open(R + '/public/finder.json', 'w', encoding='utf-8').write(s)
print(len(KEYS), 'authors,', len(out['books']), 'seforim,', len(out['who']), 'mefarshim on the page,', len(s) // 1024, 'KB')
