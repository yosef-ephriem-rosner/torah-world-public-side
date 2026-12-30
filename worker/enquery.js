// English (concept) queries -> Hebrew search phrases, by a word list only (no AI since 30 December 2026: a plain script, no cost, no invented terms).
// To add a term: one line [english forms separated by |, [Hebrew phrases]]. Single words of the second list are tried when no phrase matches.
const D = [
  ['honor parents|honoring parents|honour parents|respect parents|respect your parents|kibud av', ['כיבוד אב ואם', 'כבד את אביך ואת אמך']],
  ['lost object|lost objects|lost property|lost item|returning lost|return of lost|return lost', ['השבת אבדה', 'אבדה']],
  ['love your neighbor|love thy neighbor|love your neighbour|love your fellow', ['ואהבת לרעך כמוך']],
  ['free will|free choice|freedom of choice', ['בחירה חפשית', 'הכל בידי שמים חוץ מיראת שמים']],
  ['messiah|moshiach|mashiach|coming of the messiah', ['ביאת המשיח', 'ימות המשיח']],
  ['charity|tzedakah|tzedaka|giving to the poor|poor people', ['צדקה', 'מתנות עניים']],
  ['repentance|teshuva|teshuvah|returning to god', ['תשובה', 'בעלי תשובה']],
  ['gossip|slander|evil speech|lashon hara|speaking badly', ['לשון הרע', 'רכילות']],
  ['humility|humble|arrogance|pride', ['ענוה', 'גאוה']],
  ['faith|belief in god|emunah', ['אמונה']], ['trust in god|bitachon', ['בטחון']],
  ['reward and punishment|reward punishment', ['שכר ועונש']],
  ['resurrection|revival of the dead|techiyas hameisim', ['תחיית המתים']],
  ['creation of the world|creation story|how the world was created', ['בראשית ברא', 'מעשה בראשית']],
  ['torah study|learning torah|study of torah', ['תלמוד תורה']],
  ['hospitality|welcoming guests|guests', ['הכנסת אורחים']], ['visiting the sick|bikur cholim', ['ביקור חולים']],
  ['peace|pursue peace|making peace', ['שלום', 'רדף שלום']], ['kindness|acts of kindness|chesed', ['גמילות חסדים']],
  ['theft|stealing|robbery|thief', ['גזל', 'גנב']], ['murder|killing|bloodshed', ['שפיכות דמים', 'רוצח']],
  ['damages|damage|liability for damages', ['נזיקין', 'נזק']], ['wages|paying workers|workers wages|employee', ['שכר שכיר', 'בל תלין']],
  ['idolatry|idol worship|idols', ['עבודה זרה']], ['fast day|fasting|fasts', ['תענית']], ['sacrifices|offerings|korbanot|korbanos', ['קרבנות']],
  ['interest|usury|lending with interest', ['ריבית', 'נשך']], ['oath|oaths|swearing', ['שבועה']], ['vow|vows', ['נדר', 'נדרים']],
  ['witnesses|testimony', ['עדים', 'עדות']], ['divorce|get', ['גט', 'גירושין']], ['marriage|wedding|betrothal', ['קידושין', 'נישואין']],
  ['mourning|mourner|shiva|death and burial', ['אבלות', 'אבל']], ['modesty|tznius|tzniut', ['צניעות']],
  ['dietary laws|kosher|forbidden foods|kashrus|kashrut', ['מאכלות אסורות', 'כשרות']],
  ['milk and meat|meat and milk', ['בשר בחלב']], ['prayer|praying|how to pray', ['תפלה']], ['blessings|berachot|berachos', ['ברכות']],
  ['sabbath|shabbat|shabbos|shabbat rules|work on shabbat|forbidden work on shabbat', ['שבת', 'מלאכה']],
  ['honesty|dishonesty|deceit|lying|truth', ['אמת', 'שקר']], ['anger|temper', ['כעס']], ['envy|jealousy', ['קנאה']], ['joy|happiness|simcha', ['שמחה']],
  ['converts|conversion|geirus|giyur', ['גרים', 'גיור']], ['parents and children|raising children|educating children', ['חינוך בנים']],
  ['suffering|why do the righteous suffer|righteous suffer', ['צדיק ורע לו', 'יסורים']], ['angels', ['מלאכים']], ['soul', ['נשמה']],
  ['dreams', ['חלומות']], ['good and evil|evil inclination|yetzer hara', ['יצר הרע', 'יצר טוב']], ['land of israel|holy land', ['ארץ ישראל']],
  ['jerusalem', ['ירושלים']], ['temple|beis hamikdash|holy temple', ['בית המקדש']], ['sin|sins|transgression', ['חטא', 'עבירה']],
  ['forgiveness|forgive|forgiving', ['מחילה', 'סליחה']], ['teaching children torah', ['תלמוד תורה לבנים']],
  ['passover|pesach|pesah|matzah|matza|chametz|leaven', ['פסח', 'מצה', 'חמץ']], ['seder|four cups|haggadah', ['ליל הסדר', 'ארבע כוסות', 'הגדה']],
  ['sukkot|sukkos|sukkah|tabernacles|booth', ['סוכה', 'חג הסוכות']], ['lulav|four species|etrog|esrog', ['לולב', 'ארבעה מינים', 'אתרוג']],
  ['shavuot|shavuos|giving of the torah|mount sinai', ['שבועות', 'מתן תורה', 'הר סיני']], ['rosh hashanah|rosh hashana|new year|shofar', ['ראש השנה', 'שופר']],
  ['yom kippur|day of atonement|atonement', ['יום הכפורים', 'כפרה']], ['chanukah|hanukkah|chanukkah|menorah', ['חנוכה', 'נר חנוכה']],
  ['purim|megillah|esther', ['פורים', 'מגילה']], ['tisha bav|tisha b av|ninth of av|destruction of the temple', ['תשעה באב', 'חורבן הבית']],
  ['new moon|rosh chodesh', ['ראש חודש']], ['tefillin|phylacteries', ['תפלין']], ['tzitzit|tzitzis|fringes', ['ציצית']], ['mezuzah|mezuza', ['מזוזה']],
  ['circumcision|bris|brit milah', ['מילה', 'ברית מילה']], ['shema|hear o israel', ['קריאת שמע', 'שמע ישראל']], ['grace after meals|birkat hamazon|bentching', ['ברכת המזון']],
  ['washing hands|netilat yadayim|hand washing', ['נטילת ידים']], ['kiddush', ['קידוש']], ['havdalah', ['הבדלה']], ['candle lighting|shabbat candles|sabbath candles|shabbos candles', ['הדלקת נרות', 'נר שבת']],
  ['eruv', ['עירוב']], ['muktzeh|muktza|muktzah', ['מוקצה']], ['carrying on shabbat|carry on shabbat|carry on shabbos|carrying on shabbos', ['הוצאה', 'מלאכת הוצאה']], ['cooking on shabbat', ['בישול בשבת']],
  ['purity|impurity|tumah|tahara|ritual purity', ['טומאה', 'טהרה']], ['mikvah|mikveh|ritual bath', ['מקוה']], ['shemitah|shmita|sabbatical year', ['שמיטה', 'שביעית']],
  ['tithes|tithe|maaser|terumah', ['מעשר', 'תרומה']], ['firstborn|first born|bechor', ['בכור']], ['priests|priest|kohen|kohanim', ['כהן', 'כהנים']], ['levites|levi', ['לוים']],
  ['priestly blessing|birkat kohanim', ['ברכת כהנים']], ['high priest', ['כהן גדול']], ['tabernacle|mishkan', ['משכן']], ['red heifer|parah adumah', ['פרה אדומה']],
  ['ten commandments|decalogue', ['עשרת הדברות']], ['golden calf', ['עגל הזהב', 'העגל']], ['exodus from egypt|leaving egypt|egypt', ['יציאת מצרים']], ['manna', ['מן']],
  ['flood|noah', ['המבול', 'נח']], ['tower of babel', ['דור הפלגה', 'מגדל בבל']], ['binding of isaac|akeidah|akedah', ['עקידת יצחק', 'עקידה']],
  ['patriarchs|abraham isaac jacob', ['אבות']], ['moses', ['משה רבינו']], ['king david', ['דוד המלך']], ['king solomon', ['שלמה המלך']], ['prophecy|prophets|prophet', ['נבואה', 'נביא']],
  ['world to come|afterlife|olam haba', ['העולם הבא', 'עולם הבא']], ['garden of eden|paradise', ['גן עדן']], ['gehinnom|hell|gehenna', ['גיהנם']],
  ['fear of god|fear of heaven|yiras shamayim', ['יראת שמים']], ['love of god|loving god', ['אהבת השם', 'ואהבת את']], ['sanctifying god|kiddush hashem', ['קידוש השם']],
  ['desecrating god|chillul hashem', ['חילול השם']], ['laziness|zeal|zerizus', ['עצלות', 'זריזות']], ['patience|tolerance', ['סבלנות']], ['gratitude|thanks|hakaras hatov', ['הכרת הטוב']],
  ['shame|embarrassing others|humiliating', ['הלבנת פנים', 'מלבין פני חבירו']], ['judging favorably|benefit of the doubt', ['דן לכף זכות']], ['honoring the elderly|elders', ['זקן', 'מפני שיבה תקום']],
  ['honoring teachers|teacher|rabbi and student', ['כבוד רבו', 'רב ותלמיד']], ['wise men|torah scholars|talmid chacham', ['תלמיד חכם', 'תלמידי חכמים']], ['husband and wife|marital harmony|shalom bayit', ['שלום בית', 'איש ואשה']],
  ['inheritance|heirs|wills', ['ירושה', 'נחלה']], ['loans|lending|borrowing|debt', ['הלואה', 'מלוה', 'חוב']], ['buying and selling|sales|commerce|business', ['מקח וממכר', 'משא ומתן']],
  ['overcharging|price fraud|onaah', ['אונאה']], ['partners|partnership', ['שותפים']], ['neighbors|neighbor damages', ['שכנים', 'נזקי שכנים']], ['ox that gores|goring ox', ['שור המועד', 'שור שנגח']],
  ['judges|court|beis din|beit din', ['דיינים', 'בית דין']], ['king|kingship|monarchy', ['מלך', 'מלכות']], ['war|warfare', ['מלחמה']], ['cities of refuge', ['ערי מקלט']],
  ['animals|cruelty to animals|tzaar baalei chaim', ['צער בעלי חיים']], ['slaughter|shechitah|shechita', ['שחיטה']], ['bread|blessing on bread', ['פת', 'המוציא']], ['wine', ['יין']],
  ['healing|doctor|medicine|illness', ['רפואה', 'רופא', 'חולה']], ['saving a life|pikuach nefesh|danger to life', ['פיקוח נפש', 'סכנת נפשות']], ['sorcery|witchcraft|magic', ['כישוף']],
  ['astrology|stars|zodiac', ['מזל', 'מזלות']], ['blessing and curse|curses', ['ברכה וקללה']], ['heaven and earth', ['שמים וארץ']], ['night and day', ['יום ולילה']],
];
const STOP = new Set('the of to and for your my as in on a an is are be not do does with what how why when who which that this it from by or at into about can should must may'.split(' '));
const CONCEPT = new Set(D.flatMap(([k]) => k.split('|').flatMap(x => x.split(' '))).filter(w => w.length > 3 && !STOP.has(w)));
export function looksEnglish(q, handKeys) {
  if (!/^[A-Za-z][A-Za-z'’ ,.\-?!]*$/.test(q)) return false;
  const ws = q.toLowerCase().replace(/[^a-z' ]/g, ' ').split(/\s+/).filter(Boolean);
  if (!ws.length) return false;
  if (ws.some(w => STOP.has(w))) return true;
  return ws.length >= 2 ? ws.some(w => CONCEPT.has(w) && !handKeys(w)) : (CONCEPT.has(ws[0]) && !handKeys(ws[0]));
}
export async function expandEnglish(env, q) {
  const ql = q.toLowerCase().replace(/[^a-z' ]/g, ' ').replace(/\s+/g, ' ').trim(), out = [];
  const hits = [];   // the longest matching phrase first ("carry on shabbat" before "shabbat")
  for (const [ks, he] of D) { const k = ks.split('|').filter(k => (' ' + ql + ' ').includes(' ' + k + ' ') && (k.length > 3 || ql === k)).sort((a, b) => b.length - a.length)[0]; if (k) hits.push([k.length, he]); }
  for (const [, he] of hits.sort((a, b) => b[0] - a[0])) for (const h of he) if (!out.includes(h)) out.push(h);
  if (out.length) return { he: out.slice(0, 4), via: 'dictionary' };
  // no phrase matched: try the single words of the list (e.g. "laws of shofar blowing" -> shofar)
  for (const w of ql.split(' ')) if (w.length > 3 && !STOP.has(w)) for (const [ks, he] of D) if (ks.split('|').includes(w)) for (const h of he) if (!out.includes(h)) out.push(h);
  return out.length ? { he: out.slice(0, 4), via: 'words' } : { he: [], via: 'none' };
}
