"""Visuals of Shemos 6:2-13:16 (Vaera, Bo). Run: python3 scripts/visuals/make_exodus.py . "checked" comes from CHECKED below, set only by the checking pass (docs/visuals/CHECKS.md)."""
from vlib import *
CHECKED = {'ex-makkos'}
SEF = {'Ramban': ('tanakh-ramban-on-exodus', 1, 'רמב״ן', 'Ramban'), 'Chizkuni': ('tanakh-chizkuni', 51, 'חזקוני', 'Chizkuni'), 'Bachya': ('tanakh-rabbeinu-bahya', 51, 'רבנו בחיי', 'Rabbeinu Bachya'), 'Tur': ('tanakh-tur-haarokh', 51, 'הטור הארוך', 'Tur HaAroch'), 'Lekach': ('midrash-midrash-lekach-tov', 50, 'לקח טוב', 'Lekach Tov')}
ON = {'Rashi': 'רש״י', 'Ibn Ezra': 'אבן עזרא', 'Rashbam': 'רשב״ם', 'Sforno': 'ספורנו', "Da'at Zekenim": 'דעת זקנים', 'Or HaChaim': 'אור החיים'}
OTHER = {'SOR': ('midrash-seder-olam-rabbah', 'סדר עולם רבה, פרק {g}', 'Seder Olam Rabbah, chapter {n}'), 'SOZ': ('midrash-seder-olam-zutta', 'סדר עולם זוטא, פרק {g}', 'Seder Olam Zuta, chapter {n}'), 'SR': ('midrash-shemot-rabbah', 'שמות רבה, פרשה {g}', 'Shemos Rabbah, parashah {n}'), 'MEK': ('midrash-mekhilta-derabbi-yishmael', 'מכילתא דרבי ישמעאל, בא (פרק {g} באתר)', 'Mechilta deRabbi Yishmael, Bo (section {n} on the site)')}
def at(who, ch, v): return B(f'{ON.get(who) or SEF[who][2]}, שמות {gem(ch)}, {gem(v)}', f'{who if who in ON else SEF[who][3]}, Exodus {ch}:{v}')
def Q(who, ch, v, q):
    if who == 'T': return {'q': q, 'src': B(f'שמות {gem(ch)}, {gem(v)}', f'Exodus {ch}:{v}'), 'ref': f'tanakh-exodus/{ch}/{v}/'}
    if who in ON: return {'q': q, 'src': at(who, ch, v), 'ref': f'tanakh-exodus/{ch}/{v}/{who}'}
    if who in SEF: return {'q': q, 'src': at(who, ch, v), 'ref': f'{SEF[who][0]}/{ch + SEF[who][1]}/{v}/'}
    w, h, e = OTHER[who]; return {'q': q, 'src': B(h.format(g=gem(ch)), e.format(n=ch)), 'ref': f'{w}/{ch}/{v}/'}
def R(q, work, sec, idx, he, en, who=''): return {'q': q, 'src': B(he, en), 'ref': f'{work}/{sec}/{idx}/{who}'}
def SD(sec, idx, q): return R(q, 'reference-seder-hadorot', sec, idx, 'סדר הדורות, אלף השלישי', 'Seder HaDoros, third millennium')
def P(ch, v): return B(f'{gem(ch)}, {v if isinstance(v, str) else gem(v)}', f'{ch}:{v}')
def pv(ch, a, b=None): return B(f'{gem(ch)}, {gem(a)}' + (f'–{gem(b)}' if b else ''), f'{ch}:{a}' + (f'-{b}' if b else ''))
def c(he, en, src=None, col=None): d = B(he, en); d.update({'src': src} if src else {}); d.update({'c': col} if col else {}); return d
NS = c('לא נאמר', 'not stated', None, 'g')
D = {str(k): [] for k in (6, 7, 8, 9, 10, 11, 12, 13)}
def add(id, sec, atp, kind, title, text, views, made='ai-chart', also=()):
    D[str(sec)].append({'id': id, 'at': atp, 'kind': kind, 'title': title, 'text': text, 'views': views, 'credit': {'author': 'Torah World', 'url': '', 'license': 'CC0'}, 'made': made, 'checked': id in CHECKED})
    for a in also: D[a.split(':')[0]].append({'same': id, 'at': a})
PES = B('הפסוקים', 'The pesukim')
MK = [('דם', 'Blood'), ('צפרדע', 'Frogs'), ('כינים', 'Lice'), ('ערוב', 'Arov'), ('דבר', 'Pestilence'), ('שחין', 'Boils'), ('ברד', 'Hail'), ('ארבה', 'Locusts'), ('חושך', 'Darkness'), ('מכת בכורות', 'Firstborn')]
MW = [pv(7, 14, 25), B('ז, כו – ח, יא', '7:26-8:11'), pv(8, 12, 15), pv(8, 16, 28), pv(9, 1, 7), pv(9, 8, 12), pv(9, 13, 35), pv(10, 1, 20), pv(10, 21, 23), B('יא, ד–ח; יב, כט–ל', '11:4-8; 12:29-30')]
mk = lambda i: c(f'{i + 1}. {MK[i][0]}', f'{i + 1}. {MK[i][1]}', MW[i])

# ---- 1. the ten makkos
no = c('לא נאמרה התראה', 'no warning is stated', None, 'e')
T1 = [
 [c('כן: בבוקר, על שפת היאור', 'yes: in the morning, at the river', pv(7, 15, 18), 'c'), c('אהרן, במטה', 'Aharon, with the staff', pv(7, 19, 20), 'a'), c('כל המים שביאור נהפכו לדם; הדגה מתה; דם בכל הארץ, בעצים ובאבנים', 'all the water in the river became blood; the fish died; blood in all the land, in wood and in stone', pv(7, 19, 21)), NS, c('שבעת ימים', 'seven days', pv(7, 25))],
 [c('כן: ״בא אל פרעה״', 'yes: "come to Pharaoh"', pv(7, 26, 29), 'c'), c('אהרן, ידו במטה', 'Aharon, his hand with the staff', pv(8, 1, 2), 'a'), c('פרעה, עבדיו ועמו: בבתים, במיטות, בתנורים', 'Pharaoh, his servants and his people: in houses, beds and ovens', pv(7, 28, 29)), NS, c('משה התפלל, והצפרדעים מתו; פרעה קבע ״למחר״', 'Moshe prayed and the frogs died; Pharaoh had fixed "tomorrow"', pv(8, 6, 9))],
 [no, c('אהרן, במטה, בעפר', 'Aharon, with the staff, on the dust', pv(8, 12, 13), 'a'), c('אדם ובהמה; גם החרטומים לא יכלו', 'man and beast; the chartumim could not do it', pv(8, 13, 14)), NS, NS],
 [c('כן: בבוקר, כשיצא המימה', 'yes: in the morning, when he went out to the water', pv(8, 16, 19), 'c'), c('ד׳; מטה לא נזכר', 'Hashem; no staff is mentioned', pv(8, 20), 'd'), c('בית פרעה, בית עבדיו וכל ארץ מצרים', 'the house of Pharaoh, of his servants, and all the land', pv(8, 20)), c('ארץ גושן הובדלה', 'the land of Goshen was set apart', pv(8, 18, 19), 'c'), c('משה התפלל, והערוב סר; ״לא נשאר אחד״', 'Moshe prayed and it left; "not one remained"', pv(8, 25, 27))],
 [c('כן: ״בא אל פרעה״', 'yes: "come to Pharaoh"', pv(9, 1, 5), 'c'), c('ד׳; מטה לא נזכר', 'Hashem; no staff is mentioned', pv(9, 6), 'd'), c('המקנה אשר בשדה: סוסים, חמורים, גמלים, בקר וצאן; ״וימת כל מקנה מצרים״', 'the livestock in the field: horses, donkeys, camels, cattle and sheep; "all the livestock of Mitzrayim died"', B('ט, ג; ט, ו', '9:3; 9:6')), c('ממקנה בני ישראל לא מת אחד', 'of the livestock of Bnei Yisrael not one died', pv(9, 6, 7), 'c'), NS],
 [no, c('משה זרק פיח כבשן; אהרן לקח עמו', 'Moshe threw soot of a furnace; Aharon took it with him', pv(9, 8, 10), 'b'), c('אדם ובהמה; גם החרטומים', 'man and beast; the chartumim too', pv(9, 10, 11)), NS, NS],
 [c('כן: בבוקר, לפני פרעה', 'yes: in the morning, before Pharaoh', pv(9, 13, 19), 'c'), c('משה, במטה, אל השמים', 'Moshe, with the staff, toward heaven', pv(9, 22, 23), 'b'), c('אדם, בהמה, עשב ועץ אשר בשדה; הפשתה והשעורה', 'man, beast, grass and trees in the field; the flax and the barley', B('ט, כה; ט, לא', '9:25; 9:31')), c('בארץ גושן לא היה ברד', 'in the land of Goshen there was no hail', pv(9, 26), 'c'), c('משה יצא מן העיר ופרש כפיו; הברד חדל', 'Moshe went out of the city and spread his hands; the hail stopped', pv(9, 33))],
 [c('כן: ״בא אל פרעה״', 'yes: "come to Pharaoh"', pv(10, 1, 6), 'c'), c('משה, במטה; רוח קדים הביאה את הארבה', 'Moshe, with the staff; an east wind brought the locusts', pv(10, 12, 13), 'b'), c('כל עשב הארץ ופרי העץ שהותיר הברד', 'all the grass and the fruit of the trees that the hail had left', pv(10, 15)), NS, c('משה התפלל; רוח ים נשאה את הארבה ימה סוף', 'Moshe prayed; a west wind carried the locusts into Yam Suf', pv(10, 18, 19))],
 [no, c('משה נטה ידו על השמים', 'Moshe stretched his hand toward heaven', pv(10, 21, 22), 'b'), c('לא ראו איש את אחיו ולא קמו איש מתחתיו', 'they did not see one another and did not rise from their places', pv(10, 23)), c('לכל בני ישראל היה אור במושבותם', 'all Bnei Yisrael had light in their dwellings', pv(10, 23), 'c'), c('שלושת ימים', 'three days', pv(10, 22, 23))],
 [c('כן: משה אמר לפרעה', 'yes: Moshe told Pharaoh', pv(11, 4, 8), 'c'), c('ד׳', 'Hashem', pv(12, 29), 'd'), c('כל בכור, מבכור פרעה עד בכור השבי, וכל בכור בהמה', 'every firstborn, from the firstborn of Pharaoh to the firstborn of the captive, and every firstborn of beasts', pv(12, 29)), c('״ולא יהיה בכם נגף״', '"there shall be no plague among you"', pv(12, 13), 'c'), c('בחצי הלילה', 'at midnight', pv(12, 29))]]
add('ex-makkos', 7, '7:14', 'chart', B('עשר המכות: התראה, מי הביא, במי פגעו', 'The ten makkos: warning, who brought it, whom it struck'),
 B('הטבלה הראשונה רק מן הפסוקים. מה שלא כתוב בפסוקים רשום ״לא נאמר״.', 'The first table is only from the pesukim. What the pesukim do not say is marked "not stated".'),
 [{'who': PES, 'source': B('שמות ז, יד – יב, ל', 'Exodus 7:14-12:30'), 'table': {'cols': [B('מכה', 'Makkah'), B('התראה', 'Warning'), B('מי הביא', 'Who brought it'), B('במי או במה', 'Whom or what it struck'), B('ישראל', 'Yisrael'), B('כמה זמן, ואיך סר', 'How long, how it ended')], 'rows': [[mk(i)] + r for i, r in enumerate(T1)]}},
  {'who': ON and B('רש״י', 'Rashi'), 'tab': B('רש״י: למה אהרן', 'Rashi: why Aharon'), 'source': B('רש״י, שמות ז, יט; ח, יב', 'Rashi, Exodus 7:19; 8:12'), 'table': {'cols': [B('מכה', 'Makkah'), B('למה לא על ידי משה', 'Why not by Moshe')], 'rows': [[c('דם, צפרדע', 'Blood, frogs'), c('היאור הגן על משה כשהושלך לתוכו', 'the river protected Moshe when he was put into it', pv(7, 19))], [c('כינים', 'Lice'), c('העפר הגן עליו כשטמן את המצרי בחול', 'the dust protected him when he hid the Egyptian in the sand', pv(8, 12))]]},
   'quotes': [Q('Rashi', 7, 19, 'לפי שהגן היאור על משה כשנשלך לתוכו, לפיכך לא לקה על ידו לא בדם ולא בצפרדעים, ולקה על ידי אהרן'), Q('Rashi', 8, 12, 'לא היה העפר כדאי ללקות ע"י משה, לפי שהגן עליו כשהרג את המצרי ויטמנהו בחול, ולקה על ידי אהרן')]},
  {'who': B('אבן עזרא', 'Ibn Ezra'), 'tab': B('אבן עזרא: למטה ולמעלה', 'Ibn Ezra: low and high'), 'source': at('Ibn Ezra', 8, 12), 'table': {'cols': [B('על ידי', 'By'), B('מכות', 'Makkos'), B('היכן', 'Where')], 'rows': [
     [c('אהרן, במטה', 'Aharon, with the staff', None, 'a'), c('דם, צפרדע, כינים', 'blood, frogs, lice'), c('למטה: במים ובעפר', 'low: in the water and in the dust')], [c('משה, במטה', 'Moshe, with the staff', None, 'b'), c('ברד, ארבה, חושך', 'hail, locusts, darkness'), c('למעלה, באוויר', 'high, in the air')],
     [c('משה, בלא מטה, ומעט שיתוף לאהרן', 'Moshe, without a staff, Aharon with a small part', None, 'b'), c('שחין', 'boils'), c('הפיח נזרק השמימה', 'the soot was thrown toward heaven', pv(9, 8))], [c('בלא מטה', 'without a staff', None, 'd'), c('ערוב, דבר, מכת בכורות', 'arov, pestilence, firstborn'), NS]]},
   'quotes': [Q('Ibn Ezra', 8, 12, 'דע כי על יד אהרן היו השלש המכות הראשונות, והאותות היו בשפלים'), Q('Ibn Ezra', 8, 12, 'והמכות שהיו על יד משה במטה היו בעליונים, כמו שמעלתו עליונה ממעלת אהרן, כמו מכת הברד והארבה שהרוח הביאה והחשך שהיה באויר, גם מכת השחין היתה על ידו, רק שלש בלא מטה, והם ערוב, ודבר, ומכת בכורים, ואחת בלא מטה על ידי משה ומעט שיתוף לאהרן והיא מכת השחין')]}],
 also=('8:1', '9:1', '10:1', '11:4'))
save('tanakh-exodus', D)
