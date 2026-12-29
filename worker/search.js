// Full-text search over the static index in R2 (search/manifest.json + search/<v>/<family>/<key>.bin). Built by scripts/build_search_index.py, see docs/SEARCH_DESIGN.md.
// searchText(env, url) -> { text:[{work,sec,idx,he,kind,who,score?,fuzzy?,matched?}], more, next, suggest?, meta } | null (null = no index yet -> caller falls back to D1 LIKE search)
// v2: BM25-style relevance ranking, misspelling/variant tolerance (consonant-skeleton dictionary), transliteration, AND/phrase/near:N/-exclusion syntax.
const CODE = {}; 'אבגדהוזחטיכלמנסעפצקרשת'.split('').forEach((c, i) => { CODE[c] = i + 1; });
const FINAL = { 'ך': 'כ', 'ם': 'מ', 'ן': 'נ', 'ף': 'פ', 'ץ': 'צ' };
const PREFIX = 'ובהכלמש';
const REMOVE = /[֑-ׇֽֿׁׂׅׄ‍"'׳״]/g;
const TOKEN = /[֑-ׇֽֿׁׂׅׄא-ת‍"'׳״]+/g;
const TAGS = /<[^>]*>/g, BR = /<br\s*\/?>/gi;
const strip = s => s.replace(BR, ' ').replace(TAGS, '');
const BLOCK = 128;
const fold = w => w.replace(REMOVE, '').replace(/[ךםןףץ]/g, c => FINAL[c]);
// Holy names are written in the texts with a changed letter; match them under the ordinary spelling (same rules as canon() in scripts/build_search_index.py).
const U = (...c) => String.fromCharCode(...c);
const SHORT = new RegExp(U(0x5e7) + '(?=[\\u0591-\\u05af]*\\u05b5[\\u0591-\\u05bd]*' + U(0x5dc) + ')', 'g');
const FOUR = new RegExp('^' + U(0x5d3) + "[\\u0591-\\u05af]*'$"), FOURW = U(0x5d9, 0x5d4, 0x5d5, 0x5d4);
const C1 = U(0x5d0, 0x5dc, 0x5e7, 0x5d9), C2 = U(0x5d0, 0x5dc, 0x5d5, 0x5e7), C3 = U(0x5e9, 0x5e7, 0x5d9), C4 = U(0x5e6, 0x5d1, 0x5e7, 0x5d5, 0x5ea), KUF = U(0x5e7);
const canon = w => {
  if (!w.includes(KUF)) return w;
  for (let p = 0; p < Math.min(4, w.length); p++) {
    if (p && !PREFIX.includes(w[p - 1])) break;
    const sw = (i, x) => w.slice(0, p + i) + U(x) + w.slice(p + i + 1);
    if (w.startsWith(C1, p)) return sw(2, 0x5d4);
    if (w.startsWith(C2, p)) return sw(3, 0x5d4);
    if (w.length === p + 3 && w.startsWith(C3, p)) return sw(1, 0x5d3);
    if (w.length === p + 5 && w.startsWith(C4, p)) return sw(2, 0x5d0);
  }
  return w;
};
// the two-letter name with its points: qamats, and a mappiq in the heh
const YAH = new RegExp(U(0x5e7) + '(?=[\\u0591-\\u05bd]*\\u05b8[\\u0591-\\u05bd]*' + U(0x5d4) + '[\\u0591-\\u05bb\\u05bd]*\\u05bc(?![\\u05d0-\\u05ea]))', 'g');
export const words = s => strip(s).replace(SHORT, U(0x5d0)).replace(YAH, U(0x5d9)).replace(REMOVE, '').replace(/[ךםןףץ]/g, c => FINAL[c]).replace(/[^א-ת]+/g, ' ').trim().split(' ').filter(Boolean).map(canon);
const keysOf = w => { const o = [w]; for (let i = 0; i < 2 && w.length >= 3 && PREFIX.includes(w[0]); i++) { w = w.slice(1); o.push(w); } return o; };
const keyOf = (t, split) => { let k = ''; for (let i = 0; i < 2; i++) k += String.fromCharCode(96 + CODE[t[i]]); if (split && split.includes(k)) k = t.length >= 3 ? k + String.fromCharCode(96 + CODE[t[2]]) : k + '_'; return k; };

// ---- manifest (cached per isolate)
let MAN = null, MAN_AT = 0, MAN_P = null;
async function manifest(env) {
  if (MAN && Date.now() - MAN_AT < 300000) return MAN;
  if (!MAN_P) MAN_P = (async () => {
    const o = await env.R2.get('search/manifest.json'); if (!o) return null;
    const m = await o.json(); m.byLo = m.books.slice().sort((a, b) => a.lo - b.lo);
    m.dict = m.prior = (m.schema || 1) >= 2;
    m.whoById = {}; m.whoByName = {}; m.who.forEach(w => { m.whoById[w.id] = w; m.whoByName[w.name] = w; });
    return m;
  })().finally(() => { MAN_P = null; });
  const m = await MAN_P; if (m) { MAN = m; MAN_AT = Date.now(); } return m || MAN;
}
// global segment id -> {book, sec, idx(1-based)}. secs and n are one string per book ('1|2|3'), taken apart only for the books that a search meets:
// building the 330,000 places of all books on every cold start went over the CPU limit (error 1102). Lists, the older form, still work.
function locate(m, gid) {
  let lo = 0, hi = m.byLo.length - 1;
  while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (m.byLo[mid].lo <= gid) lo = mid; else hi = mid - 1; }
  const b = m.byLo[lo];
  if (!b.st) { if (typeof b.secs === 'string') { b.secs = b.secs.split('|'); b.n = b.n.split('|').map(Number); } let s = b.lo; b.st = b.n.map(n => { const x = s; s += n; return x; }); }
  lo = 0; hi = b.st.length - 1;
  while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (b.st[mid] <= gid) lo = mid; else hi = mid - 1; }
  return { book: b.id, sec: b.secs[lo], idx: gid - b.st[lo] + 1 };
}

// ---- shard access (R2 + small isolate cache)
const CACHE = new Map(); let CACHE_BYTES = 0;
const LOCS = new Map();
async function locs(env, m, fam) {      // shard key -> [pack, offset, length] (packs of ~16 MB, read with R2 range requests)
  const k = m.v + '/' + fam;
  if (!LOCS.has(k)) LOCS.set(k, env.R2.get('search/' + k + '.loc.json').then(o => o ? o.json() : {}).catch(e => { LOCS.delete(k); throw e; }));
  return LOCS.get(k);
}
async function shard(env, m, fam, key) {
  const k = m.v + '/' + fam + '/' + key;
  if (CACHE.has(k)) { const v = CACHE.get(k); CACHE.delete(k); CACHE.set(k, v); return v; }
  const l = (await locs(env, m, fam))[key]; let u8 = null;
  if (l) { const o = await env.R2.get('search/' + m.v + '/' + fam + '/p' + l[0] + '.bin', { range: { offset: l[1], length: l[2] } }); if (o) u8 = new Uint8Array(await o.arrayBuffer()); }
  CACHE.set(k, u8); CACHE_BYTES += u8 ? u8.length : 0;
  while (CACHE_BYTES > 48e6 && CACHE.size > 1) { const f = CACHE.keys().next().value; CACHE_BYTES -= CACHE.get(f)?.length || 0; CACHE.delete(f); }
  return u8;
}
function varint(u8, p) { let x = 0, mul = 1, b; do { b = u8[p.i++]; x += (b & 127) * mul; mul *= 128; } while (b & 128); return x; }
// find a term in a shard -> list cursor (or null)
function openTerm(u8, term) {
  if (!u8) return null;
  const n = u8[4] | u8[5] << 8 | u8[6] << 16 | u8[7] << 24, dlen = u8[8] | u8[9] << 8 | u8[10] << 16 | u8[11] << 24;
  const t = new Uint8Array(term.length); for (let i = 0; i < term.length; i++) t[i] = CODE[term[i]];
  let p = 12, idx = -1; const end = 12 + dlen;
  for (let ti = 0; p < end; ti++) {   // linear scan of the dictionary (NUL separated, sorted)
    let j = 0; while (j < t.length && u8[p + j] === t[j]) j++;
    if (j === t.length && u8[p + j] === 0) { idx = ti; break; }
    while (u8[p] !== 0) p++; p++;
  }
  if (idx < 0) return null;
  const offBase = end, postBase = end + 4 * (n + 1);
  const rd = o => u8[offBase + 4 * o] | u8[offBase + 4 * o + 1] << 8 | u8[offBase + 4 * o + 2] << 16 | u8[offBase + 4 * o + 3] * 16777216;
  return listCursor(u8, postBase + rd(idx), postBase + rd(idx + 1));
}
function listCursor(u8, start, endp) {
  const q = { i: start }; const count = varint(u8, q); const c = { count, first: [], bstart: [], blen: [] };
  if (count <= BLOCK) { c.first.push(varint(u8, q)); c.bstart.push(q.i); c.blen.push(count - 1); c.small = true; }
  else {
    const nb = Math.ceil(count / BLOCK); let prev = 0; const lens = [];
    for (let b = 0; b < nb; b++) { prev += varint(u8, q); c.first.push(prev); lens.push(varint(u8, q)); }
    let s = q.i; for (let b = 0; b < nb; b++) { c.bstart.push(s); s += lens[b]; }
  }
  c.u8 = u8; c.bi = -1; c.vals = null; c.pos = 0; return c;
}
function loadBlock(c, b) {
  if (c.bi === b) return; const vals = [c.first[b]]; const q = { i: c.bstart[b] };
  const n = c.small ? c.blen[0] : (b === c.first.length - 1 ? c.count - b * BLOCK - 1 : BLOCK - 1);
  let v = c.first[b]; for (let k = 0; k < n; k++) { v += varint(c.u8, q); vals.push(v); }
  c.bi = b; c.vals = vals; c.pos = 0;
}
// smallest value >= target, or Infinity
function seek(c, target) {
  let lo = 0, hi = c.first.length - 1;
  if (c.bi >= 0) lo = c.bi;
  if (c.first[lo] > target) lo = 0;
  while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (c.first[mid] <= target) lo = mid; else hi = mid - 1; }
  loadBlock(c, lo); const v = c.vals;
  if (v[c.pos] > target) c.pos = 0;
  while (c.pos < v.length && v[c.pos] < target) c.pos++;
  if (c.pos < v.length) return v[c.pos];
  if (lo + 1 < c.first.length) { loadBlock(c, lo + 1); return c.vals[0]; }
  return Infinity;
}

// ---- consonant skeleton (MUST match skel() in scripts/build_search_index.py): fold confusable letters, drop non-initial ו י א ה, collapse doubles; letters as chr(96+code)
const HEB = 'אבגדהוזחטיכלמנסעפצקרשת';
const SK_FOLD = { 'ח': 'כ', 'ק': 'כ', 'ט': 'ת', 'ס': 'ש', 'ע': 'א' }, SK_DROP = 'ויאה';
function skel(w) {
  let o = '', last = '';
  for (let i = 0; i < w.length; i++) { let c = SK_FOLD[w[i]] || w[i]; if (i && SK_DROP.includes(c)) continue; if (c === last) continue; o += String.fromCharCode(96 + CODE[c]); last = c; }
  return o;
}
const skelKeys = sk => { const k = [sk.slice(0, 2)]; if (sk.length >= 3) k.push(sk.slice(1, 3), sk[0] + sk[2]); return [...new Set(k)]; };
const dec = a => { let o = ''; for (let i = 0; i < a.length; i++) o += HEB[a.charCodeAt(i) - 97]; return o; };
function lev(a, b, max) {            // Damerau-Levenshtein (adjacent transposition) with early exit; returns max+1 when > max
  const n = a.length, m = b.length; if (Math.abs(n - m) > max) return max + 1;
  let p2 = null, p1 = Array.from({ length: m + 1 }, (_, j) => j);
  for (let i = 1; i <= n; i++) {
    const cur = [i]; let mn = i;
    for (let j = 1; j <= m; j++) {
      let v = Math.min(p1[j] + 1, cur[j - 1] + 1, p1[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      if (p2 && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, p2[j - 2] + 1);
      cur[j] = v; if (v < mn) mn = v;
    }
    if (mn > max) return max + 1; p2 = p1; p1 = cur;
  }
  return p1[m];
}

// ---- transliteration (Latin -> Hebrew skeleton candidates) + small hand dictionary of very common names
const HAND = {
  'bereshis bereishis bereishit bereshit breishis breishit bereisheet beresheet': 'בראשית', 'shemos shemot': 'שמות', 'vayikra vayikro': 'ויקרא', 'bamidbar bemidbar': 'במדבר', 'devarim dvarim': 'דברים',
  'shema shma': 'שמע', 'yisroel yisrael yisroeil': 'ישראל', 'hashem': 'השם', 'elokim elohim': 'אלהים', 'torah toirah': 'תורה', 'mitzvah mitzva': 'מצוה', 'mitzvos mitzvot mitzvoth': 'מצות',
  'mashiv': 'משיב', 'haruach haruah': 'הרוח', 'hageshem': 'הגשם', 'moreed morid': 'מוריד', 'rosh': 'ראש', 'hashana hashanah': 'השנה', 'yom': 'יום', 'kippur kipur': 'כפור',
  'shabbos shabbat shabbath shabbes': 'שבת', 'pesach': 'פסח', 'sukkos sukkot succos': 'סוכות', 'shavuos shavuot': 'שבועות', 'chanukah chanuka hanukkah': 'חנוכה', 'purim': 'פורים',
  'gemara gemoro': 'גמרא', 'mishna mishnah': 'משנה', 'talmud': 'תלמוד', 'halacha halachah halakha': 'הלכה', 'aggadah agadah': 'אגדה', 'midrash': 'מדרש', 'rashi': 'רשי', 'rambam': 'רמבם', 'ramban': 'רמבן',
  'berachos berakhot brachos berachot': 'ברכות', 'peah': 'פאה', 'demai': 'דמאי', 'kilayim kilaim': 'כלאים', 'shviis sheviit': 'שביעית', 'terumos terumot': 'תרומות', 'maasros maaserot': 'מעשרות',
  'eruvin eiruvin': 'עירובין', 'pesachim': 'פסחים', 'shekalim': 'שקלים', 'yoma yuma': 'יומא', 'sukkah succah': 'סוכה', 'beitzah beitza beza': 'ביצה', 'taanis taanit': 'תענית', 'megillah megilla': 'מגילה',
  'kesubos ketubot kesuvos ketuvot': 'כתובות', 'nedarim': 'נדרים', 'nazir': 'נזיר', 'sotah sota': 'סוטה', 'gittin gitin': 'גיטין', 'kiddushin kidushin': 'קידושין', 'bava baba': 'בבא', 'kama kamma': 'קמא',
  'metzia metziah': 'מציעא', 'basra batra': 'בתרא', 'sanhedrin': 'סנהדרין', 'makkos makkot': 'מכות', 'avodah avoda': 'עבודה', 'zarah zara': 'זרה', 'horayos horayot': 'הוריות',
  'zevachim': 'זבחים', 'menachos menachot': 'מנחות', 'chullin chulin': 'חולין', 'bechoros bekhorot': 'בכורות', 'arachin erechin': 'ערכין', 'temurah': 'תמורה', 'kereisos keritot': 'כריתות', 'meilah': 'מעילה', 'niddah nida': 'נדה',
  'avos avot': 'אבות', 'pirkei': 'פרקי', 'shulchan': 'שלחן', 'aruch': 'ערוך', 'tefillah tefila tefilla tfila': 'תפלה', 'amidah': 'עמידה', 'kaddish kadish': 'קדיש', 'kedusha kedushah': 'קדושה',
  'kiddush kidush': 'קדוש', 'havdalah havdala': 'הבדלה', 'tzedakah tzedaka': 'צדקה', 'teshuvah teshuva': 'תשובה', 'emunah emuna': 'אמונה', 'bitachon': 'בטחון', 'simcha simchah': 'שמחה', 'chesed': 'חסד',
  'hashgacha hashgachah': 'השגחה', 'moshiach mashiach': 'משיח', 'geulah geula': 'גאולה', 'olam': 'עולם', 'haba': 'הבא', 'neshama neshamah': 'נשמה', 'avraham': 'אברהם', 'yitzchak': 'יצחק',
  'yaakov yakov': 'יעקב', 'moshe': 'משה', 'aharon': 'אהרן', 'dovid david': 'דוד', 'shlomo': 'שלמה', 'eliyahu': 'אליהו', 'yeshayahu': 'ישעיהו', 'yirmiyahu': 'ירמיהו', 'tehillim': 'תהלים', 'mishlei': 'משלי',
  'koheles kohelet': 'קהלת', 'eichah': 'איכה', 'rus ruth': 'רות', 'esther': 'אסתר', 'daniel': 'דניאל', 'ezra': 'עזרא', 'nechemiah': 'נחמיה', 'hakadosh': 'הקדוש', 'hara': 'הרע', 'lashon': 'לשון', 'kibbud kibud': 'כבוד', 'hu': 'הוא', 'baruch': 'ברוך',
  'atah': 'אתה', 'melech': 'מלך', 'haolam': 'העולם', 'adon': 'אדון', 'echad': 'אחד', 'veahavta': 'ואהבת', 'lereacha': 'לרעך', 'kamocha': 'כמוך',
};
const HANDMAP = {}; for (const ks in HAND) for (const k of ks.split(' ')) HANDMAP[k] = words(HAND[ks]);
function latinSkeletons(word) {          // -> {vars:[skeleton], exp:expected term length}
  let w = word.toLowerCase().replace(/['’`]/g, ''), toks = [], i = 0; const V = 'aeiou';
  while (i < w.length) {
    const c = w[i], d = w.slice(i, i + 2);
    if (V.includes(c)) { let j = i; while (j < w.length && (V.includes(w[j]) || (w[j] === 'y' && j > i))) j++; toks.push({ v: w.slice(i, j) }); i = j; continue; }
    if (d === 'sh') { toks.push({ c: ['ש'] }); i += 2; } else if (d === 'ch' || d === 'kh') { toks.push({ c: ['כ'] }); i += 2; } else if (d === 'th') { toks.push({ c: ['ת'] }); i += 2; }
    else if (d === 'ts' || d === 'tz') { toks.push({ c: ['צ'] }); i += 2; } else if (d === 'ck') { toks.push({ c: ['כ'] }); i += 2; } else if (d === 'ph') { toks.push({ c: ['פ'] }); i += 2; } else if (d === 'gh') { toks.push({ c: ['ג'] }); i += 2; }
    else if (c === 'z' && w[i + 1] === 'z') { toks.push({ c: ['צ'] }); i += 2; }
    else {
      const M = { b: ['ב'], v: ['ב', 'ו'], g: ['ג'], d: ['ד'], h: ['ה', 'כ'], z: ['ז'], k: ['כ'], q: ['כ'], l: ['ל'], m: ['מ'], n: ['נ'], s: ['ש'], t: ['ת'], p: ['פ'], f: ['פ'], r: ['ר'], c: ['כ'], x: ['כ'], j: ['ג'], w: ['ו'], y: ['י'] };
      if (M[c]) toks.push({ c: M[c] }); i++;
    }
  }
  // build variants (cap 24): per consonant alternatives, final s also ת, h non-initial may vanish
  let vars = [{ s: '', n: 0 }]; let first = true, mid = 0, trailVowel = false;
  toks.forEach((t, ti) => {
    const last = ti === toks.length - 1;
    if (t.v !== undefined) { if (first) { vars = vars.map(x => ({ s: x.s + 'א', n: x.n + 1 })); first = false; } else if (last) trailVowel = true; else mid += /[oui]/.test(t.v) ? 0.5 : 0; return; }
    let alts = t.c.slice(); const ch = alts[0];
    if (ch === 'ש' && last && w.endsWith('s')) alts.push('ת');
    if (ch === 'ת' && last && w.endsWith('s')) { /* final s handled above */ }
    const nv = []; for (const x of vars) for (const a of alts) { if (a === 'ה' && !first) { nv.push({ s: x.s, n: x.n }); continue; } nv.push({ s: x.s + a, n: x.n + 1 }); }
    vars = nv.slice(0, 24); first = false;
  });
  const sks = new Set(); let minN = 99;
  for (const x of vars) { let h = ''; for (const c of x.s) h += c; const sk = skel(h); if (sk.length >= 2) { sks.add(sk); minN = Math.min(minN, x.n); } }
  return { vars: [...sks], exp: (minN === 99 ? 3 : minN) + (trailVowel ? 1 : 0) + mid };
}
const LATIN = /^[A-Za-z'’`\-]+$/;

// ---- query parsing: "phrase", -exclude, near:N, plain words (AND)
function parseQuery(q, P) {
  let phraseAll = P.get('phrase') === '1'; q = q.trim();
  if (/^["“„].*["”]$/.test(q)) { phraseAll = true; q = q.slice(1, -1); }
  let near = 0; const units = [], excl = []; const latin = [];
  const re = /(?:^|\s)-(?=\S)([^\s"“]+)|["“„]([^"”“]*)["”]?|near:(\d+)|(\S+)/g; let m, n = 0;
  const tokenWords = tok => { if (LATIN.test(tok) && /[A-Za-z]/.test(tok)) { const k = tok.toLowerCase().replace(/['’`]/g, ''); latin.push(tok); const h = HANDMAP[k]; return h ? { w: h, hand: true } : { lat: k }; } return { w: words(tok) }; };
  const flat = []; // sequence of {kind:'w'|'ph'|'ex', words|lat}
  while ((m = re.exec(q)) && n++ < 40) {
    if (m[1] !== undefined) { const t = tokenWords(m[1]); if (t.w) excl.push(...t.w); continue; }
    if (m[3] !== undefined) { near = Math.min(50, Math.max(1, +m[3])); continue; }
    if (m[2] !== undefined) { const ws = []; for (const t of m[2].split(/\s+/).filter(Boolean)) { const r = tokenWords(t); if (r.w) ws.push(...r.w); else ws.push({ lat: r.lat }); } if (ws.length) flat.push({ kind: 'ph', ws }); continue; }
    if (m[4] !== undefined) { const t = tokenWords(m[4]); if (t.w) { if (t.w.length) flat.push(t.w.length > 1 && m[4].match(/[־\-]/) ? { kind: 'ph', ws: t.w } : { kind: 'w', ws: t.w }); } else flat.push({ kind: 'lw', lat: t.lat }); }
  }
  if (phraseAll) { const ws = []; for (const u of flat) { if (u.lat) ws.push({ lat: u.lat }); else ws.push(...u.ws); } return { units: ws.length ? [{ ph: true, slots: ws.map(w => typeof w === 'string' ? { w } : { lat: w.lat }) }] : [], excl, near, latin }; }
  for (const u of flat) {
    if (u.kind === 'lw') units.push({ ph: false, slots: [{ lat: u.lat }] });
    else if (u.kind === 'w') for (const w of u.ws) units.push({ ph: false, slots: [{ w }] }); // hand-dictionary multiword -> separate AND words
    else units.push({ ph: true, slots: u.ws.map(w => typeof w === 'string' ? { w } : { lat: w.lat }) });
  }
  return { units: units.slice(0, 10), excl: excl.slice(0, 8), near, latin };
}

// ---- dictionary (fuzzy) + prior
const DICT = new Map();
async function dictShard(env, m, key) {
  const k = m.v + '/d/' + key; if (DICT.has(k)) return DICT.get(k);
  const l = (await locs(env, m, 'd'))[key]; let txt = '';
  if (l) { const o = await env.R2.get('search/' + m.v + '/d/p' + l[0] + '.bin', { range: { offset: l[1], length: l[2] } }); if (o) txt = new TextDecoder().decode(await o.arrayBuffer()); }
  DICT.set(k, txt); if (DICT.size > 40) DICT.delete(DICT.keys().next().value); return txt;
}
// [{sk, terms:[[term(hebrew), dfb, dfc]]}] for skeletons reachable within one edit of the first letters
async function dictLines(env, m, sk) {
  const txts = await Promise.all(skelKeys(sk).map(k => dictShard(env, m, k))); const seen = new Set(), out = [];
  for (const t of txts) for (const ln of t.split('\n')) { if (!ln || seen.has(ln)) continue; seen.add(ln); out.push(ln); }
  return out;
}
async function fuzzyTerms(env, m, word, layers, want = 6, variantOnly = false) {      // -> [{t, d, sameSk, df}] best first
  if (!m.dict) return []; const sk = skel(word); if (sk.length < 2) return [];
  const maxSk = sk.length >= 7 ? 2 : 1, maxD = word.length >= 6 ? 2 : 1, lines = await dictLines(env, m, sk), cands = [];
  for (const ln of lines) {
    const bar = ln.indexOf('|'), S = ln.slice(0, bar); if (Math.abs(S.length - sk.length) > maxSk) continue;
    const same = S === sk, ds = same ? 0 : lev(sk, S, maxSk); if (ds > maxSk) continue;
    for (const e of ln.slice(bar + 1).split(';')) {
      const [te, b, c] = e.split(','); const t = dec(te); if (t === word) continue;
      const df = (layers.includes('base') ? +b : 0) + (layers.includes('comm') ? +c : 0); if (!df) continue;
      const d = lev(word, t, same ? 3 : maxD); if (d > (same ? 3 : maxD)) continue;
      if (same && d > 2 && t.length < 5) continue;
      if (variantOnly && !(same && d <= 1)) continue;
      cands.push({ t, d, sameSk: same, ds, df, r: d * 10 + ds * 1.5 - Math.log10(df + 1) * 2 });
    }
  }
  cands.sort((a, b) => a.r - b.r); return cands.slice(0, want);
}
async function translitTerms(env, m, lat, layers, want = 3) {   // Latin word -> Hebrew terms via skeleton dictionary (length-closest, then df)
  if (!m.dict) return []; const { vars, exp } = latinSkeletons(lat), cands = new Map();
  for (const sk of vars) {
    const lines = await dictLines(env, m, sk);
    for (const ln of lines) { const bar = ln.indexOf('|'); if (ln.slice(0, bar) !== sk) continue; for (const e of ln.slice(bar + 1).split(';')) { const [te, b, c] = e.split(','); const df = (layers.includes('base') ? +b : 0) + (layers.includes('comm') ? +c : 0) + (+b + +c) * 0.05; if (df < 1) continue; const t = dec(te); const r = Math.abs(t.length - exp) - Math.log10(df + 1) * 0.35; if (!cands.has(t) || cands.get(t).r > r) cands.set(t, { t, r, df }); } }
  }
  return [...cands.values()].sort((a, b) => a.r - b.r).slice(0, want);
}
const PRIOR = new Map();
async function priorOf(env, m) {
  if (!m.prior) return null; if (!PRIOR.has(m.v)) PRIOR.set(m.v, env.R2.get('search/' + m.v + '/prior.bin').then(o => o ? o.arrayBuffer().then(b => new Uint8Array(b)) : null).catch(() => null));
  if (PRIOR.size > 2) PRIOR.delete(PRIOR.keys().next().value); return PRIOR.get(m.v);
}

// ---- matching helpers
const WORD = new Map();                 // word as written -> [searched form, is it the four-letter name]; the same words come back all the time
function wordOf(x) {
  let r = WORD.get(x);
  if (!r) { if (WORD.size > 30000) WORD.clear(); WORD.set(x, r = [canon(fold(x.replace(SHORT, U(0x5d0)))), FOUR.test(x)]); }
  return r;
}
function tokens(text) {
  const plain = strip(text), out = []; let m; TOKEN.lastIndex = 0;
  while ((m = TOKEN.exec(plain))) { const [w, four] = wordOf(m[0]); if (w) out.push({ w, four, a: m.index, b: m.index + m[0].length }); }
  return { plain, out };
}
// slot = {alts: Map(term -> fuzzy?1:0), wild?}; token matches by equality, or (pref, exact alt) by prefix-stripped forms
function slotHit(slot, tw, pref) {
  if (slot.wild) return 0;
  const f = slot.alts.get(tw); if (f !== undefined) return f;
  if (pref) { const ks = keysOf(tw); for (let i = 1; i < ks.length; i++) { const g = slot.alts.get(ks[i]); if (g === 0) return 0; } }
  return -1;
}
// analyse one text against the query units -> null | {plain, marks:[[a,b,fz]], first, score, fuzzy, matched, ...}
function analyze(text, spec, L, X) {
  const { plain, out } = tokens(text), units = spec.units, pref = spec.pref; const n = out.length; if (!n) return null;
  if (spec.excl.size) for (const t of out) if (spec.excl.has(t.w) || (pref && keysOf(t.w).some(k => spec.excl.has(k)))) return null;
  const occ = []; const matched = new Set(); let anyFz = false, fzRank = 99;
  for (const u of units) {
    const pos = [], sl = u.slots, k = sl.length;
    for (let i = 0; i + k <= n; i++) {
      let ok = true, fz = 0; const fzs = [];
      for (let j = 0; j < k; j++) { let h = slotHit(sl[j], out[i + j].w, pref); if (h < 0 && out[i + j].four) h = slotHit(sl[j], FOURW, pref); if (h < 0) { ok = false; break; } if (h) fz = 1; fzs.push(h); }
      if (ok) pos.push({ s: i, e: i + k - 1, fz, fzs });
    }
    if (!pos.length) return null; occ.push(pos);
  }
  // closest window containing one occurrence of every unit
  let best = null;
  if (units.length === 1) best = { lo: occ[0][0].s, hi: occ[0][0].e, pick: [occ[0][0]], ordered: true };
  else {
    const ev = []; occ.forEach((ps, ui) => ps.forEach(p => ev.push({ s: p.s, e: p.e, ui, p }))); ev.sort((a, b) => a.s - b.s || a.e - b.e);
    const cnt = new Array(units.length).fill(0), cur = new Array(units.length); let have = 0, l = 0;
    for (let r = 0; r < ev.length; r++) {
      const x = ev[r]; if (cnt[x.ui]++ === 0) have++; cur[x.ui] = x;
      while (cnt[ev[l].ui] > 1) { cnt[ev[l].ui]--; l++; }
      if (have === units.length) {
        let lo = Infinity, hi = -1; const pick = []; for (let ui = 0; ui < units.length; ui++) { const q = ev.slice(l, r + 1).filter(y => y.ui === ui).pop(); pick.push(q.p); lo = Math.min(lo, q.s); hi = Math.max(hi, q.e); }
        if (!best || hi - lo < best.hi - best.lo) best = { lo, hi, pick, ordered: pick.every((p, i) => !i || p.s > pick[i - 1].e) };
      }
    }
  }
  const marks = []; let tfs = [];
  occ.forEach((ps, ui) => { tfs.push(ps.length); for (const p of ps) { if (marks.length > 60) break; for (let i = p.s; i <= p.e; i++) { const tk = out[i], f = p.fzs[i - p.s]; marks.push([tk.a, tk.b, f ? 1 : 0]); if (f) { matched.add(tk.w); anyFz = true; fzRank = Math.min(fzRank, f - 1); } } } });
  marks.sort((a, b) => a[0] - b[0]);
  // BM25 over units
  const k1 = 1.2, b = 0.75, avg = L === 'base' ? X.avgdl : X.avgdl * 1.6, norm = 1 - b + b * n / avg; let sc = 0;
  units.forEach((u, ui) => {
    const tf = tfs[ui], p = best.pick[ui]; let idf = 0;       // idf of the words actually matched (a fuzzy alternative weighs by its own frequency)
    u.slots.forEach((sl, j) => { const c = sl['t' + L] && p && sl['t' + L].get(out[p.s + j]?.w); idf += c ? idfOf(X.N, c) : (u.idf[L] || 1) / u.slots.length; });
    sc += idf * (tf * (k1 + 1)) / (tf + k1 * norm);
  });
  const span = best.hi - best.lo + 1, ideal = units.reduce((a, u) => a + u.slots.length, 0);
  if (spec.near && units.length > 1 && span - (ideal - units.length) - 1 > spec.near) return null;   // near:N = first and last matched word at most N words apart
  let mult = 1;
  if (units.length > 1) { const prox = Math.min(1, ideal / span); mult *= 1 + 0.9 * prox * prox; if (best.ordered) mult *= 1.1; if (span === ideal && best.ordered) mult *= 1.5; }   // adjacent in query order = implicit phrase
  else if (units[0].ph) mult *= 1.4;
  const fpos = best.lo; mult *= 1 + 0.25 * Math.max(0, 1 - fpos / 10);          // hit in the first words
  if (L === 'base') mult *= 1.25 * (X.canon || 1);                                 // base text over commentary; canonical categories a bit above e.g. liturgy variants
  if (X.pop) mult *= 1 + 0.025 * X.pop;                                            // number of commentators on this segment
  if (anyFz) mult *= 0.55 / (1 + 0.3 * fzRank);
  return { plain, marks, first: out[best.lo].a, score: sc * mult, fuzzy: anyFz, matched: [...matched] };
}
const FIN2 = { 'כ': 'ך', 'מ': 'ם', 'נ': 'ן', 'פ': 'ף', 'צ': 'ץ' };
const disp = w => w.replace(/[כמנפצ]$/, c => FIN2[c]);         // folded word -> display form (final letter restored)
const escH = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
function snippet(mt, span = 110) {
  const { plain, marks } = mt; let a = Math.max(0, mt.first - span), b = Math.min(plain.length, mt.first + span * 2);
  if (a > 0) { const s = plain.indexOf(' ', a); if (s >= 0 && s < mt.first) a = s + 1; }
  if (b < plain.length) { const s = plain.lastIndexOf(' ', b); if (s > mt.first) b = s; }
  let out = a > 0 ? '… ' : '', p = a;
  for (const [x, y, fz] of marks) { if (y <= a || x >= b || x < p) continue; const xs = Math.max(x, a), ys = Math.min(y, b); out += escH(plain.slice(p, xs)) + (fz ? '<mark class="fz">' : '<mark>') + escH(plain.slice(xs, ys)) + '</mark>'; p = ys; }
  return out + escH(plain.slice(p, b)) + (b < plain.length ? ' …' : '');
}

// ---- section documents: packs/<book>/index.json (range reads) or sections/<cat>/<rest>/<sec>.json
const PIDX = new Map();
async function packIndex(env, book) {
  const c = PIDX.get(book); if (c && Date.now() - c.t < 300000) return c.idx;
  const o = await env.R2.get('packs/' + book + '/index.json'); const idx = o ? await o.json() : null;
  PIDX.set(book, { t: Date.now(), idx }); return idx;
}
async function sectionDoc(env, book, sec) {
  const idx = await packIndex(env, book), e = idx && idx.secs && idx.secs[sec];
  if (e) { const o = await env.R2.get('packs/' + book + '/' + idx.files[e[0]], { range: { offset: e[1], length: e[2] } }); if (o) return o.json(); }
  const o = await env.R2.get('sections/' + book.replace('-', '/') + '/' + sec + '.json'); return o ? o.json() : null;
}

// ---- cursors: union of alternative terms for one slot
function useek(u, t) { if (u.members.length === 1) return seek(u.members[0], t); let mn = Infinity; for (const c of u.members) { const v = seek(c, t); if (v < mn) mn = v; } return mn; }
async function openSlot(env, m, fam, famX, slot, pref, L) {   // -> {count, members} or null when no alternative exists
  const members = [];
  const ents = [...slot.alts].map(([t, fz]) => ({ t, fz }));
  const sh = await Promise.all(ents.map(e => shard(env, m, e.fz || !pref ? fam : famX, keyOf(e.t, (m.split[e.fz || !pref ? fam : famX] || [])))));
  const tc = slot['t' + L] = new Map();
  ents.forEach((e, i) => { const c = openTerm(sh[i], e.t); if (c) { members.push(c); tc.set(e.t, c.count); } });
  return members.length ? { count: members.reduce((a, c) => a + c.count, 0), members } : null;
}
function scanRange(curs, lo, hi, cap, mult, whoOk, out) {  // leap-frog intersection over [lo,hi); pushes values; returns true if the range is exhausted (not capped)
  curs = curs.slice().sort((a, b) => a.count - b.count); const lead = curs[0]; let v = lo, got = 0;
  for (;;) {
    const x = useek(lead, v); if (x >= hi) return true;
    let ok = true;
    for (let k = 1; k < curs.length; k++) { const y = useek(curs[k], x); if (y !== x) { v = y; ok = false; break; } }
    if (v === Infinity) return true;
    if (!ok) continue; v = x + 1;
    if (whoOk && !whoOk.has(x % mult)) continue;
    out.push(x); if (++got >= cap) return false;
  }
}
const idfOf = (N, n) => Math.log(1 + (N - n + 0.5) / (n + 0.5));

// ================= main =================
const CANON = { tanakh: 1.25, mishnah: 1.2, bavli: 1.15, yerushalmi: 1.05, midrash: 1.05, halakhah: 1.03, liturgy: 0.85 };
const MAX_SECS = 24, SCAN_FULL = 6000, SLICES = 16, SLICE_CAP = 200;
// words that the prints use for one another (censorship and shorthand); searched together as equals. Letters are in the index form (final letters folded)
const SAME = [['עכומ', 'גוי', 'נכרי', 'כותי'], ['עכומ', 'גוימ', 'נכרימ', 'כותימ'], ['הקבה', 'קבה'], ['אעפ', 'אפעלפי'], ['קש', 'קריאתשמע'], ['יוכ', 'יוהכ'], ['בהמ', 'ברכתהמזונ'], ['חוצלארצ', 'חול'], ['חבירו', 'חברו']];
const sameWords = w => { const o = new Set(); for (const g of SAME) if (g.includes(w)) g.forEach(x => o.add(x)); const p = /^([בלהומכש])(.{3,})$/.exec(w); if (!o.size && p) for (const g of SAME) if (g.includes(p[2])) g.forEach(x => o.add(p[1] + x)); o.delete(w); return [...o].slice(0, 6); };
export async function searchText(env, url) {
  const t0 = Date.now(), P = url.searchParams;
  const m = await manifest(env); if (!m) return null;
  const q = (P.get('q') || '').trim(), pref = P.get('pref') === '1';
  const limit = Math.min(30, Math.max(1, +P.get('limit') || 10));
  let layer = P.get('layer') || 'all'; if (!['base', 'comm', 'all'].includes(layer)) layer = 'all';
  const sort = P.get('sort') === 'reading' || /^[bc]:/.test(P.get('after') || '') ? 'reading' : 'relevance', fuzzyOn = P.get('fuzzy') !== '0';
  const bs = (P.get('book') || '').split(',').filter(Boolean), cs = (P.get('cat') || '').split(',').filter(Boolean);
  let ranges = null;
  if (bs.length || cs.length) {
    ranges = m.books.filter(b => bs.includes(b.id) || cs.some(c => b.id.startsWith(c + '-'))).map(b => [b.lo, b.hi]);
    ranges.sort((x, y) => x[0] - y[0]); const mg = [];
    for (const r of ranges) { if (mg.length && mg[mg.length - 1][1] === r[0]) mg[mg.length - 1][1] = r[1]; else mg.push([...r]); } ranges = mg;
    if (!ranges.length) return { text: [], more: false, meta: { note: 'no such book' } };
  }
  const whoSet = (P.get('who') || '').split(',').filter(Boolean).map(w => m.whoByName[w]?.id).filter(Boolean);
  if ((P.get('who') || '') && !whoSet.length) return { text: [], more: false, meta: { note: 'no such commentator' } };
  const parsed = parseQuery(q, P);
  if (!parsed.units.length) return { text: [], more: false, meta: { note: 'query too short' } };
  const layers = layer === 'all' ? ['base', 'comm'] : [layer];
  // kab=0: leave out kabbalah (the site's default); ignored when the reader asked for kabbalah or for one book
  if (P.get('kab') === '0' && !ranges) {
    ranges = m.books.filter(b => !b.id.startsWith('kabbalah-')).map(b => [b.lo, b.hi]).sort((x, y) => x[0] - y[0]); const mg = [];
    for (const r of ranges) { if (mg.length && mg[mg.length - 1][1] === r[0]) mg[mg.length - 1][1] = r[1]; else mg.push([...r]); } ranges = mg;
  }
  const ctx = { env, m, P, limit, pref, layers, ranges, whoSet, sort, after: P.get('after') || '', prior: await priorOf(env, m), secs: 0, cand: 0 };
  const exp = [];                                                      // expansions {from,to:[..]}
  // 1. build the query units (Latin words -> Hebrew terms)
  const translit = [];
  for (const u of parsed.units) for (const s of u.slots) {
    if (s.lat) { const hs = await translitTerms(env, m, s.lat, layers); s.alts = new Map(hs.map(h => [h.t, 0])); s.tr = s.lat; if (hs.length) translit.push(disp(hs[0].t)); }
    else { s.alts = new Map([[s.w, 0]]); if (!u.ph && fuzzyOn) for (const x of sameWords(s.w)) s.alts.set(x, 0); if (s.w.length < 2 || s.w.length > 24) s.noIdx = true; }
  }
  const spec = { units: parsed.units, excl: new Set(parsed.excl), near: parsed.near, pref };
  const out = { text: [], more: false, next: '' };
  let res = await runSpec(ctx, spec);
  let exact = res.hits.length, fuzzyUsed = false, suggest = [];
  // 2. misspelling tolerance: words with <=2 hits get dictionary expansions; exact results always rank first
  if (fuzzyOn && !ctx.after) {
    const cand = []; for (const u of spec.units) for (const s of u.slots) if (!s.noIdx && !s.wild) cand.push(s);
    const full = res.hits.length < limit;                                   // page not full: also add spelling variants of common words
    const probe = cand.filter(s => s.df <= (full ? 300 : (spec.units.length <= 2 ? 30000 : 50)));              // rare words may be typos even when the page is full
    const best = new Map(), lowSet = new Set();
    await Promise.all(probe.map(async s => {
      const base = s.alts.size ? [...s.alts.keys()][0] : ''; if (!base) return;
      const all = await fuzzyTerms(env, m, base, layers, 16, false); if (!all.length) return;
      // typo-like: <=2 hits, or the best 1-edit neighbour is >=40x more frequent than the word itself (and the word is rare)
      const c0 = all[0], typo = s.df <= 2 || (s.df <= 50 && c0.d <= 1 && c0.df >= 40 * Math.max(1, s.df));
      let cs = (typo ? all : all.filter(c => c.sameSk && c.d <= 1)); const top = cs.slice(0, spec.units.length > 1 ? 4 : 6);
      if (typo) for (const c of cs.slice(top.length)) if (c.sameSk && c.d <= 1 && top.length < 8 && top.filter(x => x.sameSk).length < 3) top.push(c);   // always keep a few same-skeleton spellings (ktiv/missing letter) even if rarer
      cs = top; if (!cs.length) return;
      if (!typo && !full && base.length < 4) return;                       // page already full: short words only get variants when they look like typos (avoids שמע -> שם noise)
      if (typo) lowSet.add(s); best.set(s, cs);
    }));
    if (best.size && (full || lowSet.size || spec.units.length <= 2)) {
      for (const [s, cs] of best) { cs.forEach((c, ci) => s.alts.set(c.t, 1 + ci)); exp.push({ from: disp([...s.alts.keys()][0]), to: cs.map(c => disp(c.t)), kind: lowSet.has(s) ? 'typo' : 'variant' }); }
      const r2 = await runSpec(ctx, spec); fuzzyUsed = true;
      const hk = h => h.work + '|' + h.sec + '|' + h.idx + '|' + h.kind + '|' + (h.who || ''), seen = new Set(res.hits.map(hk));
      const extra = r2.hits.filter(h => !seen.has(hk(h)) && h.fuzzy);
      let merged;
      const demote = spec.units.length > 1 && lowSet.size > 0;
      if (demote) {                                                          // multiword query with a rare word that has a far more frequent 1-edit neighbour: probably a typo -> exact hits demoted, fuzzy hits un-penalised, ranked together by score
        merged = res.hits.map(h => ({ ...h, score: Math.round(h.score * 50) / 100 })).concat(extra.map(h => ({ ...h, score: Math.round(h.score / 0.55 * 100) / 100 }))).sort((a, b) => b.score - a.score);
      } else if (!lowSet.size && extra.length) {                              // only spelling variants (ktiv male/chaser): same word, so rank together by score
        merged = res.hits.concat(extra.map(h => ({ ...h, score: Math.round(h.score / 0.55 * 100) / 100 }))).sort((a, b) => b.score - a.score);
      } else merged = res.hits.concat(extra.sort((a, b) => b.score - a.score));   // exact first, then fuzzy
      res = { hits: merged.slice(0, limit), more: r2.more, next: r2.next, cand: r2.cand };
      const sq = unitsToQuery(spec, parsed, best, lowSet);
      if (sq && lowSet.size && (exact < 3 || lowSet.size)) suggest.push({ q: sq, why: 'spelling: ' + [...best].filter(([s]) => lowSet.has(s)).map(([s, cs]) => disp([...s.alts.keys()][0]) + ' → ' + disp(cs[0].t)).join(', ') });
    }
  }
  // 3. phrase from memory with one wrong word: drop/wildcard one word
  let relaxed = false;
  if (fuzzyOn && res.hits.length === 0 && !ctx.after) {
    const flat = []; spec.units.forEach((u, ui) => u.slots.forEach((s, si) => { if (!s.noIdx) flat.push([ui, si]); }));
    const total = spec.units.reduce((a, u) => a + u.slots.length, 0);
    if (total >= 3) {
      const all = [];
      for (const [ui, si] of flat.slice(0, 8)) {
        const u2 = spec.units.map((u, i) => i !== ui ? u : (u.ph ? { ...u, slots: u.slots.map((s, j) => j === si ? { wild: true, alts: new Map(), df: 0 } : s) } : null)).filter(Boolean);
        if (!u2.length) continue;
        const r3 = await runSpec(ctx, { ...spec, units: u2 }); const miss = spec.units[ui].slots[si]; const mw = miss.w || [...miss.alts.keys()][0];
        for (const h of r3.hits) all.push({ ...h, relaxed: true, missing: mw });
        if (all.length >= limit) break;
      }
      if (all.length) { relaxed = true; all.sort((a, b) => b.score - a.score); res = { hits: all.slice(0, limit), more: false, next: '', cand: res.cand }; }
    }
  }
  // 4. question of 3-7 words with a thin result page: also look for paragraphs that hold all words but one, and rank everything together by closeness.
  //    (all words somewhere in one long paragraph is often a worse answer than most of them side by side)
  if (fuzzyOn && !relaxed && !ctx.after && res.hits.length < limit && !parsed.near) {
    const singles = spec.units.map((u, i) => i).filter(i => !spec.units[i].ph && !spec.units[i].slots[0].noIdx);
    if (singles.length >= 3 && spec.units.length <= 7) {
      const hk = h => h.work + '|' + h.sec + '|' + h.idx + '|' + h.kind + '|' + (h.who || ''), seen = new Set(res.hits.map(hk)), all = [];
      const order = singles.slice().sort((a, b) => spec.units[a].slots[0].df - spec.units[b].slots[0].df).slice(0, 2);   // leave out one of the rarest words: they are what makes the page thin
      for (const ui of order) {
        const miss = spec.units[ui].slots[0], r3 = await runSpec(ctx, { ...spec, units: spec.units.filter((_, i) => i !== ui) }), mw = miss.w || [...miss.alts.keys()][0];
        for (const h of r3.hits) if (!seen.has(hk(h))) { seen.add(hk(h)); all.push({ ...h, relaxed: true, missing: mw, score: Math.round(h.score * 45) / 100 }); }
      }
      if (all.length) res = { ...res, hits: res.hits.concat(all).sort((a, b) => b.score - a.score).slice(0, limit) };
    }
  }
  if (parsed.latin.length) { const hq = unitsToQuery(spec, parsed, new Map(), new Set()); if (hq) suggest.unshift({ q: hq, why: 'transliteration' }); if (hq) translit.splice(0, translit.length, hq); }
  return { text: res.hits, more: res.more, next: res.next || '', ...(suggest.length ? { suggest } : {}), meta: { v: m.v, ms: Date.now() - t0, cand: ctx.cand + 0, secs: (ctx.secsAll || 0) + ctx.secs, words: spec.units.reduce((a, u) => a + u.slots.length, 0), sort, ...(translit.length ? { translit: translit.join(' ') } : {}), ...(exp.length ? { expanded: exp } : {}), fuzzyUsed, ...(relaxed ? { relaxed: true } : {}) } };
}
function unitsToQuery(spec, parsed, best, lowSet) {
  const w = s => { const b = lowSet.has(s) && best.get(s); return disp(b ? b[0].t : (s.w || [...s.alts.keys()][0] || '')); };
  const parts = spec.units.map(u => u.ph && u.slots.length > 1 ? '"' + u.slots.map(w).join(' ') + '"' : u.slots.map(w).join(' ')).filter(Boolean);
  for (const x of parsed.excl) parts.push('-' + x); if (parsed.near) parts.push('near:' + parsed.near);
  return parts.join(' ');
}

// open cursors for every slot of every unit for layer L; returns null if some slot has no postings
async function openLayer(ctx, spec, L) {
  const { env, m, pref } = ctx, comm = L === 'comm'; const fam = (comm ? 'c' : 'b'), famX = fam + 'x', N = comm ? (m.ncomm || m.segments * 3) : m.segments;
  const curs = []; let dead = false;
  for (const u of spec.units) {
    let idf = 0;
    for (const s of u.slots) {
      if (s.wild) { idf += 0.2; continue; } if (s.noIdx) { idf += 0.4; continue; }
      const c = s.alts.size ? await openSlot(env, m, fam, famX, s, pref, L) : null;
      s['c' + L] = c ? c.count : 0; if (!c) { dead = true; idf += idfOf(N, 0); continue; }
      idf += idfOf(N, c.count); curs.push(c);
    }
    (u.idf = u.idf || {})[L] = idf;
  }
  return dead || !curs.length ? null : curs;
}
function scanSeq(curs, rs, from, cap, mult, whoOk) {    // sequential scan in gid order; -> {vals, done}
  const vals = []; let ri = 0;
  for (; ri < rs.length; ri++) {
    const [lo, hi] = rs[ri]; if (from + 1 >= hi) continue;
    const before = vals.length; const done = scanRange(curs, Math.max(lo, from + 1), hi, cap - vals.length, mult, whoOk, vals);
    if (!done) return { vals, done: false };
  }
  return { vals, done: true };
}
async function runSpec(ctx, spec) {
  ctx.secsAll = (ctx.secsAll || 0) + (ctx.secs || 0); ctx.secs = 0;      // each pass has its own section-fetch budget
  const { env, m, limit, layers, whoSet, sort } = ctx; const t = layers.slice(); const total = m.segments;
  for (const u of spec.units) for (const s of u.slots) { s.df = 0; }
  // slot df for fuzzy decisions = postings across considered layers
  const lc = {}; for (const L of t) lc[L] = await openLayer(ctx, spec, L);
  for (const u of spec.units) for (const s of u.slots) s.df = (t.includes('base') ? (s.cbase || 0) : 0) + (t.includes('comm') ? (s.ccomm || 0) : 0);
  // fixed (already Hebrew-hand / translit) slots are not fuzzed again
  const info = L => ({ mult: L === 'comm' ? m.cm : 1 });
  const rs0 = L => { const mu = info(L).mult; return (ctx.ranges || [[0, total]]).map(([lo, hi]) => [lo * mu, hi * mu]); };
  const whoOk = L => (L === 'comm' && whoSet.length) ? new Set(whoSet) : null;
  const hits = []; let more = false, next = '';
  if (sort === 'reading') {
    const a = ctx.after, aKind = a.startsWith('c:') ? 'comm' : 'base', aVal = +a.slice(2) || 0; const order = t.filter(L => !a || (aKind === 'comm' ? L === 'comm' : true));
    for (const L of order) {
      const curs = lc[L]; if (!curs) continue; const mu = info(L).mult, pre = L === 'comm' ? 'c:' : 'b:'; let from = a && L === aKind ? aVal : -1;
      for (;;) {
        const want = limit - hits.length, cap = Math.max(want * 2, 8);
        const { vals, done } = scanSeq(curs, rs0(L), from, cap, mu, whoOk(L)); ctx.cand += vals.length;
        const got = await verify(ctx, spec, vals.map(v => ({ L, val: v }))); let extra = false;
        for (const h of got) { if (hits.length < limit) hits.push(h); else { extra = true; break; } }
        if (extra || (hits.length >= limit && !done)) { more = true; next = pre + hits[hits.length - 1].val; break; }
        if (vals.length) from = vals[vals.length - 1];
        if (done) break;
        if (ctx.secs >= MAX_SECS) { more = true; next = pre + from; break; }
      }
      if (more) break;
    }
    hits.forEach(h => { delete h.val; });
    return { hits, more, next, cand: ctx.cand };
  }
  // relevance: gather a candidate pool per layer, order it by a cheap prior (length norm, #commentators), verify in batches against the text, rank by BM25+proximity+boosts
  const pool = [];
  for (const L of t) {
    const curs = lc[L]; if (!curs) continue; const mu = info(L).mult, rs = rs0(L), cnt = Math.min(...curs.map(c => c.count));
    let vals = [];
    if (cnt <= SCAN_FULL) vals = scanSeq(curs, rs, -1, SCAN_FULL, mu, whoOk(L)).vals;
    else {                                                     // very common words: sample SLICES evenly spaced windows over the corpus
      const len = rs.reduce((a, r) => a + r[1] - r[0], 0), step = len / SLICES;
      for (let k = 0; k < SLICES; k++) { let off = Math.floor(k * step), ri = 0; while (ri < rs.length - 1 && off >= rs[ri][1] - rs[ri][0]) { off -= rs[ri][1] - rs[ri][0]; ri++; } const lo = rs[ri][0] + off; scanRange(curs, lo, Math.min(rs[ri][1], lo + Math.max(step, 1)), SLICE_CAP, mu, whoOk(L), vals); }
    }
    ctx.cand += vals.length;
    for (const v of vals) { const gid = L === 'comm' ? Math.floor(v / mu) : v, pr = ctx.prior ? ctx.prior[gid] : 0; const lq = pr & 15, pop = pr >> 4; pool.push({ L, val: v, pre: (L === 'base' ? 1.25 : 0.5) * (2.2 / (1.2 * (0.25 + 0.75 * Math.pow(2, lq / 1.6) / (m.avgdl || 20)) + 1)) * (1 + 0.025 * pop) }); }
  }
  pool.sort((a, b) => b.pre - a.pre || a.val - b.val);
  let k = ctx.after.startsWith('r:') ? +ctx.after.slice(2) || 0 : 0; const seen = new Set();
  while (k < pool.length && hits.length < limit && ctx.secs < MAX_SECS) {
    const batch = pool.slice(k, k + Math.max(limit + 2, 8)); k += batch.length;
    for (const h of await verify(ctx, spec, batch)) hits.push(h);
  }
  hits.sort((a, b) => b.score - a.score);
  { const seenT = new Map(); for (const h of hits) { const key = h.he.replace(/<[^>]*>/g, '').slice(0, 60); const c = seenT.get(key) || 0; seenT.set(key, c + 1); if (c) h.score = Math.round(h.score * Math.pow(0.6, c) * 100) / 100; } hits.sort((a, b) => b.score - a.score); }   // identical texts (parallel siddurim) count less
  more = k < pool.length; next = more ? 'r:' + k : '';
  hits.forEach(h => { delete h.val; });
  return { hits: hits.slice(0, Math.max(limit, 1)), more, next, cand: ctx.cand };
}
// verify candidates against the real section text; returns hits (with score, fuzzy, matched)
async function verify(ctx, spec, items) {
  const { env, m } = ctx; const docs = new Map(); let n = 0;
  const infos = items.map(it => { const gid = it.L === 'comm' ? Math.floor(it.val / m.cm) : it.val; return { ...it, loc: locate(m, gid), gid, cid: it.L === 'comm' ? it.val % m.cm : 0 }; });
  for (const i of infos) { const key = i.loc.book + '\0' + i.loc.sec; if (!docs.has(key)) { docs.set(key, sectionDoc(env, i.loc.book, i.loc.sec).catch(() => null)); n++; } }
  ctx.secs += n; const res = [];
  for (const i of infos) {
    const doc = await docs.get(i.loc.book + '\0' + i.loc.sec); if (!doc) continue;
    const pop = ctx.prior ? ctx.prior[i.gid] >> 4 : 0, X = { avgdl: m.avgdl || 20, N: i.L === 'comm' ? (m.ncomm || m.segments * 3) : m.segments, pop, canon: CANON[i.loc.book.split('-')[0]] };
    const mk = (mt, extra) => { const h = { val: i.val, work: i.loc.book, sec: i.loc.sec, idx: i.loc.idx, kind: i.L === 'comm' ? 'comm' : 'base', ...extra, he: snippet(mt), score: Math.round(mt.score * (i.loc.book.includes('-dicta-') ? 78 : 100)) / 100, _fz: mt.fuzzy }; if (mt.fuzzy) { h.fuzzy = true; h.matched = mt.matched.map(disp); } return h; };
    if (i.L === 'base') { const txt = doc.text.segments[i.loc.idx - 1]; const mt = txt && analyze(txt, spec, 'base', X); if (mt) res.push(mk(mt, {})); }
    else {
      const w = m.whoById[i.cid]; if (!w) continue; let bestMt = null;
      for (const cm of doc.commentary || []) { if (cm.who !== w.name) continue; for (const t of cm.seg[String(i.loc.idx)] || []) { const mt = analyze(t, spec, 'comm', X); if (mt && (!bestMt || mt.score > bestMt.score)) bestMt = mt; } }
      if (bestMt) res.push(mk(bestMt, { who: w.name }));
    }
  }
  return res;
}
