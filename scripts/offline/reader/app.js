'use strict';
/* Reader of the Torah World library without internet. Everything is loaded with script tags from this folder; nothing goes to the network. */
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const h = html => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild; };
const mem = {}; // some browsers do not let a page opened from a folder remember things: then it lasts until the page is closed
const get = (k, d) => { try { const v = localStorage.getItem('two.' + k); if (v != null) return JSON.parse(v); } catch (e) { } return k in mem ? mem[k] : d; };
const set = (k, v) => { mem[k] = v; try { localStorage.setItem('two.' + k, JSON.stringify(v)); } catch (e) { } };
let lang = get('lang', 'he'), S = null, run = 0;
const L = (en, he) => lang === 'he' ? he : en;
function toast(m) { const t = $('#toast'); t.textContent = m; t.hidden = false; clearTimeout(toast.t); toast.t = setTimeout(() => t.hidden = true, 3500); }
const G1 = ['', 'א', 'ב', 'ג', 'ד', 'ה', 'ו', 'ז', 'ח', 'ט'], G2 = ['', 'י', 'כ', 'ל', 'מ', 'נ', 'ס', 'ע', 'פ', 'צ'];
function gem(n) { let s = ''; while (n >= 400) { s += 'ת'; n -= 400; } if (n >= 100) { s += ['', 'ק', 'ר', 'ש'][Math.floor(n / 100)]; n %= 100; } if (n === 15) return s + 'טו'; if (n === 16) return s + 'טז'; return s + G2[Math.floor(n / 10)] + G1[n % 10]; }
const hnorm = s => s.replace(/<[^>]+>/g, ' ').replace(/[\u0591-\u05bd\u05bf-\u05c7]/g, '').replace(/\u05be/g, ' ').replace(/[׳״'"“”‘’.,;:!?()\[\]{}–—-]/g, ' ').replace(/\s+/g, ' ').trim();
const stripPre = w => w.replace(/^[ובהלכמש]{1,2}(?=.{3,})/, '');
// words typed with a holy Name written out find the changed spelling that the library uses
const snorm = s => hnorm(s.replace(/<(?!br)[^>]*>/g, '').replace(/([א-ת][\u0591-\u05c7]*)["״”׳'’]+(?=[א-ת])/g, '$1'));
const nameForm = q => q.replace(/(^| )([ובהלכמש]{0,3})\u05d9\u05d4\u05d5\u05d4(?= |$)/g, '$1$2ד').replace(/(^| )([ובהלכמש]{0,3})\u05d0\u05dc\u05d4(?=\u05d9)/g, '$1$2אלק').replace(/(^| )([ובהלכמש]{0,3})\u05d0\u05dc\u05d5\u05d4/g, '$1$2אלוק');

// ---------- shelf
const WORKS = {};
for (const [id, he, en, cat, path, order, type, n, first, author, eng] of TWC) WORKS[id] = { id, he, en, cat, path, order, type, n, first, author, eng, key: ' ' + hnorm(he + ' ' + author).toLowerCase() + ' ' + en.toLowerCase().replace(/[^a-z0-9]+/g, ' ') + ' ' };
const CATS = []; for (const b of TWC) if (!CATS.includes(b[3])) CATS.push(b[3]);
const CATHE = { Responsa: 'שאלות ותשובות', 'Jewish Thought': 'מחשבה', 'Second Temple': 'בית שני' };
const catName = c => { const p = (TWN.cat[c] || '').split(' · '); return L(p[0] || c, p[1] || CATHE[c] || c); };
const LIB = () => Object.entries(WORKS);
const bname = w => L(w.en, (w.type === 'd' ? 'גמרא ' : '') + w.he);
const whoName = w => L(w, TWN.who[w] || w);

// ---------- loading: data/<shelf>/<sefer>.m.js (list of chapters, sources), .t<n>.js (text), .c<n>.js (mefarshim); english/<shelf>/<sefer>.e<n>.js
const wait = {}, META = {}, CH = new Map();
function script(src) { return new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = () => { s.remove(); ok(); }; s.onerror = () => { s.remove(); no(new Error(src)); }; document.head.append(s); }); }
const TWM = (id, m) => { META[id] = m; const w = WORKS[id]; w.secs = m.secs; w.secLabels = m.lab; w.pos = new Map(m.secs.map((s, i) => [s, i])); };
const TWD = (id, k, d) => { wait[id + k] = d; };
let SRC = null; const TWS = l => { SRC = new Map(l); };
const dir = id => id.split('-')[0] + '/' + id;
async function meta(id) { if (!META[id]) { await script('data/' + dir(id) + '.m.js'); if (!META[id]) throw new Error(id); } return META[id]; }
async function unpack(b64) {
  const s = atob(b64), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i);
  if (window.DecompressionStream && !window.TW_PLAIN) try { return JSON.parse(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text()); } catch (e) { }
  return JSON.parse(new TextDecoder().decode(INFLATE(u)));
}
async function chunk(id, k, keep) {
  const key = id + k; if (CH.has(key)) { const v = CH.get(key); CH.delete(key); CH.set(key, v); return v; }
  const p = (async () => { await script((k[0] === 'e' ? 'english/' : 'data/') + dir(id) + '.' + k + '.js'); const d = wait[key]; delete wait[key]; if (!d) throw new Error(key); return unpack(d); })();
  if (keep !== false) { CH.set(key, p); if (CH.size > 14) CH.delete(CH.keys().next().value); p.catch(() => CH.delete(key)); }
  return p;
}
async function part(id, k, sec) { // the file that holds this chapter: the bounds say how many chapters came before the end of each file
  const m = await meta(id), i = WORKS[id].pos.get(sec), b = m[k + 'b']; if (i == null || !b.length) return null;
  const n = b.findIndex(e => i < e); if (n < 0) return null; const d = await chunk(id, k + n); return d[sec] || null;
}
async function section(id, sec) {
  const [t, c] = await Promise.all([part(id, 't', sec), part(id, 'c', sec)]); if (!t) return null;
  const m = META[id], comments = []; for (const w in c || {}) c[w].forEach(([idx, he], n) => comments.push({ idx, who: w, n: n + 1, he }));
  const src = w => { const x = m.src.find(y => y[0] === w); return x ? { who: w, version: x[1], license: x[2], source: x[3] } : null; };
  return { segments: t.s.map((he, i) => ({ idx: i + 1, he })).filter(x => x.he), at: t.at, comments, sources: { text: src('') || {}, commentary: Object.keys(c || {}).map(src).filter(Boolean) } };
}
// companions.js (the site's own file, unchanged) asks for chapters with fetch: answered from this folder, never from a network
window.fetch = async u => {
  const q = new URLSearchParams(String(u).split('?')[1] || ''), id = q.get('work'), sec = q.get('sec'); let j = null;
  if (String(u).startsWith('/api/section') && WORKS[id]) j = await section(id, sec).catch(() => null);
  if (String(u).startsWith('/api/tie') && WORKS[id] && META[id] && META[id].tie) { const T = META[id].tie, l = T.secs[sec] || []; j = { list: l.map(x => [T.books[x[0]], ...x.slice(1)]) }; }
  return { ok: !!j, json: async () => j };
};
async function companions(id, sec, data) {
  for (const k in WORKS) if (!WORKS[k].secs) WORKS[k].secs = [];
  const mt = /^halakhah-mishneh-torah-(.+)$/.exec(id), want = LIB().map(x => x[0]).filter(k => mt ? k.endsWith('-on-mishneh-torah-' + mt[1]) : /^halakhah-(tur|shulchan-arukh)-/.test(id) ? /^halakhah-(beit-yosef|bach|darkhei-moshe|drisha|prisha|magen-avraham|mishnah-berurah|beit-shmuel|chelkat-mechokek|machatzit-hashekel.*|.*-on-shulchan-arukh-.*)$/.test(k) : id === 'midrash-bereshit-rabbah' && /etz-yosef/.test(k));
  await Promise.all(want.map(k => meta(k).catch(() => null))); await COMPANIONS.add(id, sec, data);
}

// ---------- names of chapters
const dafHe = s => 'דף ' + gem(parseInt(s, 10)) + (s.endsWith('a') ? ' ע״א' : ' ע״ב');
function label(id, s, he) {
  const w = WORKS[id], m = META[id]; if (he == null) he = lang === 'he'; if (w.type === 'd') return he ? dafHe(s) : 'Daf ' + s;
  const r = m && m.lab[s] != null ? m.lab[s] : s; if (he && /^introduction$/i.test(r)) return 'הקדמה'; if (/[A-Za-z\u0590-\u05ff]/.test(r)) return r;
  return he ? ((m && m.word) || 'פרק') + ' ' + (/^\d+$/.test(r) ? gem(+r) : r) : ((m && m.wordEn) || 'Chapter') + ' ' + r;
}
const href = (id, s, i) => `#/read/${id}/${encodeURIComponent(s)}${i ? '/' + i : ''}`;

// ---------- top line
function topbar() {
  document.documentElement.lang = lang; document.documentElement.dir = lang === 'he' ? 'rtl' : 'ltr'; document.documentElement.dataset.theme = get('theme', window.matchMedia && matchMedia('(prefers-color-scheme:dark)').matches ? 'dark' : 'light');
  document.documentElement.style.setProperty('--fs', get('fs', 21) + 'px');
  const dark = document.documentElement.dataset.theme === 'dark';
  $('#top').innerHTML = `<a class="brand" href="#/"><img class="logo" src="app/logo.svg" alt="" width="30" height="30"><span>עולם התורה</span> <small>Torah World</small></a>
    <nav><a href="#/">${L('Library', 'ספרים')}</a><a href="#/find">${L('Search', 'חיפוש')}</a><a href="#/authors">${L('Authors', 'מחברים')}</a><a href="#/copy">${L('Copy this on', 'להעתיק הלאה')}</a><a href="#/sources">${L('Sources', 'מקורות')}</a></nav>
    <div class="right"><button class="ghost" data-fs="-2" aria-label="${L('Smaller letters', 'אותיות קטנות יותר')}">${L('A−', 'א−')}</button><button class="ghost" data-fs="2" aria-label="${L('Bigger letters', 'אותיות גדולות יותר')}">${L('A+', 'א+')}</button><button class="ghost" id="th">${dark ? L('Light', 'בהיר') : L('Dark', 'כהה')}</button><button class="ghost" id="lg" lang="${L('he', 'en')}">${L('עברית', 'English')}</button></div>`;
  $$('[data-fs]').forEach(b => b.onclick = () => { const n = Math.min(44, Math.max(13, get('fs', 21) + +b.dataset.fs)); set('fs', n); document.documentElement.style.setProperty('--fs', n + 'px'); if (S && S.redraw) { S.wide = -99; S.redraw(); } });
  $('#th').onclick = () => { set('theme', document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'); topbar(); };
  $('#lg').onclick = () => { lang = lang === 'he' ? 'en' : 'he'; set('lang', lang); topbar(); route(); };
}
const show = html => { const m = $('#main'); m.innerHTML = html; return m; };
const title = t => { document.title = (t ? t + ' · ' : '') + 'Torah World'; };

// ---------- shelf page
function tree(cat) {
  const root = { k: new Map(), b: [] };
  for (const [id, w] of LIB()) if (w.cat === cat) { let n = root; for (const [en, he] of w.path) { if (!n.k.has(en)) n.k.set(en, { en, he, k: new Map(), b: [] }); n = n.k.get(en); } n.b.push(id); }
  return root;
}
const count = n => n.b.length + [...n.k.values()].reduce((a, x) => a + count(x), 0);
const books = l => `<div class="bk">${l.map(id => `<a href="#/book/${id}">${esc(L(WORKS[id].en, WORKS[id].he))}</a>`).join('')}</div>`;
const node = (n, one) => (n.b.length ? books(n.b) : '') + [...n.k.values()].map(x => `<details class="sh" ${one && n.k.size === 1 ? 'open' : ''}><summary>${esc(L(x.en, x.he || x.en))} <span class="mut">${count(x)}</span></summary>${node(x)}</details>`).join('');
// Names as people write them: abbreviations, with or without yud and vav, Ashkenazi or Sephardi spelling in English
const flat = s => s.replace(/<[^>]+>/g, ' ').replace(/[\u0591-\u05bd\u05bf-\u05c7]/g, '').replace(/\u05be/g, ' ').replace(/(?<=[א-תa-z])['"׳״’”“](?=[א-תa-z ]|$)/gi, '').replace(/[^א-תa-z0-9:.]+/gi, ' ').trim().toLowerCase();
const bone = w => /[א-ת]/.test(w) ? w[0] + w.slice(1).replace(/[וי]/g, '') : w.replace(/tz|ts/g, 'z').replace(/sh/g, '6').replace(/ch|kh/g, 'x').replace(/c/g, 'k').replace(/ph/g, 'f').replace(/th|s/g, 't').replace(/w/g, 'v').replace(/h$/, '').replace(/(.)\1+/g, '$1').replace(/(?!^)[aeiouy]/g, '').replace(/(.)\1+/g, '$1');
const ABBR = { משנב: 'משנה ברורה', מב: 'משנה ברורה', שוע: 'שולחן ערוך', אוח: 'אורח חיים', יוד: 'יורה דעה', יד: 0, אהע: 'אבן העזר', אבהע: 'אבן העזר', אהעז: 'אבן העזר', חומ: 'חושן משפט', רמבם: 'משנה תורה', בק: 'בבא קמא', במ: 'בבא מציעא', בב: 'בבא בתרא', רה: 'ראש השנה', עז: 'עבודה זרה', מק: 'מועד קטן', בי: 'בית יוסף', בש: 'בית שמואל', ביש: 'בית שמואל', מא: 'מגן אברהם', קשוע: 'קיצור שולחן ערוך', קצשוע: 'קיצור שולחן ערוך', קיצושוע: 'קיצור שולחן ערוך', rambam: 'mishneh torah', sa: 'shulchan arukh' };
const SURE = ['משנב', 'שוע', 'אוח', 'רמבם', 'חומ', 'אהע', 'אבהע', 'קצשוע', 'rambam'];
const ALSO = { 'halakhah-siftei-kohen-on-shulchan-arukh-yoreh-de-ah': 'שך', 'halakhah-siftei-kohen-on-shulchan-arukh-choshen-mishpat': 'שך', 'mishnah-pirkei-avot': 'פרקי אבות', 'tanakh-genesis': 'bereishis bereshit', 'tanakh-exodus': 'shemos shemot', 'tanakh-leviticus': 'vayikra', 'tanakh-numbers': 'bamidbar', 'tanakh-deuteronomy': 'devarim', 'tanakh-joshua': 'yehoshua', 'tanakh-judges': 'shoftim', 'tanakh-i-samuel': 'shmuel', 'tanakh-ii-samuel': 'shmuel', 'tanakh-i-kings': 'melachim', 'tanakh-ii-kings': 'melachim', 'tanakh-isaiah': 'yeshayahu', 'tanakh-jeremiah': 'yirmiyahu', 'tanakh-ezekiel': 'yechezkel', 'tanakh-psalms': 'tehillim', 'tanakh-proverbs': 'mishlei', 'tanakh-job': 'iyov', 'tanakh-song-of-songs': 'shir hashirim', 'tanakh-ruth': 'rus', 'tanakh-lamentations': 'eichah', 'tanakh-ecclesiastes': 'koheles', 'halakhah-mishneh-torah-sabbath': 'hilchos shabbos', 'halakhah-mishneh-torah-repentance': 'hilchos teshuvah', 'jewishthought-duties-of-the-heart': 'chovos halevavos' };
const KIND = { גמרא: 'd', מסכת: 'd', בבלי: 'd', תלמוד: 'd', gemara: 'd', maseches: 'd', masechet: 'd', talmud: 'd', משנה: 'mishnah-', משניות: 'mishnah-', mishnah: 'mishnah-', mishna: 'mishnah-', ירושלמי: 'yerushalmi-', yerushalmi: 'yerushalmi-', תוספתא: 'tosefta-', רמבם: 'halakhah-mishneh-torah-', rambam: 'halakhah-mishneh-torah-' };
for (const [id, w] of LIB()) { w.t = [flat(w.he), flat(w.en), flat(ALSO[id] || '')]; w.k = [...new Set((w.t.join(' ') + ' ' + flat(w.author)).split(' ').filter(Boolean))]; w.b = w.k.map(bone); w.main = /^(c|d)$/.test(w.type) || /^(mishnah|yerushalmi|tosefta)-[a-z-]+$/.test(id) && !/Mefarshim|Commentar/.test(JSON.stringify(w.path)) || /^halakhah-(mishneh-torah|tur|shulchan-arukh)-/.test(id); }
function terms(q) { // words of the question, with abbreviations written out
  const abbr = new Set((q.match(/[א-ת]+["״”׳']+[א-ת]/g) || []).map(x => flat(x))), out = [];
  for (const w of flat(q.slice(0, 90)).split(' ')) { if (!w) continue; const f = ABBR[w]; out.push(...(f && (abbr.has(w) || SURE.includes(w)) ? f.split(' ') : [w])); }
  return out;
}
function match(q) {
  let ws = Array.isArray(q) ? q : terms(q), kind = null; if (!ws.length) return [];
  const raw = ws, run = list => { const out = [], n = list.join(' '), nb = list.map(bone).join(' ');
    for (const [id, w] of LIB()) {
      if (kind && !(kind === 'd' ? w.type === 'd' : id.startsWith(kind))) continue; let sc = 0;
      for (const [i, x] of list.entries()) { const y = nb.split(' ')[i], j = w.k.indexOf(x); if (j >= 0) continue; if (w.k.some(z => z.startsWith(x))) sc += x.length < 2 ? 3 : 1; else if (y.length > 1 && w.b.includes(y)) sc += .5; else if (x.length > 2 && w.k.some(z => z.includes(x))) sc += 2.5; else { sc = -1; break; } }
      if (sc < 0) continue; const own = w.t.filter(Boolean).map(z => z.replace(/^(תלמוד ירושלמי|תוספתא|משנה תורה הלכות|משנה תורה|משנה) (?=.)/, '')); if (!own.includes(n) && !w.t.includes(n) && !own.some(z => z.split(' ').map(bone).join(' ') === nb)) sc += 1 + Math.min(...w.t.filter(Boolean).map(z => Math.abs(z.length - n.length))) / 20;
      out.push([sc + (w.main ? 0 : 1.6) + (w.type === 'm' ? .3 : 0) + (/^(tanakh|bavli)/.test(id) ? 0 : .1) - (/^halakhah-shulchan-arukh-(yoreh-de-ah|even-haezer|choshen-mishpat)$/.test(id) ? 1.5 : id === 'halakhah-shulchan-arukh-orach-chayim' ? 1.6 : /^halakhah-tur-/.test(id) ? .7 : 0), w.order, id]); }
    return out.sort((a, b) => a[0] - b[0] || a[1] - b[1]).map(x => x[2]); };
  if (KIND[raw[0]] && raw.length > 1) { kind = KIND[raw[0]]; const r = run(raw.slice(1).filter(x => !/^(ברורה|תורה|מסכת)$/.test(x))); if (r.length && !(raw[0] === 'משנה' && /^(ברורה|תורה)$/.test(raw[1]))) return r; kind = null; }
  return run(ws);
}
const GV = {}; [...'אבגדהוזחטיכלמנסעפצקרשת'].forEach((c, i) => GV[c] = i < 9 ? i + 1 : i < 18 ? (i - 8) * 10 : (i - 17) * 100);
const val = w => { if (/^\d+$/.test(w)) return +w; if (!/^[א-ת]+$/.test(w)) return 0; const v = [...w].reduce((a, c) => a + (GV[c] || 1e6), 0); return v < 1000 && [...gem(v)].sort().join('') === [...w].sort().join('') ? v : 0; };
async function place(q) { // sefer + daf, chapter, siman, halakhah or pasuk
  let s = ' ' + q.slice(0, 90).replace(/ע["״”']+([אב])(?![א-ת])/g, ' $1 ').replace(/עמוד ([אב])(?![א-ת])/g, ' $1 ').replace(/([א-ת]|\d):\s*$/, '$1 ב').replace(/([א-ת]|\d)\.\s*$/, '$1 א').replace(/(\d+)\s*([ab])(?![a-z])/gi, '$1 $2').replace(/(\d)[:.,](\d)/g, '$1 $2').replace(/([א-ת]),? /g, '$1 ');
  let t = terms(s); const first = t.shift(); if (!first) return []; t = [first, ...t.filter(x => !/^(דף|פרק|סימן|סעיף|פסוק|הלכה|daf|chapter|perek|siman|pasuk|verse|halacha)$/.test(x))];
  if (LIB().some(([, w]) => w.t.includes(t.join(' ')))) return []; // the whole line is the name of a sefer
  const num = x => val(x) || ({ a: 1, b: 2 })[x] || 0;
  const head = t.slice(0, -1), ex = head.length > 1 && match(head)[0], one = ex && WORKS[ex].t.includes(head.join(' ')); // a name that itself ends with a number letter: first or second Shmuel
  for (const k of one ? [1] : [2, 1]) {
    if (t.length <= k) continue; const tail = t.slice(-k).map(num); if (tail.some(x => !x)) continue; const daf = /ע["״”']+[אב]|עמוד [אב]|דף |[א-ת\d][:.]\s*$|\d\s*[ab]\s*$|daf /i.test(q) && !/\d:\d/.test(q), l0 = match(t.slice(0, -k)), l1 = daf ? l0.filter(x => WORKS[x].type === 'd') : [], l = (l1.length ? l1 : l0).slice(0, 5), out = [];
    for (const id of l) {
      const w = WORKS[id], [a, b] = tail;
      if (w.type === 'd') { if (b > 2) continue; const sec = a + (b === 2 ? 'b' : 'a'), i = (a - parseInt(w.first, 10)) * 2 + (b === 2 ? 1 : 0) - (w.first.endsWith('b') ? 1 : 0); if (i >= 0 && i < w.n + 2) out.push([id, sec, 0]); continue; }
      const m = await meta(id).catch(() => null); if (!m) continue; const lab = x => String(m.lab[x] != null ? m.lab[x] : x), both = b && m.secs.find(x => x === a + '.' + b);
      if (both) { out.push([id, both, 0]); continue; } const sec = m.secs.find(x => lab(x) === String(a)) || m.secs.find(x => x === String(a) && !m.lab[x]) || (!b && m.secs.find(x => x === '1.' + a || x === a + '.1')); if (sec) out.push([id, sec, b || 0]);
    }
    if (out.length) return out.slice(0, 4);
  }
  return [];
}
// ---------- authors (app/finder.js): [Hebrew, English, born, died, lands, other names]
const AUTH = typeof TWF !== 'undefined' ? TWF : { authors: [], books: {} };
const nrm = s => String(s || '').toLowerCase().replace(/[\u0591-\u05c7'"׳״”“’`]/g, '').replace(/[ךםןףץ]/g, c => 'כמנפצ'['ךםןףץ'.indexOf(c)]).replace(/[^a-z\u05d0-\u05ea0-9]+/g, ' ').trim();
const ASTOP = new Set(['רבי', 'רב', 'הרב', 'ר', 'rabbi', 'rav', 'r', 'reb', 'rabbeinu', 'רבינו', 'רבנו', 'ben', 'בנ', 'ב', 'of', 'the']);
const atoks = s => nrm(s).split(' ').filter(x => x && !ASTOP.has(x));
const AU = AUTH.authors.map(([he, en, born, died, land, alias], i) => ({ i, he, en, born, died, land, key: ' ' + nrm(he + ' ' + en + ' ' + alias) + ' ', books: [] }));
for (const id in AUTH.books) if (WORKS[id]) for (const i of AUTH.books[id]) AU[i].books.push(id);
const aname = a => L(a.en || a.he, a.he || a.en), years = a => a.born || a.died ? ` (${a.born || '?'}–${a.died || '?'})` : '';
function authorsFor(q) {
  const t = atoks(q); if (!t.length || t.length > 5 || t.join('').length < 2) return [];
  return AU.filter(a => a.books.length && t.every(x => a.key.includes(' ' + x) || (x.length > 3 && x[0] === 'ה' && a.key.includes(' ' + x.slice(1))))).sort((x, y) => y.books.length - x.books.length).slice(0, 8);
}
const achips = l => l.map(a => `<a href="#/author/${a.i}">${esc(aname(a))}${years(a)} · ${a.books.length}</a>`).join('');
const byline = id => { const l = (AUTH.books[id] || []).map(i => AU[i]); return l.length ? l.map(a => `<a href="#/author/${a.i}">${esc(aname(a))}</a>${years(a)}`).join(', ') : esc(WORKS[id].author); };
const sortName = a => aname(a).replace(/^(ר׳|רבי|הרב|רבנו|רבינו|ר') /, '');
function authorsPage() {
  title(L('Authors', 'מחברים')); const l = AU.filter(a => a.books.length).sort((x, y) => sortName(x).localeCompare(sortName(y), lang));
  show(`<h1>${L('Authors', 'מחברים')} <span class="mut">${l.length}</span></h1><input type="search" id="aq" aria-label="${L('Name of an author', 'שם מחבר')}" placeholder="${L('Name of an author, for example: Rambam', 'שם מחבר, למשל: רמב״ם, חיד״א')}" autocomplete="off"><div class="bk" id="al"></div>`);
  const draw = () => { const v = $('#aq').value.trim(), t = atoks(v); $('#al').innerHTML = achips(t.length ? l.filter(a => t.every(x => a.key.includes(' ' + x))) : l) || `<p>${L('No author with this name.', 'לא נמצא מחבר בשם הזה.')}</p>`; };
  $('#aq').oninput = draw; draw();
}
function authorPage(i) {
  const a = AU[+i]; if (!a || !a.books.length) return authorsPage(); title(aname(a));
  const l = a.books.slice().sort((x, y) => WORKS[x].he.localeCompare(WORKS[y].he, 'he'));
  show(`<p class="mut"><a href="#/authors">${L('All authors', 'כל המחברים')}</a></p><h1>${esc(aname(a))}</h1><p class="mut">${esc([L(a.he, a.en), years(a).trim(), a.land].filter(Boolean).join(' · '))}</p><p>${l.length} ${L('seforim in this folder', 'ספרים בתיקייה הזאת')}</p>${books(l)}<p class="mut sm">${L('Years and places from Sefaria’s index of authors; years can be estimates.', 'השנים והמקומות מתוך רשימת המחברים של ספריא; ייתכן שהשנים משוערות.')}</p>`);
}
// what was typed or found stays with its entry in the browser's history, so the back button brings it back
const FOUND = [], keep = o => { try { history.replaceState(o, ''); } catch (e) { } };
function home() {
  const old = history.state;
  title(''); const last = get('last', []).filter(x => WORKS[x[0]]), open = get('open', []);
  const starts = [['tanakh-genesis', '1', 'בראשית', 'Genesis'], ['tanakh-psalms', '1', 'תהילים', 'Psalms'], ['mishnah-berakhot', '1', 'משנה ברכות', 'Mishnah'], ['bavli-berakhot', '2a', 'גמרא ברכות', 'Gemara'], ['halakhah-shulchan-arukh-orach-chayim', '1', 'שולחן ערוך', 'Halakhah'], ['chasidut-tanya', '1.1', 'תניא', 'Chasidut']].filter(x => WORKS[x[0]]);
  const m = show(`<div class="hero">${HERO_ART}<h1>עולם התורה</h1><p class="mut">${L('Learn the text, with the mefarshim beside it.', 'לימוד הטקסט, עם המפרשים לצדו.')}</p>
    <div class="finder"><input type="search" id="q" aria-label="${L('Find a sefer', 'חיפוש ספר')}" placeholder="${L('Find a sefer, for example: Berakhot 14b', 'חיפוש ספר, למשל: ברכות יד ב')}" autocomplete="off"></div>
    <div class="hint mut sm" id="hint">${LIB().length} ${L('seforim, all inside this folder. No internet needed.', 'ספרים, כולם בתוך התיקייה הזאת. אין צורך באינטרנט.')} <a href="#/about">${L('About', 'אודות')}</a></div><div class="res" id="res"></div></div>
    ${last.length ? `<div class="last"><span class="mut" style="align-self:center">${L('Continue:', 'המשך לימוד:')}</span>${last.slice(0, 5).map(x => `<a href="${href(x[0], x[1], x[2])}">${esc(bname(WORKS[x[0]]))}, ${esc(L(x[4], x[3]))}</a>`).join('')}</div>` : ''}
    <section class="starts"><h2>${L('Start here', 'להתחיל כאן')}</h2><div class="startrow">${starts.map(x => `<a class="start" href="#/read/${x[0]}/${x[1]}"><b class="he">${x[2]}</b><span>${L(x[3], '')}</span></a>`).join('')}</div></section>
    <section class="library"><h2 class="sech">${L('Library', 'הספרייה')}</h2><div class="libgrid">${CATS.map(c => `<button class="libtile" data-cat="${esc(c)}"><span class="libic">${ico(FAMILY_ICON[c] || 'mishnah')}</span><span class="libtx"><b>${esc(catName(c))}</b><small>${esc(L(FAMILY_DESC[c] || '', ''))}</small></span><span class="libn">${count(tree(c))}</span></button>`).join('')}</div></section>
    <div id="cats">${CATS.map(c => { const t = tree(c); return `<details class="sh" data-c="${esc(c)}" ${open.includes(c) ? 'open' : ''}><summary>${ico(FAMILY_ICON[c] || 'mishnah')}${esc(catName(c))} <span class="mut">${count(t)}</span></summary></details>`; }).join('')}</div>`);
  $$('.libtile').forEach(b => b.onclick = () => { const d = $$('#cats>details').find(x => x.dataset.c === b.dataset.cat); d.open = true; d.scrollIntoView({ block: 'start' }); });
  $$('#cats>details').forEach(d => { const fill = () => { if (d.open && !d.dataset.f) { d.dataset.f = 1; d.insertAdjacentHTML('beforeend', node(tree(d.dataset.c), 1)); } }; fill(); d.ontoggle = () => { fill(); set('open', $$('#cats>details[open]').map(x => x.dataset.c)); }; });
  const q = $('#q'); let hits = [];
  let turn = 0; q.oninput = async () => {
    const me = ++turn, v = q.value.trim(); keep({ name: v.slice(0, 200) }); $('#cats').hidden = !!v; $$('.starts,.library').forEach(x => x.hidden = !!v); const p = v ? await place(v) : [], l = v ? match(v) : [], au = v && !p.length ? authorsFor(v) : []; if (me !== turn || !q.isConnected) return;
    hits = [...p.map(x => href(x[0], x[1], x[2])), ...l.map(id => '#/book/' + id), ...au.map(a => '#/author/' + a.i)];
    $('#res').innerHTML = !v ? '' : p.map(([id, s, n]) => `<a href="${href(id, s, n)}"><b>${esc(bname(WORKS[id]))}, ${esc(label(id, s))}${n ? ', ' + (lang === 'he' ? gem(n) : n) : ''}</b></a>`).join('') + (au.length ? `<p class="sm mut">${L('Authors with this name', 'מחברים בשם הזה')}</p><div class="bk">${achips(au)}</div>` : '') + l.slice(0, 60).map(id => { const w = WORKS[id]; return `<a href="#/book/${id}"><b>${esc(bname(w))}</b> <span class="mut sm">${esc(L(w.he, w.en))}${w.author ? ' · ' + esc(w.author) : ''} · ${esc(catName(w.cat))}</span></a>`; }).join('') + (l.length > 60 ? `<p class="mut">${L('and', 'ועוד')} ${l.length - 60}</p>` : '') + (!p.length && !l.length && !au.length ? `<p>${L('No sefer with this name. To look for words inside the seforim use "Search" above.', 'לא נמצא ספר בשם הזה. לחיפוש מילים בתוך הספרים: "חיפוש", למעלה.')}</p>` : '');
  };
  q.onkeydown = async e => { if (e.key !== 'Enter') return; await q.oninput(); if (hits[0]) location.hash = hits[0]; };
  if (old && old.name) { q.value = old.name; q.oninput(); } if (innerWidth > 899) q.focus();
}
async function book(id) {
  await meta(id); const w = WORKS[id], m = META[id]; title(bname(w)); const last = get('last', []).find(x => x[0] === id), wide = m.secs.some(s => label(id, s).length > 13);
  const same = LIB().filter(([k, x]) => k !== id && x.cat === w.cat && JSON.stringify(x.path) === JSON.stringify(w.path)).map(x => x[0]);
  show(`<p class="mut">${esc(catName(w.cat))}${w.path.map(p => ' › ' + esc(L(p[0], p[1] || p[0]))).join('')}</p><h1>${esc(bname(w))}</h1><p class="mut">${esc(L(w.he, w.en))}${byline(id) ? ' · ' + byline(id) : ''}</p>${partial(id)}
    <div class="bar">${last ? `<a href="${href(id, last[1], last[2])}"><button class="go">${L('Continue at', 'המשך ב')} ${esc(label(id, last[1]))}</button></a>` : ''}<a href="#/find/${id}"><button>${L('Search in this sefer', 'חיפוש בספר הזה')}</button></a></div>
    ${m.who.length ? `<p class="sm">${L('With:', 'עם:')} <span class="he">${m.who.map(x => esc(whoName(x))).join(' · ')}</span></p>` : ''}
    <div class="secs ${wide ? 'wide' : ''}">${m.secs.map(s => `<a href="${href(id, s)}">${esc(label(id, s).replace(wide ? /^$/ : /^(פרק|דף|סימן|Chapter|Daf|Siman) /, ''))}</a>`).join('')}</div>${credits(m.src)}${same.length && same.length < 90 ? `<h2>${L('On the same shelf', 'באותו מדף')}</h2>${books(same)}` : ''}`);
}
const credits = src => `<details class="src"><summary>${L('Source and license of these texts', 'המקור והרישיון של הטקסטים האלה')}</summary><ul>${src.map(([w, v, l, s]) => `<li>${w ? '<b>' + esc(w) + '</b>: ' : ''}${esc(v)} · ${esc(l)} · ${esc(s)}</li>`).join('')}</ul></details>`;

// ---------- the printed page (the shape of the Vilna Shas), with the site's own files: app/daf-renderer.js and app/page.js
const pageKind = id => { const w = WORKS[id]; return w.type === 'd' ? 'daf' : /^mishnah-/.test(id) ? 'mishnah' : CHUMASH.includes(id) ? 'chumash' : /^tanakh-/.test(id) ? 'tanakh' : /^yerushalmi-/.test(id) ? 'yerushalmi' : /^tosefta-/.test(id) ? 'tosefta' : (TZ_BOOKS.find(([re]) => re.test(id)) || [0, 'other'])[1]; };
const modeKey = id => 'mode.' + pageKind(id);
function pageCfg(id, data) { // which mefarshim stand on which side: the reader's choice, or the same as on the site
  const c = {}; data.comments.forEach(x => { if (x.idx) c[x.who] = (c[x.who] || 0) + 1; }); const av = Object.entries(c).sort((a, b) => b[1] - a[1]).map(x => x[0]), kind = pageKind(id), own = get('page.' + kind, null), d = own || TZ_DEFAULT[kind] || { inner: [], outer: [] }, keep = l => l.filter(x => av.includes(x));
  const o = { inner: keep(d.inner), outer: keep(d.outer), av, own: !!own }; if (own) return o;
  if (kind === 'daf' && !o.inner.length && av.includes('Rashbam')) o.inner = ['Rashbam'];   // Bava Batra from daf 29: Rashbam stands in Rashi's place
  if (!o.inner.length && !o.outer.length) { o.inner = av.slice(0, 1); o.outer = av.slice(1, 3); }
  else if ((!o.inner.length || !o.outer.length) && kind !== 'daf') { const f = av.find(x => !o.inner.includes(x) && !o.outer.includes(x)); if (f) (o.inner.length ? o.outer : o.inner).push(f); }
  return o;
}
function parted(r, line) { // the renderer reckons the heights from areas; on a few pages one last line then lies on the wide lines under it: move those down
  const c = r.containers, h = { ...r.spacerHeights }, rects = (el, q) => [...el.querySelectorAll(q)].flatMap(x => [...x.getClientRects()]).filter(x => x.width > 2); let moved = false;
  const on = (A, B) => A.some(x => B.some(y => Math.min(x.right, y.right) - Math.max(x.left, y.left) > 3 && Math.min(x.bottom, y.bottom) - Math.max(x.top, y.top) > Math.min(x.height, y.height) * .3));
  for (let n = 0; n < 8; n++) {
    const m = rects(c.main.el, '.sg'), i = rects(c.inner.el, '.cs'), o = rects(c.outer.el, '.cs'), hit = [...(on(m, i) ? ['inner'] : []), ...(on(m, o) ? ['outer'] : [])], end = !hit.length && h.end > 0 && on(i, o);
    if (!hit.length && !end) break; moved = true;
    for (const k of end ? ['end'] : Math.abs(h.inner - h.outer) < 1 ? ['inner', 'outer'] : hit) { h[k] += line / 3; c.el.style.setProperty('--spacerHeights-' + k, h[k] + 'px'); }
  }
  if (moved) { c.el.style.height = 'auto'; c.el.style.height = Math.max(...['main', 'inner', 'outer'].map(k => c[k].el.offsetHeight)) + 'px'; }
}
function drawPage(box, id, sec, data, cfg, N, num) { // false: this page cannot be shown in this shape (too few mefarshim)
  const w = WORKS[id], daf = w.type === 'd', rs = get('rashipage', true), st = getComputedStyle(box), inW = box.clientWidth - parseFloat(st.paddingLeft) - parseFloat(st.paddingRight) - 2, z = get('fs', 21) / 21;
  const k = daf ? Math.max(.62, Math.min(1.15, inW / 1000)) * z : z, width = daf ? Math.round(1000 * k) : Math.max(Math.min(520, inW), Math.min(960 * Math.max(1, z), inW)), px = v => v * k + 'px', F = '"Frank Ruhl Libre",serif';
  const side = l => data.comments.map((c, n) => [c, n]).filter(([c]) => l.includes(c.who)).sort(([a, x], [b, y]) => ((a.pos || a.idx) - (b.pos || b.idx)) || l.indexOf(a.who) - l.indexOf(b.who) || x - y).map(([c]) => `<span class="cs" data-idx="${c.idx || 0}" data-who="${esc(c.who)}">${l.length > 1 ? `<span class="cn">${esc(whoName(c.who))}</span> ` : ''}${dhBold(N(c.he), c.who)}</span>`).join(' ');
  const main = data.segments.map(x => `<span class="sg" data-idx="${x.idx}">${daf || data.segments.length === 1 ? '' : `<sup class="vn">${num(x.idx)}</sup>`}${N(x.he)}</span>`).join(' ');
  box.innerHTML = `<div class="pagewrap"><div id="daf"${rs ? ' class="rs"' : ''}></div></div>`; const hold = $('#daf'), log = console.log, er = console.error, add = window.addEventListener; let r;
  // the page is drawn once for this width; the file's own listener would go on measuring pages that are gone
  try { console.log = console.error = () => { }; window.addEventListener = () => { }; r = dafRenderer(hold, { contentWidth: width + 'px', mainWidth: '46%', padding: { vertical: px(8), horizontal: px(14) }, innerPadding: px(4), outerPadding: px(4), fontFamily: { main: F, inner: F, outer: F }, fontSize: { main: px(19), side: px(13) }, lineHeight: { main: px(27), side: px(17) } }); r.amud = ''; r.render(main, side(cfg.inner), side(cfg.outer), daf && sec.endsWith('b') ? 'b' : 'a'); }
  finally { console.log = log; console.error = er; window.addEventListener = add; }
  if (!(r.spacerHeights instanceof Error)) parted(r, 27 * k);
  S.page = { spacers: r.spacerHeights, width: inW, k }; return !(r.spacerHeights instanceof Error);
}

// ---------- reading page
const ORDER = [...TWN.order, 'Mishnah Berurah', 'Beit Yosef', 'Maggid Mishneh', 'Kessef Mishneh', 'Magen Avraham', 'Turei Zahav', 'Siftei Kohen', 'Beit Shmuel', 'Chelkat Mechokek', "Me'irat Einayim", 'Lechem Mishneh', "Hasagot HaRa'avad", 'Bach', 'Darkhei Moshe', "Ba'er Hetev", 'Pitchei Teshuva', 'Penei Moshe', 'Korban HaEdah', 'Metzudat David', 'Metzudat Zion'], RANK = w => { const i = ORDER.indexOf(w); return i < 0 ? 99 : i; };
const partial = id => typeof TWP !== 'undefined' && TWP[id] ? `<div class="shiur net part"><b>${esc(L(TWP[id].en, TWP[id].he))}</b></div>` : '';   // a sefer that is only partly typed says so, as on the site
function needsNet(id, sec) { // shiurim and leaflets that the website has: they are not in this folder, and the page says so plainly
  const o = typeof TWON !== 'undefined' && TWON.at && TWON.at[id]; if (!o) return ''; const n = parseInt(sec, 10);
  const on = p => p && (p.no ? !p.no.includes(sec) : p.includes(n) || p.includes(sec) || p.includes(String(sec).split('-')[0]));
  const all = o.map(([k, p]) => [TWON.names[k], on(p)]), here = all.filter(x => x[1]), l = here.length ? here : all, nm = t => l.filter(x => x[0][2] === t).map(x => esc(L(x[0][1], x[0][0]))).join(' · ');
  const row = (t, en, he) => nm(t) ? `<div>${L(en, he)}: ${nm(t)}</div>` : '';
  return `<div class="shiur net"><b>🌐 ${here.length ? L('The Torah World website has more on this place. It needs internet and is not in this folder:', 'באתר Torah World יש עוד על המקום הזה. צריך אינטרנט, וזה אינו בתיקייה הזאת:') : L('The Torah World website has more on this sefer. It needs internet and is not in this folder:', 'באתר Torah World יש עוד על הספר הזה. צריך אינטרנט, וזה אינו בתיקייה הזאת:')}</b><div class="mut sm">${row(1, 'Shiurim', 'שיעורים')}${row(2, 'Leaflets', 'דפים ועלונים')}</div></div>`;
}
function shiur(id, sec) { // only when the optional shiurim folder was added
  const x = typeof TWSH !== 'undefined' && TWSH && TWSH[id]; if (!x || !x.secs.includes(sec)) return needsNet(id, sec);
  return `<div class="shiur"><b>${L('Shiur on this daf', 'שיעור על הדף')}</b> <span class="mut sm">${L('Rav Dovid Grossman, Dafyomi.org, in English. CC BY-NC-ND 3.0', 'הרב דוד גרוסמן, Dafyomi.org, באנגלית. CC BY-NC-ND 3.0')}</span><audio controls preload="none" src="shiurim/${x.item}/${x.pre}_${sec.slice(0, -1).padStart(3, '0')}${sec.slice(-1)}.MP3" onerror="this.insertAdjacentHTML('afterend', '<p class=mut>' + L('The recording is not on this device. Copy the shiurim folder too, or listen on the website (needs internet).', 'ההקלטה אינה במכשיר הזה. העתיקו גם את תיקיית השיעורים, או האזינו באתר (צריך אינטרנט).') + '</p>'); this.remove()"></audio></div>`;
}
async function read(id, sec, at) {
  const me = ++run, w = WORKS[id], m = await meta(id), i = w.pos.get(sec); if (i == null) return book(id);
  const data = await section(id, sec); if (!data) throw new Error(id + ' ' + sec); await companions(id, sec, data); await Promise.all(['19px "Frank Ruhl Libre"', '700 19px "Frank Ruhl Libre"', '13px "Noto Rashi Hebrew"'].map(f => document.fonts.load(f, 'א'))).catch(() => { }); if (me !== run) return;
  const en = m.eb.length ? await part(id, 'e', sec).catch(() => null) : null; if (me !== run) return;
  S = { work: id, sec, data, sel: 0 }; title(bname(w) + ' ' + label(id, sec));
  const whos = [...new Set(data.comments.map(c => c.who))].map((x, k) => [x, k]).sort((a, b) => RANK(a[0]) - RANK(b[0]) || a[1] - b[1]).map(x => x[0]), key = 'who.' + w.cat + (w.cat === 'Halakhah' ? '.' + (/^halakhah-(mishneh-torah|tur|shulchan-arukh)/.exec(id) || [''])[0] : '');
  let on = new Set(get(key, whos.slice(0, w.type === 'd' ? 2 : 1)).filter(x => whos.includes(x)));
  if (!on.size && whos.length && !get(key, null)) on.add(whos[0]);
  const kind = pageKind(id), mk = modeKey(id), nk = w.type === 'd' ? 'nikdaf' : 'nik', nd = w.type !== 'd'; let cfg = pageCfg(id, data), noPage = data.segments.length === 0 || (w.type !== 'd' && data.segments.length > 250) || !data.comments.some(c => c.idx);
  const mode = () => { const v = !whos.length ? 'none' : get(mk, kind !== 'other' && innerWidth >= 760 ? 'page' : innerWidth > 899 ? 'side' : 'under'); return v === 'page' && noPage ? (innerWidth > 899 ? 'side' : 'under') : v; }, first = data.segments.length ? data.segments[0].idx : 1;
  const nav = (d, t) => { const s = m.secs[i + d]; return `<a ${s ? `href="${href(id, s)}"` : ''}><button ${s ? '' : 'disabled'}>${t}</button></a>`; };
  show(`<nav class="crumbs"><a href="#/">${L('Home', 'ראשי')}</a> › <span>${esc(catName(w.cat))}</span> › <a href="#/book/${id}">${esc(bname(w))}</a></nav><div class="rbar" id="rbar"><h1 class="he">${esc(bname(w))} · ${esc(label(id, sec))}</h1>${nav(-1, L('‹ Previous', '› הקודם'))}<select id="sec" aria-label="${L('Go to', 'מעבר אל')}">${m.secs.map(s => `<option value="${esc(s)}" ${s === sec ? 'selected' : ''}>${esc(label(id, s))}</option>`).join('')}</select>${nav(1, L('Next ›', 'הבא ‹'))}<span class="sp"></span>
    ${whos.length ? `<select id="mode" aria-label="${L('Where to show the mefarshim', 'מקום המפרשים')}">${noPage ? '' : `<option value="page">${L('Printed page (Vilna style)', 'צורת הדף')}</option>`}<option value="side">${L('Mefarshim beside the text', 'מפרשים לצד הטקסט')}</option><option value="under">${L('Mefarshim under each line', 'מפרשים מתחת לכל שורה')}</option><option value="none">${L('Text only', 'טקסט בלבד')}</option></select><button id="rashi" aria-pressed="false">${L('Rashi script', 'כתב רש״י')}</button>` : ''}<button id="nik" aria-pressed="${get(nk, nd)}">${L('Nikkud', 'ניקוד')}</button>${en ? `<button id="eng" aria-pressed="${get('eng', false)}">${L('English translation', 'תרגום לאנגלית')}</button>` : ''}<a href="#/find/${id}"><button>${L('Search in this sefer', 'חיפוש בספר')}</button></a></div>
    <div class="whos" role="group" aria-label="${L('Mefarshim', 'מפרשים')}">${whos.map(x => `<button data-w="${esc(x)}">${esc(whoName(x))}</button>`).join('')}</div><details id="tzd" hidden><summary>⚙ ${L('Choose the mefarshim on the page', 'בחירת המפרשים שעל הדף')}</summary><div class="tzl"></div></details>${partial(id)}${shiur(id, sec)}<div class="read"><div id="rmain"><div class="txt" id="txt"></div></div><div class="panel" id="panel"></div></div>
    <div class="bar" style="margin-top:14px">${nav(-1, L('‹ Previous', '› הקודם'))}${nav(1, L('Next ›', 'הבא ‹'))}</div>${credits([['', data.sources.text.version, data.sources.text.license, data.sources.text.source], ...data.sources.commentary.map(c => [c.who, c.version, c.license, c.source])])}`);
  const N = s => get(nk, nd) ? s : s.replace(/[\u0591-\u05bd\u05bf-\u05c7]/g, ''), by = new Map();
  data.comments.slice().sort((a, b) => ((a.pos || a.idx) - (b.pos || b.idx)) || RANK(a.who) - RANK(b.who)).forEach(c => { const k = c.idx || 0; if (!by.has(k)) by.set(k, []); by.get(k).push(c); });
  const num = x => w.type === 'c' || w.type === 'm' ? gem(x) : x, cm = (c, ln) => `<p class="cm" data-l="${c.idx || 0}"><span class="w">${esc(whoName(c.who))}</span>${ln && c.idx && w.type !== 'd' ? `<span class="ln">${num(c.idx)}</span>` : ''}<span class="tx">${N(c.he)}</span></p>`;
  // beside the printed page: everything on the line that was clicked, or on the whole page
  const beside = who => {
    const n = S.sel, l = by.get(n) || [], g = {}; l.forEach(c => (g[c.who] = g[c.who] || []).push(c)); const ws = Object.keys(g).sort((a, b) => RANK(a) - RANK(b)), p = $('#panel'), open = who ? [who] : n ? get('open.' + kind, ws.slice(0, 1)) : [];
    p.innerHTML = `<div class="ph"><b>${n ? L('Mefarshim on this line', 'המפרשים על השורה') : by.has(0) ? L('Mefarshim on the whole page', 'מפרשים על כל העמוד') : ''}</b>${n ? `<button id="px" aria-label="${L('Close', 'סגירה')}">✕</button>` : ''}</div>${n && en && en[n] && get('eng', false) ? `<div class="en">${en[n]}</div>` : ''}${ws.map(x => `<details class="pw" data-w="${esc(x)}" ${open.includes(x) ? 'open' : ''}><summary>${esc(whoName(x))} <span class="mut sm">${g[x].length}</span></summary>${g[x].map(c => `<p class="cm" data-l="${n}"><span class="tx">${N(c.he)}</span></p>`).join('')}</details>`).join('')}${n ? (ws.length ? '' : `<p class="mut">${L('No mefarshim on this line.', 'אין מפרשים על השורה הזאת.')}</p>`) : `<p class="mut">${L('Click a line on the page to see all its mefarshim here.', 'לחצו על שורה בדף, וכל המפרשים שעליה יופיעו כאן.')}</p>`}`;
    p.classList.toggle('sheet', !!n); if ($('#px')) $('#px').onclick = () => { S.sel = 0; $$('.on').forEach(x => x.classList.remove('on')); beside(); };
    $$('.pw', p).forEach(d => d.querySelector('summary').onclick = () => setTimeout(() => { const o = new Set(get('open.' + kind, ws.slice(0, 1))); d.open ? o.add(d.dataset.w) : o.delete(d.dataset.w); set('open.' + kind, [...o]); })); p.scrollTop = 0;
  };
  const chooser = () => {
    const at = x => cfg.inner.includes(x) ? 'inner' : cfg.outer.includes(x) ? 'outer' : ''; $('#tzd .tzl').innerHTML = cfg.av.map(x => `<label><span class="he">${esc(whoName(x))}</span> <select data-w="${esc(x)}">${[['', L('Not on the page', 'לא על הדף')], ['inner', L('Inner side', 'צד פנימי')], ['outer', L('Outer side', 'צד חיצוני')]].map(([v, t]) => `<option value="${v}" ${at(x) === v ? 'selected' : ''}>${t}</option>`).join('')}</select></label>`).join('') + `<button id="tzr">${L('As at first', 'כמו בהתחלה')}</button>`;
    const again = () => { cfg = pageCfg(id, data); draw(); }; $$('#tzd select').forEach(x => x.onchange = () => { const o = { inner: [], outer: [] }; $$('#tzd select').forEach(y => y.value && o[y.value].push(y.dataset.w)); set('page.' + kind, o); again(); }); $('#tzr').onclick = () => { set('page.' + kind, null); again(); };
  };
  function draw() {
    let md = mode(); $('#tzd').hidden = md !== 'page'; if ($('#rashi')) $('#rashi').setAttribute('aria-pressed', md === 'page' ? get('rashipage', true) : get('rashi', false));
    if (md === 'page') {
      if ($('#mode')) $('#mode').value = md; $('.whos').hidden = true; $('#rmain').parentElement.className = 'read pg'; const t = $('#txt'); t.className = 'txt pgv'; t.dir = 'rtl'; $('#panel').hidden = false; chooser();
      if (cfg.inner.length + cfg.outer.length && drawPage(t, id, sec, data, cfg, N, num)) { beside(); if (S.sel) mark(S.sel); return; }
      if (cfg.own) { t.innerHTML = `<p class="mut">${L('Too few mefarshim are chosen for this shape. Choose another one above.', 'נבחרו מעט מדי מפרשים לצורת הדף. נא לבחור מפרש נוסף למעלה.')}</p>`; beside(); return; }
      noPage = true; const o = $('#mode option[value=page]'); if (o) o.remove(); md = mode(); $('#tzd').hidden = true; $('#rashi').setAttribute('aria-pressed', get('rashi', false));   // too few mefarshim on this page for the printed shape
    }
    const under = md === 'under', eng = en && get('eng', false), flow = !under && !eng && w.type !== 'm';
    if ($('#mode')) $('#mode').value = md; $$('.whos button').forEach(b => b.setAttribute('aria-pressed', on.has(b.dataset.w))); $('.whos').hidden = md === 'none';
    $('#rmain').parentElement.className = 'read' + (md === 'side' ? ' two' : '') + (get('rashi', false) ? ' rashi' : '');
    const t = $('#txt'); t.className = 'txt ' + (flow ? 'flow' : 'para'); t.dir = 'rtl';
    const pg = under ? (by.get(0) || []).filter(c => on.has(c.who)) : [];
    t.innerHTML = (data.segments.length ? '' : `<p class="mut">${L('The text of this page is not in this version. The mefarshim are below.', 'נוסח העמוד הזה אינו בגרסה זו. המפרשים מופיעים כאן.')}</p>${md === 'none' ? '' : md === 'under' ? [...by.values()].flat().filter(c => on.has(c.who)).map(c => cm(c)).join('') : ''}`) + data.segments.map(s => { const l = under ? (by.get(s.idx) || []).filter(c => on.has(c.who)) : []; return `<span class="sg" data-idx="${s.idx}" ${md === 'side' && by.has(s.idx) ? 'data-c="1"' : ''}>${w.type === 'd' || data.segments.length === 1 ? '' : `<span class="vn">${num(s.idx)}</span>`}${N(s.he)}</span> ${eng && en[s.idx] ? `<div class="en">${en[s.idx]}</div>` : ''}${l.length ? `<div class="in">${l.map(c => cm(c)).join('')}</div>` : ''}`; }).join('') + (pg.length ? `<h2>${L('On the whole page', 'על כל העמוד')}</h2><div class="in">${pg.map(c => cm(c)).join('')}</div>` : '');
    const p = $('#panel'); p.hidden = md !== 'side'; if (md !== 'side') return;
    const l = [...by.entries()].sort((a, b) => (a[0] || 1e9) - (b[0] || 1e9)).flatMap(x => x[1]).filter(c => on.has(c.who));
    p.innerHTML = l.length ? l.map(c => cm(c, 1)).join('') : `<p class="mut">${L('Choose a mefaresh above.', 'בחרו מפרש מהשורה שלמעלה.')}</p>`; if (S.sel) mark(S.sel);
  }
  function mark(n, move, who) {
    if (mode() === 'page') {
      S.sel = n; $$('.on').forEach(x => x.classList.remove('on')); $$(`#daf [data-idx="${n}"]`).forEach(x => x.classList.add('on')); const s = $(`#daf .sg[data-idx="${n}"]`); if (s && move) s.scrollIntoView({ block: 'center' }); beside(who); remember(n); return;
    }
    S.sel = n; $$('.on').forEach(x => x.classList.remove('on')); const s = $(`.sg[data-idx="${n}"]`); if (s) s.classList.add('on'); if (s && move) s.scrollIntoView({ block: 'center' });
    const l = $$(`#panel .cm[data-l="${n}"]`), p = $('#panel'); l.forEach(x => x.classList.add('on')); if (l[0] && !p.hidden && innerWidth > 899) p.scrollTop += l[0].getBoundingClientRect().top - p.getBoundingClientRect().top - 12;
    remember(n);
  }
  const remember = n => set('last', [[id, sec, n > first ? n : 0, label(id, sec, true), label(id, sec, false)], ...get('last', []).filter(x => x[0] !== id)].slice(0, 12));
  draw(); remember(0);
  $('#sec').onchange = e => { location.hash = href(id, e.target.value); };
  if ($('#mode')) $('#mode').onchange = e => { set(mk, e.target.value); draw(); };
  const tog = (b, k, d) => { if ($(b)) $(b).onclick = () => { set(k, !get(k, d)); $(b).setAttribute('aria-pressed', get(k, d)); draw(); }; }; if ($('#rashi')) $('#rashi').onclick = () => { const p = mode() === 'page'; set(p ? 'rashipage' : 'rashi', !get(p ? 'rashipage' : 'rashi', p)); draw(); if (!p) $('#rashi').setAttribute('aria-pressed', get('rashi', false)); }; tog('#nik', nk, nd); tog('#eng', 'eng', false);
  $$('.whos button').forEach(b => b.onclick = () => { const x = b.dataset.w; on.has(x) ? on.delete(x) : on.add(x); set(key, [...on]); draw(); });
  $('#txt').onclick = e => { const s = e.target.closest('.sg,.cs'); if (s && +s.dataset.idx && !String(getSelection())) mark(+s.dataset.idx, false, s.dataset.who); };
  S.redraw = () => { if (mode() === 'page' && S.page && Math.abs($('#txt').clientWidth - S.wide) > 24) { S.wide = $('#txt').clientWidth; draw(); } }; S.wide = $('#txt').clientWidth;
  scrollTo(0, 0); if (at) mark(+at, true);
  let tm = 0; onscroll = () => { clearTimeout(tm); tm = setTimeout(() => { if (me !== run || !S) return; const s = $$('.sg').find(x => x.getBoundingClientRect().bottom > 90); if (s) remember(+s.dataset.idx); }, 300); };
  if (m.tie) COMPANIONS.tie(id, sec);
}

// ---------- search over everything: a word list says in which chapters a word stands (made by scripts/offline/allindex.py); the chapters are then read and checked
// two lists: t = the texts, c = the mefarshim that stand inside them
const XHS = {}, XF = new Map(), xwait = {}, TWXH = (kd, h) => { XHS[kd] = h; h.kd = kd; h.com = new Set(h.common); h.at = []; let n = 0; for (const id of h.ids) { h.at.push(n); n += WORKS[id].n; } }, TWX = (k, d) => { xwait[k] = d; };
async function inflate(b64) {
  const s = atob(b64), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i);
  if (window.DecompressionStream && !window.TW_PLAIN) try { return new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer()); } catch (e) { }
  return INFLATE(u);
}
async function xfile(k) {
  if (!XF.has(k)) { XF.set(k, (async () => { await script('search/' + k + '.js'); const u = await inflate(xwait[k]); delete xwait[k]; const n = new DataView(u.buffer, u.byteOffset).getUint32(0, true), [w, z] = JSON.parse(new TextDecoder().decode(u.subarray(4, 4 + n))), m = new Map(); let p = 4 + n; w.forEach((x, i) => { m.set(x, [p, z[i]]); p += z[i]; }); return { u, m }; })()); if (XF.size > 12) XF.delete(XF.keys().next().value); }
  return XF.get(k);
}
const PREF = new Set('ובהלכמשד'), stem = w => { let i = 0; while (w.length - i > 3 && PREF.has(w[i])) i++; w = w.slice(i); return w[0] + w.slice(1).replace(/[וי]/g, ''); };
async function places(XH, term) { // the numbers of the chapters, smallest first
  const f = XH.fam[term.includes(' ') ? '+' : term.slice(-2)]; if (!f) return new Uint32Array(0);
  let h = 0; for (let i = 0; i < term.length; i++) h = (h * 31 + term.charCodeAt(i)) >>> 0; const { u, m } = await xfile(XH.kd + (f[0] + (f[1] > 1 ? h % f[1] : 0))), e = m.get(term); if (!e) return new Uint32Array(0);
  const out = []; let v = 0, k = 0, x = 0; for (let p = e[0], q = e[0] + e[1]; p < q; p++) { const b = u[p]; x |= (b & 127) << k; if (b & 128) k += 7; else { v += x; out.push(v); x = 0; k = 0; } } return Uint32Array.from(out);
}
const meet = (a, b) => { const o = []; let i = 0, j = 0; while (i < a.length && j < b.length) { if (a[i] === b[j]) { o.push(a[i]); i++; j++; } else if (a[i] < b[j]) i++; else j++; } return Uint32Array.from(o); };
const joinAll = l => Uint32Array.from([...new Set(l.flatMap(x => [...x]))].sort((a, b) => a - b));
async function chapters(XH, q, pairs) { // null: only common words, nothing to go by
  const raw = q.split(' ').filter(w => /^[א-ת]{2,}$/.test(w)), st = raw.map(stem), get = [];
  raw.forEach((w, i) => { const t = st[i]; if (XH.com.has(t)) return; get.push(w.length === 2 ? Promise.all(['', ...PREF].map(p => stem(p + w)).map(x => places(XH, x))).then(joinAll) : places(XH, t)); });
  if (pairs) st.forEach((t, i) => { if (i && XH.com.has(t) && XH.com.has(st[i - 1])) get.push(places(XH, st[i - 1] + ' ' + t)); });
  if (!get.length) return null; const l = (await Promise.all(get)).sort((a, b) => a.length - b.length); return l.reduce(meet);
}

// ---------- search for words: in one sefer, on one shelf or everywhere
const FO = { text: true, com: false };
async function find(id) {
  const old = history.state && FOUND[history.state.found];
  if (id) await meta(id); const w = id && WORKS[id], q0 = get('q', ''); title(L('Search', 'חיפוש'));
  show(`<h1>${w ? L('Search in ', 'חיפוש ב') + esc(bname(w)) : L('Search in the seforim', 'חיפוש בתוך הספרים')}</h1><form id="ff"><input type="search" id="fq" value="${esc(q0)}" aria-label="${L('Words', 'מילים')}" placeholder="${L('Hebrew words, without nikkud', 'מילים לחיפוש')}"><div class="bar" style="margin-top:8px"><button class="go">${L('Search', 'חיפוש')}</button>
    ${w ? '' : `<select id="fc" aria-label="${L('Where', 'היכן')}">${CATS.map(c => `<option value="${esc(c)}">${esc(catName(c))} (${count(tree(c))})</option>`).join('')}<option value="*">${L('The whole library', 'כל הספרייה')} (${LIB().length})</option></select>`}
    <label><input type="checkbox" id="fm" style="min-height:0" ${FO.com ? 'checked' : ''}> ${L('also in the mefarshim', 'גם במפרשים')}</label>${w ? `<a href="#/find">${L('Search in other seforim', 'חיפוש בספרים אחרים')}</a>` : ''}</div></form><p id="fs" class="mut" role="status"></p><div class="res" id="fr"></div>`);
  if (!w) { $('#fc').value = get('fcat', CATS[0]); if (!$('#fc').value) $('#fc').value = CATS[0]; } $('#fq').focus();
  $('#ff').onsubmit = async e => {
    e.preventDefault(); const me = ++run, raw = $('#fq').value; set('q', raw); FO.com = $('#fm').checked; const exact = /^\s*["“”״].*["“”״]\s*$/.test(raw), q = nameForm(snorm(raw.slice(0, 200))); const st = $('#fs'), box = $('#fr'); if (box.dataset.for !== raw) delete box.dataset.all; box.dataset.for = raw; box.innerHTML = '';
    if (q.replace(/ /g, '').length < 2) { st.textContent = L('Write at least two letters.', 'נא לכתוב לפחות שתי אותיות.'); return; }
    const c = w ? null : $('#fc').value; if (c) set('fcat', c); const ids = w ? [id] : LIB().filter(([, x]) => c === '*' || x.cat === c).map(x => x[0]), ws = q.split(' '), hits = [[], []]; let tot = 0, bk = 0, nb = 0, t0 = performance.now();
    let tick = performance.now(), loose = false, lq = q; const lean = x => x.split(' ').map(z => z && z[0] + z.slice(1).replace(/[וי]/g, '')).join(' ');
    const test = (he, b, s, idx, who) => {
      const n0 = ' ' + snorm(he) + ' ', n = loose ? lean(n0) : n0, q = lq, ws = q.split(' '), p = n.indexOf(' ' + q + ' '), p1 = p >= 0 ? p + 1 : n.indexOf(q); let k = -1, at = p1; if (p1 >= 0) k = 0; else if (!exact && ws.length > 1 && ws.every(x => n.includes(' ' + x) || n.includes(x + ' '))) { k = 1; at = n.indexOf(ws[0]); }
      if (k < 0) return; tot++; if (hits[k].length < 300) hits[k].push([b, s, idx, who, n.slice(Math.max(0, at - 70), at) + '\u0001' + n.slice(at, at + (k ? ws[0] : q).length) + '\u0002' + n.slice(at + (k ? ws[0] : q).length, at + 130)]);
    };
    const paint = done => {
      if (me !== run) return; const l = [...hits[0], ...hits[1]].slice(0, 300);
      st.textContent = (done ? '' : L('Searching… ', 'מחפש… ') + (ids.length > 1 ? bk + '/' + (nb || ids.length) + ' · ' : '')) + tot + ' ' + L('places found', 'מקומות נמצאו') + (tot > l.length ? ', ' + L('showing', 'מוצגים') + ' ' + l.length : '') + (done ? ' · ' + ((performance.now() - t0) / 1000).toFixed(1) + ' ' + L('seconds', 'שניות') : '');
      if (done || l.length !== box.childElementCount) box.innerHTML = l.map(([b, s, x, who, t]) => `<a href="${href(b, s, x)}" ${who ? `data-w="${esc(who)}" data-b="${b}"` : ''}><b>${esc(w ? label(b, s) : bname(WORKS[b]) + ', ' + label(b, s))}</b>${who ? ' · ' + esc(whoName(who)) : ''}<br><span class="he">…${esc(t).replace('\u0001', '<mark>').replace('\u0002', '</mark>')}…</span></a>`).join('');
      $$('[data-w]', box).forEach(a => a.onclick = () => { const x = WORKS[a.dataset.b], k = 'who.' + x.cat + (x.cat === 'Halakhah' ? '.' + (/^halakhah-(mishneh-torah|tur|shulchan-arukh)/.exec(a.dataset.b) || [''])[0] : ''), v = get(k, []); if (!v.includes(a.dataset.w)) set(k, [...v, a.dataset.w]); if (get(modeKey(a.dataset.b), '') === 'none') set(modeKey(a.dataset.b), 'under'); });
    };
    quick: if (!w && TWI.all) { // the whole library or one shelf, by the word list
      const on = c === '*' ? null : new Set(ids);
      const kinds = FO.com ? ['t', 'c'] : ['t']; for (const kd of kinds) if (!XHS[kd]) await script('search/' + kd + 'head.js'); if (me !== run) return; const seen = new Set(), late = () => !box.dataset.all && tot && performance.now() - t0 > 4200; let stop = false, read = 0, cand = 0, some = false;
      for (const pass of exact ? [0] : [0, 1, 2]) { // 0: the words as a phrase · 1: the words in any order · 2: other spelling
        if (pass && (tot >= 100 || stop)) break; if (pass === 2) { if (tot) break; loose = true; lq = lean(q); }
        for (const kd of kinds) {
          if (stop) break; const XH = XHS[kd]; st.textContent = L('Searching… ', 'מחפש… '); const l = await chapters(XH, q, pass === 0); if (me !== run) return; if (!l) continue; some = true;
          const byBook = new Map(); let bi = 0;
          for (const x of l) { while (bi + 1 < XH.at.length && XH.at[bi + 1] <= x) bi++; const b = XH.ids[bi]; if (on && !on.has(b)) continue; cand++; if (!byBook.has(b)) byBook.set(b, []); byBook.get(b).push(x - XH.at[bi]); }
          const todo = [...byBook]; bk = 0; nb = todo.length;
          for (let i = 0; i < todo.length && !stop; i += 4) { // four seforim at a time
            const got = await Promise.all(todo.slice(i, i + 4).map(async ([b, ns]) => { const m = await meta(b), f = new Map(), bd = m[kd + 'b']; for (const n of ns) { const k = bd.findIndex(e => n < e); if (!f.has(k)) f.set(k, []); f.get(k).push(m.secs[n]); } const o = []; for (const [k, ss] of f) { if (late()) { stop = true; break; } const d = await chunk(b, kd + k, false); read++; for (const s of ss) if (d[s]) o.push([s, d[s]]); } return [b, o]; }));
            if (me !== run) return; const one = (x, b, s, n, who, key) => { if (!x || seen.has(key)) return; const before = tot; test(x, b, s, n, who); if (tot > before) seen.add(key); };
            for (const [b, o] of got) { bk++; for (const [s, d] of o) if (kd === 't') d.s.forEach((x, n) => one(x, b, s, n + 1, undefined, b + '/' + s + '/' + n)); else for (const wh in d) d[wh].forEach(([n, x], j) => one(x, b, s, n, wh, b + '/' + s + '/' + wh + '/' + j)); }
            if ((tot >= 100 && !box.dataset.all) || late()) stop = true; if (performance.now() - tick > 300) { paint(false); tick = performance.now(); await new Promise(r => setTimeout(r)); }
          }
        }
      }
      if (!some && on) { bk = 0; nb = 0; loose = false; lq = q; break quick; } // very common words on one shelf: read the shelf itself
      if (!some) { st.textContent = L('These words stand almost everywhere. Add another word, or choose a shelf.', 'המילים האלה מופיעות כמעט בכל מקום. נא להוסיף מילה, או לבחור מדף.'); return; }
      paint(true); if (stop) { const more = h(`<button type="button">${L('Search further', 'להמשיך לחפש')}</button>`); st.append(' · ', L('the first places', 'המקומות הראשונים'), ' ', more); more.onclick = () => { box.dataset.all = 1; $('#ff').requestSubmit(); }; } else if (loose && tot) st.textContent += ' · ' + L('found with another spelling (with or without yud and vav)', 'נמצא בכתיב אחר (מלא או חסר)');
      st.dataset.read = read + ' files, ' + cand + ' chapters'; const k = FOUND.push({ raw, c, com: FO.com, st: st.textContent.replace(/ (Search further|להמשיך לחפש)$/, ''), box }) - 1; keep({ found: k }); if (k > 5) FOUND[k - 6] = null; return;
    }
    for (const pass of [0, 1]) { if (pass) { if (tot || exact) break; loose = true; lq = lean(q); bk = 0; if (lq.replace(/ /g, '').length < 3) break; } for (const b of ids) {
      const m = await meta(b).catch(() => null); if (me !== run) return; bk++; if (!m) continue;
      const files = [...m.tb.map((_, n) => 't' + n), ...(FO.com ? m.cb.map((_, n) => 'c' + n) : [])];
      for (const f of files) {
        const d = await chunk(b, f, false).catch(() => null); if (me !== run) return; if (!d) { toast(L('A file is missing: ', 'קובץ חסר: ') + b + '.' + f); continue; }
        for (const s of m.secs) { if (!(s in d)) continue; if (f[0] === 't') d[s].s.forEach((x, n) => x && test(x, b, s, n + 1)); else for (const wh in d[s]) for (const [x, t] of d[s][wh]) test(t, b, s, x, wh); }
        if (performance.now() - tick > 400) { paint(false); tick = performance.now(); await new Promise(r => setTimeout(r)); }
      }
    } }
    paint(true); if (me !== run) return; if (loose && tot) st.textContent += ' · ' + L('found with another spelling (with or without yud and vav)', 'נמצא בכתיב אחר (מלא או חסר)');
    const k = FOUND.push({ raw, c, com: FO.com, st: st.textContent, box }) - 1; keep({ found: k }); if (k > 5) FOUND[k - 6] = null;
  };
  if (old) { $('#fq').value = old.raw; $('#fm').checked = old.com; if (!w) $('#fc').value = old.c; $('#fs').textContent = old.st; $('#fr').replaceWith(old.box); if (old.at) { const a = $(`#fr a:nth-child(${old.at})`); if (a) { a.focus(); a.scrollIntoView({ block: 'center' }); } } }
  else if (q0 && w && $('#ff').requestSubmit) $('#ff').requestSubmit();
  $('#main').onclick = e => { const a = e.target.closest('#fr a'), o = history.state && FOUND[history.state.found]; if (a && o) o.at = [...a.parentElement.children].indexOf(a) + 1; };
}

// ---------- sources, copying, about
async function sources() {
  title(L('Sources and licenses', 'מקורות ורישיונות')); if (!SRC) await script('app/sources.js');
  const lic = {}; for (const [, l] of SRC) for (const x of l) lic[x[2] || '?'] = (lic[x[2] || '?'] || 0) + 1;
  show(`<div class="doc"><h1>${L('Sources and licenses', 'מקורות ורישיונות')}</h1><p>${L('Which edition every sefer in this folder came from, and its license. The texts were only cleaned of page layout, divided into files, and the holy Names in them were changed; nothing else was altered. Most were prepared by Sefaria, Dicta, Wikisource and Torat Emet and the people who typed for them.', 'מאיזו מהדורה בא כל ספר בתיקייה, ומה הרישיון שלו. בטקסטים נעשו רק אלה: הוסר עיצוב הדף, הם חולקו לקבצים, והשמות הקדושים שונו. את רובם הכינו ספריא, דיקטה, ויקיטקסט ותורת אמת, והאנשים שהקלידו עבורם.')}</p>
    <ul><li><b>Public Domain, CC0</b>: ${L('free for every use.', 'חופשי לכל שימוש.')}</li><li><b>CC-BY</b>: ${L('keep the name of the source.', 'יש לשמור את שם המקור.')}</li><li><b>CC-BY-SA</b>: ${L('keep the name of the source; a changed version is shared under the same license.', 'יש לשמור את שם המקור; מי שמשנה, מפיץ באותו רישיון.')}</li><li><b>CC-BY-NC, CC-BY-NC-SA</b>: ${L('the same, and never for money.', 'כנ״ל, ובשום אופן לא תמורת כסף.')}</li></ul><p class="sm mut">${Object.entries(lic).sort((a, b) => b[1] - a[1]).map(([k, n]) => esc(k) + ': ' + n).join(' · ')}<br>${L('The same list is in the file', 'אותה רשימה נמצאת בקובץ')} <span dir="ltr">licenses/SOURCES.txt</span></p></div><input type="search" id="sq" placeholder="${L('Name of a sefer', 'שם ספר')}" aria-label="${L('Name of a sefer', 'שם ספר')}"><table><tbody id="st"></tbody></table>`);
  const draw = () => { const q = $('#sq').value.trim(), l = q ? match(q) : LIB().map(x => x[0]); $('#st').innerHTML = l.slice(0, q ? 200 : 60).map(id => `<tr><td><a href="#/book/${id}">${esc(bname(WORKS[id]))}</a></td><td dir="ltr" style="text-align:left">${(SRC.get(id) || []).map(([w, v, li, s]) => `${w ? '<b>' + esc(w) + '</b>: ' : ''}${esc(v)} · <b>${esc(li)}</b> · ${esc(s)}`).join('<br>')}</td></tr>`).join('') + (l.length > (q ? 200 : 60) ? `<tr><td colspan="2" class="mut">${L('Write a name to see the others', 'כתבו שם כדי לראות את השאר')} (${l.length})</td></tr>` : ''); };
  $('#sq').oninput = draw; draw();
}
const page = k => { title(''); show(`<div class="doc">${ABOUT[k][lang]}${k === 'about' ? `<p class="mut sm">${TWI.seforim} ${L('seforim', 'ספרים')} · ${L('version', 'גרסה')}: ${L(TWI.versionEn, TWI.versionHe)} · ${TWI.date}</p>` : ''}</div>`); };

async function route() {
  S = null; run++; onscroll = null; const me = run, p = location.hash.replace(/^#\/?/, '').split('/').map(x => { try { return decodeURIComponent(x); } catch (e) { return x; } });
  try {
    if (p[0] === 'read' && WORKS[p[1]]) await read(p[1], p[2], p[3]); else if (p[0] === 'book' && WORKS[p[1]]) { await book(p[1]); scrollTo(0, 0); } else if (p[0] === 'find') await find(WORKS[p[1]] ? p[1] : null); else if (p[0] === 'sources') { await sources(); scrollTo(0, 0); } else if (p[0] === 'authors') { authorsPage(); scrollTo(0, 0); } else if (p[0] === 'author') { authorPage(p[1]); scrollTo(0, 0); } else if (ABOUT[p[0]]) { page(p[0]); scrollTo(0, 0); } else home();
  } catch (e) { if (me === run || p[0] === 'read') show(`<div class="doc"><h1>${L('A file is missing or damaged', 'קובץ חסר או פגום')}</h1><p>${L('Copying was probably not finished. Copy the whole folder again.', 'כנראה ההעתקה לא הושלמה. נא להעתיק שוב את התיקייה כולה.')}</p><p class="mut" dir="ltr">${esc(e.message)}</p></div>`); }
}
addEventListener('hashchange', route);
let rz = 0; addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => S && S.redraw && S.redraw(), 250); });
addEventListener('keydown', e => { if (!S || e.ctrlKey || e.altKey || e.metaKey || /INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return; const d = e.key === 'ArrowLeft' ? 1 : e.key === 'ArrowRight' ? -1 : 0; if (d) { const w = WORKS[S.work], s = w.secs[w.pos.get(S.sec) + d]; if (s) location.hash = href(S.work, s); } });
async function parts() { // a library that came as several ZIP files: each one brings one small mark
  const gone = []; for (let k = 1; TWPARTS > 1 && k <= TWPARTS; k++) await script('app/part' + k + '.js').catch(() => gone.push(k));
  if (!gone.length) return;
  const d = document.createElement('div'); d.id = 'gone'; d.style.cssText = 'max-width:760px;margin:12px auto;padding:14px 18px;border:3px solid #c9a24a;border-radius:14px;background:#fff3cd;color:#3a2a00';
  d.innerHTML = `<div dir="rtl"><b>חלק ${gone.join(', ')} מתוך ${TWPARTS} חסר.</b><br>חלצו גם את קובצי ה־ZIP האחרים אל אותו מקום, כך שהכול יהיה בתיקייה אחת.</div><div dir="ltr"><b>Part ${gone.join(', ')} of ${TWPARTS} is missing.</b><br>Extract the other ZIP files to the same place, so that everything is in one folder:<br><code>${esc(decodeURIComponent(location.pathname).replace(/index\.html$/, ''))}</code></div>`;
  $('#main').before(d);
}
function START() { Object.assign(TWN.who, COMPANIONS.NAMES); topbar(); route(); parts(); }
