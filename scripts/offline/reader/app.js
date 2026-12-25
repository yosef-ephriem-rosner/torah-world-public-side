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
  $('#top').innerHTML = `<a class="brand" href="#/">${L('Torah World', 'ספרייה תורנית')}</a><a href="#/">${L('Shelf', 'ספרים')}</a><a href="#/find">${L('Search', 'חיפוש')}</a><a href="#/copy">${L('Copy this on', 'להעתיק הלאה')}</a><a href="#/sources">${L('Sources', 'מקורות')}</a><span class="sp"></span>
    <button data-fs="-2" aria-label="${L('Smaller letters', 'אותיות קטנות יותר')}">${L('A−', 'א−')}</button><button data-fs="2" aria-label="${L('Bigger letters', 'אותיות גדולות יותר')}">${L('A+', 'א+')}</button><button id="th">${document.documentElement.dataset.theme === 'dark' ? L('Light', 'בהיר') : L('Dark', 'כהה')}</button><button id="lg" lang="${L('he', 'en')}">${L('עברית', 'English')}</button>`;
  $$('[data-fs]').forEach(b => b.onclick = () => { const n = Math.min(44, Math.max(13, get('fs', 21) + +b.dataset.fs)); set('fs', n); document.documentElement.style.setProperty('--fs', n + 'px'); });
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
function match(q) { // names first, then "name + chapter or daf"
  const n = hnorm(q).toLowerCase(); if (!n) return []; const ws = n.split(' '), out = [];
  for (const [id, w] of LIB()) if (ws.every(x => w.key.includes(x))) out.push([(hnorm(w.he) === n || w.en.toLowerCase() === n ? 0 : w.key.startsWith(' ' + n) ? 1 : w.key.includes(' ' + n) ? 2 : 3) + (w.type === 'm' && !/^(mishnah|halakhah-mishneh)/.test(id) ? .5 : 0) + n.length / w.key.length * -.2, id]);
  return out.sort((a, b) => a[0] - b[0]).map(x => x[1]);
}
const GV = {}; [...'אבגדהוזחטיכלמנסעפצקרשת'].forEach((c, i) => GV[c] = i < 9 ? i + 1 : i < 18 ? (i - 8) * 10 : (i - 17) * 100); Object.assign(GV, { ך: 20, ם: 40, ן: 50, ף: 80, ץ: 90 });
const val = w => /^\d+$/.test(w) ? +w : /^[א-ת]+$/.test(w) ? [...w].reduce((a, c) => a + GV[c], 0) : 0;
function place(q) { // "ברכות יד ב", "Shabbat 21b", "בראשית ג"
  let t = q.trim().replace(/["״'׳]/g, '').replace(/(^| )(דף|פרק|סימן|עמוד|daf|chapter|siman)(?= )/gi, ' ').replace(/ע([אב])$/, '$1').replace(/:$/, ' ב').replace(/\.$/, ' א').replace(/(\d)([ab])$/i, '$1 $2').replace(/\s+/g, ' ').trim().split(' ');
  for (const k of [2, 1]) if (t.length > k) {
    const l = match(t.slice(0, -k).join(' ')).slice(0, 4), n = val(t[t.length - k]), side = k === 2 ? { א: 'a', ב: 'b', a: 'a', b: 'b' }[t[t.length - 1].toLowerCase()] : 'a'; if (!n || (k === 2 && !side)) continue;
    const r = l.map(id => { const w = WORKS[id]; return w.type === 'd' ? [id, n + side, k === 2] : k === 1 && n <= w.n && w.first === '1' ? [id, String(n), true] : null; }).filter(Boolean); if (r.length) return r;
  }
  return [];
}
function home() {
  title(''); const last = get('last', []).filter(x => WORKS[x[0]]), open = get('open', []);
  const m = show(`${last.length ? `<div class="last"><span class="mut" style="align-self:center">${L('Continue:', 'המשך לימוד:')}</span>${last.slice(0, 5).map(x => `<a href="${href(x[0], x[1], x[2])}">${esc(bname(WORKS[x[0]]))}, ${esc(L(x[4], x[3]))}</a>`).join('')}</div>` : ''}
    <input type="search" id="q" aria-label="${L('Find a sefer', 'חיפוש ספר')}" placeholder="${L('Find a sefer, for example: Berakhot 14b', 'חיפוש ספר, למשל: ברכות יד ב')}" autocomplete="off"><div class="hint mut sm" id="hint">${LIB().length} ${L('seforim, all inside this folder. No internet needed.', 'ספרים, כולם בתוך התיקייה הזאת. אין צורך באינטרנט.')} <a href="#/about">${L('About', 'אודות')}</a></div><div class="res" id="res"></div>
    <div id="cats">${CATS.map(c => { const t = tree(c); return `<details class="sh" data-c="${esc(c)}" ${open.includes(c) ? 'open' : ''}><summary>${esc(catName(c))} <span class="mut">${count(t)}</span></summary></details>`; }).join('')}</div>`);
  $$('#cats>details').forEach(d => { const fill = () => { if (d.open && !d.dataset.f) { d.dataset.f = 1; d.insertAdjacentHTML('beforeend', node(tree(d.dataset.c), 1)); } }; fill(); d.ontoggle = () => { fill(); set('open', $$('#cats>details[open]').map(x => x.dataset.c)); }; });
  const q = $('#q'); let hits = [];
  q.oninput = () => {
    const v = q.value.trim(); $('#cats').hidden = !!v; const p = v ? place(v) : [], l = v ? match(v) : [];
    hits = [...p.map(x => href(x[0], x[1])), ...l.map(id => '#/book/' + id)];
    $('#res').innerHTML = !v ? '' : p.map(([id, s]) => `<a href="${href(id, s)}"><b>${esc(bname(WORKS[id]))}, ${esc(label(id, s))}</b></a>`).join('') + l.slice(0, 60).map(id => { const w = WORKS[id]; return `<a href="#/book/${id}"><b>${esc(bname(w))}</b> <span class="mut sm">${esc(L(w.he, w.en))}${w.author ? ' · ' + esc(w.author) : ''} · ${esc(catName(w.cat))}</span></a>`; }).join('') + (l.length > 60 ? `<p class="mut">${L('and', 'ועוד')} ${l.length - 60}</p>` : '') + (!p.length && !l.length ? `<p>${L('No sefer with this name. To look for words inside the seforim use "Search" above.', 'לא נמצא ספר בשם הזה. לחיפוש מילים בתוך הספרים: "חיפוש", למעלה.')}</p>` : '');
  };
  q.onkeydown = e => { if (e.key === 'Enter' && hits[0]) location.hash = hits[0]; }; if (innerWidth > 899) q.focus();
}
async function book(id) {
  await meta(id); const w = WORKS[id], m = META[id]; title(bname(w)); const last = get('last', []).find(x => x[0] === id), wide = m.secs.some(s => label(id, s).length > 13);
  const same = LIB().filter(([k, x]) => k !== id && x.cat === w.cat && JSON.stringify(x.path) === JSON.stringify(w.path)).map(x => x[0]);
  show(`<p class="mut">${esc(catName(w.cat))}${w.path.map(p => ' › ' + esc(L(p[0], p[1] || p[0]))).join('')}</p><h1>${esc(bname(w))}</h1><p class="mut">${esc(L(w.he, w.en))}${w.author ? ' · ' + esc(w.author) : ''}</p>
    <div class="bar">${last ? `<a href="${href(id, last[1], last[2])}"><button class="go">${L('Continue at', 'המשך ב')} ${esc(label(id, last[1]))}</button></a>` : ''}<a href="#/find/${id}"><button>${L('Search in this sefer', 'חיפוש בספר הזה')}</button></a></div>
    ${m.who.length ? `<p class="sm">${L('With:', 'עם:')} <span class="he">${m.who.map(x => esc(whoName(x))).join(' · ')}</span></p>` : ''}
    <div class="secs ${wide ? 'wide' : ''}">${m.secs.map(s => `<a href="${href(id, s)}">${esc(label(id, s).replace(wide ? /^$/ : /^(פרק|דף|סימן|Chapter|Daf|Siman) /, ''))}</a>`).join('')}</div>${credits(m.src)}${same.length && same.length < 90 ? `<h2>${L('On the same shelf', 'באותו מדף')}</h2>${books(same)}` : ''}`);
}
const credits = src => `<details class="src"><summary>${L('Source and license of these texts', 'המקור והרישיון של הטקסטים האלה')}</summary><ul>${src.map(([w, v, l, s]) => `<li>${w ? '<b>' + esc(w) + '</b>: ' : ''}${esc(v)} · ${esc(l)} · ${esc(s)}</li>`).join('')}</ul></details>`;

// ---------- reading page
const ORDER = [...TWN.order, 'Mishnah Berurah', 'Beit Yosef', 'Maggid Mishneh', 'Kessef Mishneh', 'Magen Avraham', 'Turei Zahav', 'Siftei Kohen', 'Beit Shmuel', 'Chelkat Mechokek', "Me'irat Einayim", 'Lechem Mishneh', "Hasagot HaRa'avad", 'Bach', 'Darkhei Moshe', "Ba'er Hetev", 'Pitchei Teshuva', 'Penei Moshe', 'Korban HaEdah', 'Metzudat David', 'Metzudat Zion'], RANK = w => { const i = ORDER.indexOf(w); return i < 0 ? 99 : i; };
function shiur(id, sec) { // only when the optional shiurim folder was added
  const x = typeof TWSH !== 'undefined' && TWSH && TWSH[id]; if (!x || !x.secs.includes(sec)) return '';
  return `<div class="shiur"><b>${L('Shiur on this daf', 'שיעור על הדף')}</b> <span class="mut sm">${L('Rav Dovid Grossman, Dafyomi.org, in English. CC BY-NC-ND 3.0', 'הרב דוד גרוסמן, Dafyomi.org, באנגלית. CC BY-NC-ND 3.0')}</span><audio controls preload="none" src="shiurim/${x.item}/${x.pre}_${sec.slice(0, -1).padStart(3, '0')}${sec.slice(-1)}.MP3"></audio></div>`;
}
async function read(id, sec, at) {
  const me = ++run, w = WORKS[id], m = await meta(id), i = w.pos.get(sec); if (i == null) return book(id);
  const data = await section(id, sec); if (!data) throw new Error(id + ' ' + sec); await companions(id, sec, data); if (me !== run) return;
  const en = m.eb.length ? await part(id, 'e', sec).catch(() => null) : null; if (me !== run) return;
  S = { work: id, sec, data, sel: 0 }; title(bname(w) + ' ' + label(id, sec));
  const whos = [...new Set(data.comments.map(c => c.who))].map((x, k) => [x, k]).sort((a, b) => RANK(a[0]) - RANK(b[0]) || a[1] - b[1]).map(x => x[0]), key = 'who.' + w.cat + (w.cat === 'Halakhah' ? '.' + (/^halakhah-(mishneh-torah|tur|shulchan-arukh)/.exec(id) || [''])[0] : '');
  let on = new Set(get(key, whos.slice(0, w.type === 'd' ? 2 : 1)).filter(x => whos.includes(x)));
  if (!on.size && whos.length && !get(key, null)) on.add(whos[0]);
  const mode = () => !whos.length ? 'none' : get('mode', innerWidth > 899 ? 'side' : 'under'), first = data.segments.length ? data.segments[0].idx : 1;
  const nav = (d, t) => { const s = m.secs[i + d]; return `<a ${s ? `href="${href(id, s)}"` : ''}><button ${s ? '' : 'disabled'}>${t}</button></a>`; };
  show(`<div class="bar"><h1><a href="#/book/${id}" style="text-decoration:none">${esc(bname(w))}</a></h1>${nav(-1, L('‹ Previous', '› הקודם'))}<select id="sec" aria-label="${L('Go to', 'מעבר אל')}">${m.secs.map(s => `<option value="${esc(s)}" ${s === sec ? 'selected' : ''}>${esc(label(id, s))}</option>`).join('')}</select>${nav(1, L('Next ›', 'הבא ‹'))}<span class="sp"></span>
    ${whos.length ? `<select id="mode" aria-label="${L('Where to show the mefarshim', 'מקום המפרשים')}"><option value="side">${L('Mefarshim beside the text', 'מפרשים לצד הטקסט')}</option><option value="under">${L('Mefarshim under each line', 'מפרשים מתחת לכל שורה')}</option><option value="none">${L('Text only', 'טקסט בלבד')}</option></select><button id="rashi" aria-pressed="${get('rashi', false)}">${L('Rashi script', 'כתב רש״י')}</button>` : ''}<button id="nik" aria-pressed="${get('nik', true)}">${L('Nikkud', 'ניקוד')}</button>${en ? `<button id="eng" aria-pressed="${get('eng', false)}">${L('English translation', 'תרגום לאנגלית')}</button>` : ''}<a href="#/find/${id}"><button>${L('Search in this sefer', 'חיפוש בספר')}</button></a></div>
    <div class="whos" role="group" aria-label="${L('Mefarshim', 'מפרשים')}">${whos.map(x => `<button data-w="${esc(x)}">${esc(whoName(x))}</button>`).join('')}</div>${shiur(id, sec)}<div class="read"><div id="rmain"><div class="txt" id="txt"></div></div><div class="panel" id="panel"></div></div>
    <div class="bar" style="margin-top:14px">${nav(-1, L('‹ Previous', '› הקודם'))}${nav(1, L('Next ›', 'הבא ‹'))}</div>${credits([['', data.sources.text.version, data.sources.text.license, data.sources.text.source], ...data.sources.commentary.map(c => [c.who, c.version, c.license, c.source])])}`);
  const N = s => get('nik', true) ? s : s.replace(/[\u0591-\u05bd\u05bf-\u05c7]/g, ''), by = new Map();
  data.comments.slice().sort((a, b) => ((a.pos || a.idx) - (b.pos || b.idx)) || RANK(a.who) - RANK(b.who)).forEach(c => { const k = c.idx || 0; if (!by.has(k)) by.set(k, []); by.get(k).push(c); });
  const num = x => w.type === 'c' || w.type === 'm' ? gem(x) : x, cm = (c, ln) => `<p class="cm" data-l="${c.idx || 0}"><span class="w">${esc(whoName(c.who))}</span>${ln && c.idx && w.type !== 'd' ? `<span class="ln">${num(c.idx)}</span>` : ''}<span class="tx">${N(c.he)}</span></p>`;
  function draw() {
    const md = mode(), under = md === 'under', eng = en && get('eng', false), flow = !under && !eng && w.type !== 'm';
    if ($('#mode')) $('#mode').value = md; $$('.whos button').forEach(b => b.setAttribute('aria-pressed', on.has(b.dataset.w))); $('.whos').hidden = md === 'none';
    $('#rmain').parentElement.className = 'read' + (md === 'side' ? ' two' : '') + (get('rashi', false) ? ' rashi' : '');
    const t = $('#txt'); t.className = 'txt ' + (flow ? 'flow' : 'para'); t.dir = 'rtl';
    const pg = under ? (by.get(0) || []).filter(c => on.has(c.who)) : [];
    t.innerHTML = (data.segments.length ? '' : `<p class="mut">${L('The text of this page is not in this version. The mefarshim are below.', 'נוסח העמוד הזה אינו בגרסה זו. המפרשים מופיעים כאן.')}</p>${md === 'none' ? '' : md === 'under' ? [...by.values()].flat().filter(c => on.has(c.who)).map(c => cm(c)).join('') : ''}`) + data.segments.map(s => { const l = under ? (by.get(s.idx) || []).filter(c => on.has(c.who)) : []; return `<span class="sg" data-idx="${s.idx}" ${md === 'side' && by.has(s.idx) ? 'data-c="1"' : ''}>${w.type === 'd' || data.segments.length === 1 ? '' : `<span class="vn">${num(s.idx)}</span>`}${N(s.he)}</span> ${eng && en[s.idx] ? `<div class="en">${en[s.idx]}</div>` : ''}${l.length ? `<div class="in">${l.map(c => cm(c)).join('')}</div>` : ''}`; }).join('') + (pg.length ? `<h2>${L('On the whole page', 'על כל העמוד')}</h2><div class="in">${pg.map(c => cm(c)).join('')}</div>` : '');
    const p = $('#panel'); p.hidden = md !== 'side'; if (md !== 'side') return;
    const l = [...by.entries()].sort((a, b) => (a[0] || 1e9) - (b[0] || 1e9)).flatMap(x => x[1]).filter(c => on.has(c.who));
    p.innerHTML = l.length ? l.map(c => cm(c, 1)).join('') : `<p class="mut">${L('Choose a mefaresh above.', 'בחרו מפרש מהשורה שלמעלה.')}</p>`; if (S.sel) mark(S.sel);
  }
  function mark(n, move) {
    S.sel = n; $$('.on').forEach(x => x.classList.remove('on')); const s = $(`.sg[data-idx="${n}"]`); if (s) s.classList.add('on'); if (s && move) s.scrollIntoView({ block: 'center' });
    const l = $$(`#panel .cm[data-l="${n}"]`), p = $('#panel'); l.forEach(x => x.classList.add('on')); if (l[0] && !p.hidden && innerWidth > 899) p.scrollTop += l[0].getBoundingClientRect().top - p.getBoundingClientRect().top - 12;
    remember(n);
  }
  const remember = n => set('last', [[id, sec, n > first ? n : 0, label(id, sec, true), label(id, sec, false)], ...get('last', []).filter(x => x[0] !== id)].slice(0, 12));
  draw(); remember(0);
  $('#sec').onchange = e => { location.hash = href(id, e.target.value); };
  if ($('#mode')) $('#mode').onchange = e => { set('mode', e.target.value); draw(); };
  const tog = (b, k, d) => { if ($(b)) $(b).onclick = () => { set(k, !get(k, d)); $(b).setAttribute('aria-pressed', get(k, d)); draw(); }; }; tog('#rashi', 'rashi', false); tog('#nik', 'nik', true); tog('#eng', 'eng', false);
  $$('.whos button').forEach(b => b.onclick = () => { const x = b.dataset.w; on.has(x) ? on.delete(x) : on.add(x); set(key, [...on]); draw(); });
  $('#txt').onclick = e => { const s = e.target.closest('.sg'); if (s && !String(getSelection())) mark(+s.dataset.idx); };
  scrollTo(0, 0); if (at) mark(+at, true);
  let tm = 0; onscroll = () => { clearTimeout(tm); tm = setTimeout(() => { if (me !== run || !S) return; const s = $$('.sg').find(x => x.getBoundingClientRect().bottom > 90); if (s) remember(+s.dataset.idx); }, 300); };
  if (m.tie) COMPANIONS.tie(id, sec);
}

// ---------- search for words: in one sefer, on one shelf or everywhere
const FO = { text: true, com: false };
async function find(id) {
  if (id) await meta(id); const w = id && WORKS[id], q0 = get('q', ''); title(L('Search', 'חיפוש'));
  show(`<h1>${w ? L('Search in ', 'חיפוש ב') + esc(bname(w)) : L('Search in the seforim', 'חיפוש בתוך הספרים')}</h1><form id="ff"><input type="search" id="fq" value="${esc(q0)}" aria-label="${L('Words', 'מילים')}" placeholder="${L('Hebrew words, without nikkud', 'מילים לחיפוש')}"><div class="bar" style="margin-top:8px"><button class="go">${L('Search', 'חיפוש')}</button>
    ${w ? '' : `<select id="fc" aria-label="${L('Where', 'היכן')}">${CATS.map(c => `<option value="${esc(c)}">${esc(catName(c))} (${count(tree(c))})</option>`).join('')}${LIB().length > 600 ? "" : `<option value="*">${L("The whole library", "כל הספרייה")} (${LIB().length})</option>`}</select>`}
    <label><input type="checkbox" id="fm" style="min-height:0" ${FO.com ? 'checked' : ''}> ${L('also in the mefarshim', 'גם במפרשים')}</label>${w ? `<a href="#/find">${L('Search in other seforim', 'חיפוש בספרים אחרים')}</a>` : ''}</div></form><p id="fs" class="mut" role="status"></p><div class="res" id="fr"></div>`);
  if (!w) { $('#fc').value = get('fcat', CATS[0]); if (!$('#fc').value) $('#fc').value = CATS[0]; } $('#fq').focus();
  $('#ff').onsubmit = async e => {
    e.preventDefault(); const me = ++run, raw = $('#fq').value; set('q', raw); FO.com = $('#fm').checked; const q = hnorm(nameForm(hnorm(raw))); const st = $('#fs'), box = $('#fr'); box.innerHTML = '';
    if (q.replace(/ /g, '').length < 2) { st.textContent = L('Write at least two letters.', 'נא לכתוב לפחות שתי אותיות.'); return; }
    const c = w ? null : $('#fc').value; if (c) set('fcat', c); const ids = w ? [id] : LIB().filter(([, x]) => c === '*' || x.cat === c).map(x => x[0]), ws = q.split(' '), hits = [[], []]; let tot = 0, bk = 0, t0 = performance.now();
    const test = (he, b, s, idx, who) => {
      const n = ' ' + hnorm(he) + ' ', p = n.indexOf(' ' + q + ' '), p1 = p >= 0 ? p + 1 : n.indexOf(q); let k = -1, at = p1; if (p1 >= 0) k = 0; else if (ws.length > 1 && ws.every(x => n.includes(' ' + x) || n.includes(x + ' '))) { k = 1; at = n.indexOf(ws[0]); }
      if (k < 0) return; tot++; if (hits[k].length < 300) hits[k].push([b, s, idx, who, n.slice(Math.max(0, at - 70), at) + '\u0001' + n.slice(at, at + (k ? ws[0] : q).length) + '\u0002' + n.slice(at + (k ? ws[0] : q).length, at + 130)]);
    };
    const paint = done => {
      if (me !== run) return; const l = [...hits[0], ...hits[1]].slice(0, 300);
      st.textContent = (done ? '' : L('Searching… ', 'מחפש… ') + (ids.length > 1 ? bk + '/' + ids.length + ' · ' : '')) + tot + ' ' + L('places found', 'מקומות נמצאו') + (tot > l.length ? ', ' + L('showing', 'מוצגים') + ' ' + l.length : '') + (done ? ' · ' + ((performance.now() - t0) / 1000).toFixed(1) + ' ' + L('seconds', 'שניות') : '');
      if (done || l.length !== box.childElementCount) box.innerHTML = l.map(([b, s, x, who, t]) => `<a href="${href(b, s, x)}" ${who ? `data-w="${esc(who)}" data-b="${b}"` : ''}><b>${esc(w ? label(b, s) : bname(WORKS[b]) + ', ' + label(b, s))}</b>${who ? ' · ' + esc(whoName(who)) : ''}<br><span class="he">…${esc(t).replace('\u0001', '<mark>').replace('\u0002', '</mark>')}…</span></a>`).join('');
      $$('[data-w]', box).forEach(a => a.onclick = () => { const x = WORKS[a.dataset.b], k = 'who.' + x.cat + (x.cat === 'Halakhah' ? '.' + (/^halakhah-(mishneh-torah|tur|shulchan-arukh)/.exec(a.dataset.b) || [''])[0] : ''), v = get(k, []); if (!v.includes(a.dataset.w)) set(k, [...v, a.dataset.w]); if (get('mode', '') === 'none') set('mode', 'under'); });
    };
    let tick = performance.now();
    for (const b of ids) {
      const m = await meta(b).catch(() => null); if (me !== run) return; bk++; if (!m) continue;
      const files = [...m.tb.map((_, n) => 't' + n), ...(FO.com ? m.cb.map((_, n) => 'c' + n) : [])];
      for (const f of files) {
        const d = await chunk(b, f, false).catch(() => null); if (me !== run) return; if (!d) { toast(L('A file is missing: ', 'קובץ חסר: ') + b + '.' + f); continue; }
        for (const s of m.secs) { if (!(s in d)) continue; if (f[0] === 't') d[s].s.forEach((x, n) => x && test(x, b, s, n + 1)); else for (const wh in d[s]) for (const [x, t] of d[s][wh]) test(t, b, s, x, wh); }
        if (performance.now() - tick > 400) { paint(false); tick = performance.now(); await new Promise(r => setTimeout(r)); }
      }
    }
    paint(true);
  };
  if (q0 && w) $('#ff').requestSubmit ? $('#ff').requestSubmit() : 0;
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
    if (p[0] === 'read' && WORKS[p[1]]) await read(p[1], p[2], p[3]); else if (p[0] === 'book' && WORKS[p[1]]) { await book(p[1]); scrollTo(0, 0); } else if (p[0] === 'find') await find(WORKS[p[1]] ? p[1] : null); else if (p[0] === 'sources') { await sources(); scrollTo(0, 0); } else if (ABOUT[p[0]]) { page(p[0]); scrollTo(0, 0); } else home();
  } catch (e) { if (me === run || p[0] === 'read') show(`<div class="doc"><h1>${L('A file is missing or damaged', 'קובץ חסר או פגום')}</h1><p>${L('Copying was probably not finished. Copy the whole folder again.', 'כנראה ההעתקה לא הושלמה. נא להעתיק שוב את התיקייה כולה.')}</p><p class="mut" dir="ltr">${esc(e.message)}</p></div>`); }
}
addEventListener('hashchange', route);
addEventListener('keydown', e => { if (!S || e.ctrlKey || e.altKey || e.metaKey || /INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return; const d = e.key === 'ArrowLeft' ? 1 : e.key === 'ArrowRight' ? -1 : 0; if (d) { const w = WORKS[S.work], s = w.secs[w.pos.get(S.sec) + d]; if (s) location.hash = href(S.work, s); } });
function START() { Object.assign(TWN.who, COMPANIONS.NAMES); topbar(); route(); }
