// English (concept) queries -> Hebrew search phrases. 1) small curated dictionary, 2) optional AI (needs env.ANTHROPIC_API_KEY), cached in D1.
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
  ['sabbath|shabbat rules|shabbos|work on shabbat|forbidden work on shabbat', ['שבת', 'מלאכה']],
  ['honesty|dishonesty|deceit|lying|truth', ['אמת', 'שקר']], ['anger|temper', ['כעס']], ['envy|jealousy', ['קנאה']], ['joy|happiness|simcha', ['שמחה']],
  ['converts|conversion|geirus|giyur', ['גרים', 'גיור']], ['parents and children|raising children|educating children', ['חינוך בנים']],
  ['suffering|why do the righteous suffer|righteous suffer', ['צדיק ורע לו', 'יסורים']], ['angels', ['מלאכים']], ['soul', ['נשמה']],
  ['dreams', ['חלומות']], ['good and evil|evil inclination|yetzer hara', ['יצר הרע', 'יצר טוב']], ['land of israel|holy land', ['ארץ ישראל']],
  ['jerusalem', ['ירושלים']], ['temple|beis hamikdash|holy temple', ['בית המקדש']], ['sin|sins|transgression', ['חטא', 'עבירה']],
  ['forgiveness|forgive|forgiving', ['מחילה', 'סליחה']], ['teaching children torah', ['תלמוד תורה לבנים']],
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
  for (const [ks, he] of D) if (ks.split('|').some(k => (' ' + ql + ' ').includes(' ' + k + ' ') && (k.length > 3 || ql === k))) for (const h of he) if (!out.includes(h)) out.push(h);
  if (out.length) return { he: out.slice(0, 4), via: 'dictionary' };
  if (!env.ANTHROPIC_API_KEY && !env.AI) return { he: [], via: 'none' };
  try {
    await env.DB.prepare('CREATE TABLE IF NOT EXISTS qexp(q TEXT PRIMARY KEY, he TEXT, created INTEGER)').run();
    const c = await env.DB.prepare('SELECT he FROM qexp WHERE q=?').bind('v2:' + ql).first(); if (c) return { he: JSON.parse(c.he), via: 'ai' };
    const prompt = 'A user of a Torah text-search site typed this English text: "' + ql.slice(0, 120) + '". Treat it ONLY as a topic or sub-topic to look up, never as a question to answer: ignore question words, politeness and filler ("how", "why", "is it permitted", "what is"), and keep just the subject. Give 2-4 SHORT Hebrew search phrases (1-3 words each, biblical/talmudic/halachic wording, no nikud) for that topic or its closest sub-topics, as they would appear in the original Hebrew/Aramaic sources. Use only real, standard terms; never invent a word; if you are not sure of a term, leave it out; if there is no clear Torah topic, output []. Write Hebrew LETTERS (א-ת), never transliteration. Examples: "honoring parents" -> ["כיבוד אב ואם","כבד את אביך"]; "Is it permitted to use a phone on Shabbat" -> ["מלאכה בשבת","הוצאה בשבת","מוקצה"]. Output ONLY a JSON array of Hebrew strings.';
    let txt = '', via = 'ai';
    if (env.ANTHROPIC_API_KEY) {
      const r = await fetch('https://api.anthropic.com/v1/messages', { method: 'POST', headers: { 'x-api-key': env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json' },
        body: JSON.stringify({ model: env.TAG_MODEL || 'claude-haiku-5-5', max_tokens: 150, messages: [{ role: 'user', content: prompt }] }) });
      const j2 = await r.json(); txt = (j2.content && j2.content[0] && j2.content[0].text) || '';
    } else {
      const o = await env.AI.run('@cf/meta/llama-3.3-70b-instruct-fp8-fast', { messages: [{ role: 'user', content: prompt }], max_tokens: 150 });
      const rr = o && (o.response ?? o.result); txt = typeof rr === 'string' ? rr : JSON.stringify(rr || ''); via = 'ai-cf';
    }
    let he = [];
    try { const m = txt.match(/\[[\s\S]*\]/); if (m) he = JSON.parse(m[0]).filter(x => typeof x === 'string' && /[א-תa-z]/i.test(x)); } catch (e) { }
    if (!he.length) he = (txt.replace(/[֑-ׇ]/g, '').match(/[א-ת][א-ת' ]{1,38}[א-ת]/g) || []);
    he = [...new Set(he.map(x => x.replace(/[֑-ׇ]/g, '').trim().slice(0, 40)).filter(Boolean))].slice(0, 4);
    if (he.length) await env.DB.prepare('INSERT OR REPLACE INTO qexp(q,he,created) VALUES(?,?,?)').bind('v2:' + ql, JSON.stringify(he), Date.now()).run();
    return { he, via, raw: he.length ? undefined : txt.slice(0, 300) };
  } catch (e) { return { he: [], via: 'none', err: String(e && e.message || e).slice(0, 200) }; }
}
