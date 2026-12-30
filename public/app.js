'use strict';
// ---------- helpers
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const h = (html) => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild; };
async function api(path, opt = {}) {
  const o = { method: opt.body ? 'POST' : 'GET', headers: { 'content-type': 'application/json' }, credentials: 'same-origin', ...opt };
  if (opt.body && typeof opt.body !== 'string') o.body = JSON.stringify(opt.body);
  let r = await fetch('/api' + path, o);
  for (let i = 1; r.status === 503 && o.method === 'GET' && i < 4; i++) { await new Promise(f => setTimeout(f, 400 * i)); r = await fetch('/api' + path, o); }   // Cloudflare sometimes stops a request at its CPU limit; asked again it answers
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error || r.statusText); return j;
}
function toast(m) { const t = $('#toast'); t.textContent = m; t.hidden = false; clearTimeout(toast.t); toast.t = setTimeout(() => t.hidden = true, 3200); }
const GEM = ['', 'א', 'ב', 'ג', 'ד', 'ה', 'ו', 'ז', 'ח', 'ט'], TENS = ['', 'י', 'כ', 'ל', 'מ', 'נ', 'ס', 'ע', 'פ', 'צ'];
function gem(n) { let s = ''; while (n >= 400) { s += 'ת'; n -= 400; } if (n >= 100) { s += ['', 'ק', 'ר', 'ש'][Math.floor(n / 100)]; n %= 100; } if (n === 15) return s + 'טו'; if (n === 16) return s + 'טז'; return s + TENS[Math.floor(n / 10)] + GEM[n % 10]; }
// ---------- i18n
const I = {
  en: { learn: 'Learn', tanach: 'Tanach', mishna: 'Mishnah', gemara: 'Gemara', chavrusa: 'Chavrusa', search: 'Search', login: 'Log in', logout: 'Log out', commentary: 'Commentary', links: 'Links', notes: 'Notes & Q&A', addnote: 'Add note / question', add: 'Post', cancel: 'Cancel', answer: 'Answer', comment: 'Comment', accept: 'Accept', dup: 'Duplicate?', del: 'Delete', verse: 'Verse', seg: 'Segment' },
  he: { learn: 'לימוד', tanach: 'תנ״ך', mishna: 'משנה', gemara: 'גמרא', chavrusa: 'חברותא', search: 'חיפוש', login: 'התחברות', logout: 'התנתקות', commentary: 'מפרשים', links: 'קישורים', notes: 'הערות ושאלות', addnote: 'הוסף הערה / שאלה', add: 'פרסם', cancel: 'ביטול', answer: 'תשובה', comment: 'תגובה', accept: 'קבל', dup: 'כפילות?', del: 'מחק', verse: 'פסוק', seg: 'קטע' }
};
let lang = localStorage.lang || 'en';
const t = k => I[lang][k] || I.en[k] || k;

// ---------- Hebrew interface: translate visible UI text after each render (data such as book/commentator names stays as is)
const LRI = '⁦', RLI = '⁧', PDI = '⁩';
function heTr(str) {
  const t = str.replace(/\s+/g, ' ').trim(); if (!t || !window.HE) return null;
  let r = HE.E[t]; if (r) return r;
  for (const [re, f] of HE.P) { const m = re.exec(t); if (m) return f(m); }
  return null;
}
const TR_SKIP = 'script,style,#vzdlg,#vzprint,#vzbox,.vzside,#daf,.sg,.cmt,.cs,.cn,.he,.quote,.w';
function trDom(root) {
  root = root || document.body; if (!root || !root.nodeType) return;
  const he = lang === 'he';
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, { acceptNode: n => n.parentElement && !n.parentElement.closest(TR_SKIP) ? 1 : 2 });
  const nodes = []; for (let n; (n = w.nextNode());) nodes.push(n);
  for (const n of nodes) {
    if (n.__en !== undefined) {
      if (!he) { n.nodeValue = n.__en; delete n.__en; delete n.__he; continue; }
      if (n.nodeValue === n.__he) continue;
      delete n.__en; delete n.__he;
    }
    if (!he) continue;
    const r = heTr(n.nodeValue); if (!r) continue;
    const lead = n.nodeValue.match(/^\s*/)[0], trail = n.nodeValue.match(/\s*$/)[0];
    n.__en = n.nodeValue; n.nodeValue = n.__he = lead + r + trail;
  }
  const els = root.querySelectorAll ? [...root.querySelectorAll('[placeholder],[aria-label],[title]'), ...(root.matches && root.matches('[placeholder],[aria-label],[title]') ? [root] : [])] : [];
  for (const e of els) for (const a of ['placeholder', 'aria-label', 'title']) {
    const k = '__en_' + a; if (!e.hasAttribute(a)) continue;
    if (e[k] !== undefined) { if (!he) { e.setAttribute(a, e[k]); delete e[k]; delete e['__he_' + a]; } else if (e.getAttribute(a) !== e['__he_' + a]) { delete e[k]; } else continue; }
    if (!he) continue; const r = heTr(e.getAttribute(a)); if (r) { e[k] = e.getAttribute(a); e['__he_' + a] = r; e.setAttribute(a, r); }
  }
  (root.querySelectorAll ? root.querySelectorAll('input:not([type=checkbox]):not([type=radio]),textarea') : []).forEach(i => { if (!i.hasAttribute('dir')) i.setAttribute('dir', 'auto'); });
}
let trQ = 0;
new MutationObserver(() => { if (lang !== 'he' || trQ) return; trQ = requestAnimationFrame(() => { trQ = 0; trDom(); }); }).observe(document.documentElement, { childList: true, subtree: true });
function setFooter() {
  const f = document.getElementById('ftlic'); if (!f) return;
  if (f.__enHtml === undefined) f.__enHtml = f.innerHTML;
  f.innerHTML = lang === 'he' && window.HE ? HE.FOOT : f.__enHtml;
}
document.addEventListener('click', e => { if (e.target.closest && e.target.closest('[data-fb-btn]')) feedbackModal(); });
function applyLang() { document.documentElement.lang = lang; document.documentElement.dir = lang === 'he' ? 'rtl' : 'ltr'; $$('[data-t]').forEach(e => e.textContent = t(e.dataset.t)); $$('[data-ph]').forEach(e => e.placeholder = t(e.dataset.ph)); setFooter(); trDom(); }
$('#lang').onclick = () => { lang = lang === 'en' ? 'he' : 'en'; localStorage.lang = lang; applyLang(); renderWho(); route(); };
// ---------- works
const rng = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => String(a + i));
const dafs = (first, last) => { const out = []; let n = parseInt(first), side = first.slice(-1); const end = [parseInt(last), last.slice(-1)]; for (;;) { out.push(n + side); if (n === end[0] && side === end[1]) break; if (side === 'a') side = 'b'; else { side = 'a'; n++; } } return out; };
const chapLabel = s => 'פרק ' + gem(+s), dafLabel = s => 'דף ' + gem(parseInt(s)) + (s.endsWith('a') ? ' ע״א' : ' ע״ב');
const WORKS = {
  'tanakh-genesis': { cat: 'Tanakh', group: 'Torah', order: 0, he: 'בראשית (מוישלח ואילך)', en: 'Bereishis, Vayishlach onward', type: 'chumash', secs: rng(32, 50), label: chapLabel, lab2: s => 'Chapter ' + s, num: i => gem(i) },
  'tanakh-exodus': { cat: 'Tanakh', group: 'Torah', order: 1, he: 'שמות', en: 'Shemos', type: 'chumash', targum: true, secs: rng(1, 40), label: chapLabel, lab2: s => 'Chapter ' + s, num: i => gem(i) },
  'mishnah-berakhot': { cat: 'Mishnah', group: 'Seder Zeraim', order: 0, he: 'משנה ברכות', en: 'Mishnah Berakhos', type: 'mishnah', secs: rng(1, 9), label: chapLabel, lab2: s => 'Chapter ' + s, num: i => gem(i) },
  'mishnah-peah': { cat: 'Mishnah', group: 'Seder Zeraim', order: 1, he: 'משנה פאה', en: 'Mishnah Peah', type: 'mishnah', secs: rng(1, 8), label: chapLabel, lab2: s => 'Chapter ' + s, num: i => gem(i) },
  'bavli-berakhot': { cat: 'Talmud', group: 'Seder Zeraim', order: 0, he: 'גמרא ברכות', en: 'Gemara Berakhos', type: 'daf', secs: dafs('2a', '64a'), label: dafLabel, lab2: s => 'Daf ' + s, num: i => i },
  'bavli-shabbat': { cat: 'Talmud', group: 'Seder Moed', order: 1, he: 'גמרא שבת (פרקים א–ד)', en: 'Gemara Shabbos, chapters 1-4', type: 'daf', secs: dafs('2a', '51b'), label: dafLabel, lab2: s => 'Daf ' + s, num: i => i }
};
const ALIAS = { shemos: 'tanakh-exodus', mishnah: 'mishnah-berakhot', gemara: 'bavli-berakhot' }; // old links keep working
const WHO_ORDER = ['Rashi', 'Tosafot', 'Onkelos', 'Ibn Ezra', 'Ramban', 'Rashbam', 'Sforno', 'Or HaChaim', 'Bartenura', 'Rambam', 'Tosafot Yom Tov', 'Ikar Tosafot Yom Tov', 'Rashba', 'Ritva', 'Meiri'];
const whoRank = x => { const i = WHO_ORDER.indexOf(x); return i < 0 ? 100 : i; };
const whoSort = (a, b) => whoRank(a) - whoRank(b) || a.localeCompare(b);
const HEWHO = { 'Netziv (Wikisource)': 'הנצי״ב (ויקיטקסט)', 'Notes of R. S. Buber': 'הערות ר׳ שלמה באבער', 'Commentary of R. Meir Ish Shalom': 'פירוש ר׳ מאיר איש שלום', Rashi: 'רש״י', Onkelos: 'אונקלוס', 'Ibn Ezra': 'אבן עזרא', Ramban: 'רמב״ן', Rashbam: 'רשב״ם', Sforno: 'ספורנו', 'Or HaChaim': 'אור החיים', Bartenura: 'ברטנורא', Rambam: 'רמב״ם', 'Tosafot Yom Tov': 'תוספות יום טוב', 'Ikar Tosafot Yom Tov': 'עיקר תוספות יום טוב', Tosafot: 'תוספות', Rashba: 'רשב״א', Ritva: 'ריטב״א', Meiri: 'מאירי', "Ba'al HaTurim": 'בעל הטורים', "Kitzur Ba'al HaTurim": 'קיצור בעל הטורים', 'Kli Yakar': 'כלי יקר', 'Haamek Davar': 'העמק דבר', 'Harchev Davar': 'הרחב דבר', "Da'at Zekenim": 'דעת זקנים', Malbim: 'מלבי״ם', Radak: 'רד״ק', Shadal: 'שד״ל', 'Saadia Gaon': 'רס״ג', 'Targum Jonathan': 'תרגום יונתן', Boaz: 'בועז', 'Hon Ashir': 'הון עשיר', 'Lechem Shamayim': 'לחם שמים', 'Melekhet Shelomoh': 'מלאכת שלמה', 'Mishnat Eretz Yisrael': 'משנת ארץ ישראל', 'Tiferet Yisrael': 'תפארת ישראל' };
const LEVELS = { student: 'Student', working_man: 'Working man (baal habayis)', avreich: 'Avreich / kollel', talmid_chacham: 'Talmid chacham', rav: 'Rav / posek', rosh_yeshiva: 'Rosh yeshiva' };
const PROS = ['avreich', 'rav', 'talmid_chacham', 'rosh_yeshiva'];
const optLabel = (W, s) => lang === 'he' ? W.label(s) : `${W.lab2(s)} (${RLI}${W.label(s)}${PDI})`;
const secLabel = (w, s) => { w = ALIAS[w] || w; const W = WORKS[w]; return W ? W.he + ' · ' + W.label(s) : w + ' ' + s; };
const ago = ts => { const d = Math.floor(Date.now() / 1000) - ts; return d < 60 ? 'now' : d < 3600 ? Math.floor(d / 60) + 'm' : d < 86400 ? Math.floor(d / 3600) + 'h' : Math.floor(d / 86400) + 'd'; };
// ---------- auth
let ME = null;
async function loadMe() { const was = ME; let u = null; try { u = (await api('/me')).user; } catch { } if (ME === was) ME = u; renderWho(); }   // a login that finished meanwhile wins
function renderWho() {
  const w = $('#who');
  w.innerHTML = ME ? `<a href="#/me">${esc(ME.name)}</a> <span class="pill">${esc(LEVELS[ME.level] || ME.level)}</span> <button class="ghost sm" id="lo">${t('logout')}</button>` : `<button id="li">${t('login')}</button>`;
  if (ME) $('#lo').onclick = async () => { await api('/logout', { method: 'POST', body: {} }); ME = null; renderWho(); route(); };
  else $('#li').onclick = () => authModal();
}
let modalReturnFocus = null;
function modal(html, onclose) {
  const m = $('#modal'); modalReturnFocus = document.activeElement; m.innerHTML = '<div class="dlg" role="dialog" aria-modal="true" tabindex="-1">' + html + '</div>'; m.hidden = false;
  const dlg = m.firstElementChild, hd = $('h2,h3', dlg); if (hd) { hd.id = 'dlgtitle'; dlg.setAttribute('aria-labelledby', 'dlgtitle'); }
  m.onmousedown = e => { if (e.target === m) closeModal(); }; m._onclose = onclose;
  setTimeout(() => { const f = $('input,select,textarea,button', dlg); (f || dlg).focus(); }, 30);
  return dlg;
}
function closeModal() { const m = $('#modal'); m.hidden = true; m.innerHTML = ''; if (modalReturnFocus && modalReturnFocus.focus) try { modalReturnFocus.focus(); } catch { } }
function authModal(msg) {
  return new Promise(res => {
    const d = modal(`<h3>${t('login')} / Register</h3>${msg ? `<p class="err">${esc(msg)}</p>` : ''}
    <div class="row"><label>Name</label><input id="an" autocomplete="username" maxlength="30"></div>
    <div class="row"><label>Passcode</label><input id="ap" type="password" autocomplete="current-password" placeholder="min 6 characters"></div>
    <div class="row"><label>My level</label><select id="al">${Object.entries(LEVELS).map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}</select></div>
    <p class="mut" style="font-size:12px">Level is self-declared (used for labels and "professionals only" notes). New here? Fill all and press Register.</p>
    <div class="row"><button id="alogin">${t('login')}</button><button id="areg" class="ghost">Register</button><span id="aerr" class="err"></span></div>`);
    const go = async (path) => {
      try { const j = await api(path, { body: { name: $('#an', d).value, pin: $('#ap', d).value, level: $('#al', d).value } }); ME = j.user; closeModal(); renderWho(); route(); res(true); }
      catch (e) { $('#aerr', d).textContent = e.message; }
    };
    $('#alogin', d).onclick = () => go('/login'); $('#areg', d).onclick = () => go('/register');
  });
}
async function needLogin() { if (ME) return true; await authModal('Please log in to do that.'); return !!ME; }
// ---------- text rendering
function wrapWords(html, start = 0, cuts = null) {
  const div = document.createElement('div'); div.innerHTML = html; let n = start;
  const walk = document.createTreeWalker(div, NodeFilter.SHOW_TEXT), nodes = []; while (walk.nextNode()) nodes.push(walk.currentNode);
  for (const tn of nodes) {
    const frag = document.createDocumentFragment();
    for (const part of tn.nodeValue.split(/(\s+)/)) {
      if (!part) continue;
      if (/^\s+$/.test(part)) { frag.append(' '); continue; }
      const sp = document.createElement('span'); sp.className = 'w'; sp.dataset.w = n;
      if (cuts) { let c = 0; for (let q = 0; q < cuts.length; q++) if (cuts[q] <= n) c = q; sp.dataset.cl = c; if (c > 0 && cuts[c] === n) sp.className = 'w cs0'; }
      n++;
      if (part === '{פ}' || part === '{ס}') { sp.className = 'w ' + (part === '{פ}' ? 'pet' : 'set'); sp.textContent = part[1]; } else sp.textContent = part;
      frag.append(sp);
    }
    tn.replaceWith(frag);
  }
  return { html: div.innerHTML, next: n };
}

// ---------- dibur hamatchil (opening words) in bold, validated against the base text
const DH_WHO = new Set(['Rashi', 'Tosafot', 'Rashbam', 'Ibn Ezra', 'Or HaChaim', 'Sforno', 'Bartenura', 'Ikar Tosafot Yom Tov', 'Tosafot Yom Tov', 'Rashba', 'Ritva']);
const hnorm = s => s.replace(/<[^>]+>/g, ' ').replace(/[֑-ׇ]/g, '').replace(/[־]/g, ' ').replace(/[׳״'"“”‘’.,;:!?()\[\]{}–—-]/g, ' ').replace(/\s+/g, ' ').trim();
const stripPre = w => w.replace(/^[ובהלכמש]{1,2}(?=.{3,})/, '');
function baseWords() {
  if (S._bw) return S._bw;
  const set = new Set(); S.data.segments.forEach(sg => hnorm(sg.he).split(' ').forEach(w => { if (w) { set.add(w); set.add(stripPre(w)); } }));
  return S._bw = set;
}
function dhMatch(dhWords, base) {
  let ok = 0, n = 0;
  for (const w of dhWords) {
    if (w === 'וכו' || w === 'וגו' || w === 'כו') continue; n++;
    if (base.has(w) || base.has(stripPre(w))) ok++;
  }
  return n > 0 && ok / n >= 0.6;
}
function dhBold(html, who) {
  if (!DH_WHO.has(who) || /<b[ >]/i.test(html.slice(0, 200))) return html;
  const m = html.match(/^(\s*(?:\([^)]{1,4}\)\s*)?)([^<]{2,160}?)(\s[–—-]\s|[.:](?=\s|$))/);
  if (!m) return html;
  const words = hnorm(m[2]).split(' ').filter(Boolean);
  if (!words.length || words.length > 12 || !dhMatch(words, baseWords())) return html;
  return m[1] + '<b class="dh">' + m[2] + '</b>' + html.slice(m[1].length + m[2].length);
}

// ---------- word-level link: click a bold dibur hamatchil to highlight the exact words it quotes in the base text
function highlightDh(dhEl) {
  if (!window.CSS || !CSS.highlights || typeof Highlight === 'undefined') return;
  CSS.highlights.delete('dhlink');
  const dh = hnorm(dhEl.textContent).split(' ').filter(w => w && !['וכו', 'וגו', 'כו'].includes(w));
  if (!dh.length) return;
  const cs = dhEl.closest('[data-idx]'); const idx = cs ? cs.dataset.idx : S.sel;
  const root = $(`.sg[data-idx="${idx}"]`) || $('#app'); if (!root) return;
  const toks = [], walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  for (let n; (n = walker.nextNode());) { if (n.parentElement.closest('.vn,sup,.star')) continue; const re = /\S+/g; let m; while ((m = re.exec(n.nodeValue))) { const nw = hnorm(m[0]); if (nw) toks.push({ n, a: m.index, b: m.index + m[0].length, w: nw }); } }
  const eq = (x, y) => x === y || stripPre(x) === stripPre(y);
  let best = -1, bi = -1;
  for (let i = 0; i + dh.length <= toks.length + 0; i++) { let sc = 0; for (let k = 0; k < dh.length; k++) if (eq(toks[i + k].w, dh[k])) sc++; if (sc > best) { best = sc; bi = i; } }
  if (bi < 0 || best / dh.length < 0.6) return;
  const a = toks[bi], z = toks[bi + dh.length - 1], r = new Range(); r.setStart(a.n, a.a); r.setEnd(z.n, z.b);
  CSS.highlights.set('dhlink', new Highlight(r));
  a.n.parentElement.scrollIntoView({ block: 'nearest' });
}
document.addEventListener('click', e => { const d = e.target.closest && e.target.closest('b.dh'); if (d) highlightDh(d); else if (window.CSS && CSS.highlights && !e.target.closest('.sg')) CSS.highlights.delete('dhlink'); });

// ---------- catalog: the list of books comes from R2 (catalog.json); the six built-in books are the fallback
const HEGROUP = { 'Acharonim on Tanakh': 'אחרונים על התנ״ך', 'Netziv (Wikisource)': 'הנצי״ב (ויקיטקסט)', 'Mikra Mevoar': 'מקרא מבואר', 'Kaufmann manuscript': 'כתב יד קאופמן', 'Megillat Taanit': 'מגילת תענית', Dictionaries: 'מילונים', 'Encyclopedic Works': 'ספרי עזר', Torah: 'תורה', Prophets: 'נביאים', Writings: 'כתובים', 'Seder Zeraim': 'סדר זרעים', 'Seder Moed': 'סדר מועד', 'Seder Nashim': 'סדר נשים', 'Seder Nezikin': 'סדר נזיקין', 'Seder Kodashim': 'סדר קדשים', 'Seder Tahorot': 'סדר טהרות', 'Mefarshim': 'מפרשים', 'Mishneh Torah Commentaries': 'מפרשי משנה תורה', 'Halakhah Rishonim': 'הלכה – ראשונים', 'Shulchan Arukh Commentaries': 'מפרשי השולחן ערוך', 'Rishonim': 'ראשונים', 'Midrash Aggadah': 'מדרש אגדה', 'Halakhah Acharonim': 'הלכה – אחרונים', 'Peninei Halakhah': 'פניני הלכה', 'Commentaries': 'מפרשים', 'Halakhah (other)': 'הלכה (אחר)', 'Minor Tractates': 'מסכתות קטנות', 'Rif (Wikisource)': 'רי״ף (ויקיטקסט)', 'Abarbanel (Wikisource)': 'אברבנאל (ויקיטקסט)', 'Ibn Ezra (Wikisource)': 'אבן עזרא (ויקיטקסט)', 'Halakhah Commentaries': 'מפרשי ההלכה', 'Rishonim halakhah': 'הלכה – ראשונים', 'Modern Halakhah': 'הלכה בת זמננו', 'Sifrei Mitzvot': 'ספרי מצוות', 'Tur Commentaries': 'מפרשי הטור', 'Midrash Rabbah': 'מדרש רבה', 'Ramban (Wikisource)': 'רמב״ן (ויקיטקסט)', 'Tur': 'טור', 'Midrash Halakhah': 'מדרש הלכה', 'Guides': 'מדריכים', 'Acharonim halakhah': 'הלכה – אחרונים', 'Breslov': 'ברסלב', 'Midrash commentary': 'מפרשי המדרש', 'archive.org scans': 'סריקות מ־archive.org', 'Acharonim responsa': 'שו״ת אחרונים', 'Rishonim musar': 'מוסר ראשונים', 'Rav Kook': 'הרב קוק', 'Rambam': 'רמב״ם', 'Piyyut': 'פיוט', 'Rabbeinu Bachya (Wikisource)': 'רבנו בחיי (ויקיטקסט)', 'Rishonim responsa': 'שו״ת ראשונים', 'Rashbam (Wikisource)': 'רשב״ם (ויקיטקסט)' };
const CAT_TITLES = { Tanakh: 'Tanach · תנ״ך', Mishnah: 'Mishnah · משנה', Talmud: 'Gemara · גמרא', Yerushalmi: 'Yerushalmi · ירושלמי', Tosefta: 'Tosefta · תוספתא', Midrash: 'Midrash · מדרש', Halakhah: 'Halakhah · הלכה', Kabbalah: 'Kabbalah · קבלה', Chasidut: 'Chasidut · חסידות', Musar: 'Musar · מוסר', Liturgy: 'Liturgy · תפילה', Reference: 'Reference · מילונים וספרי עזר' };
const LIB = () => Object.entries(WORKS).filter(([, w]) => !w.hid); // the books of the chosen version (public/versions.js); w.hid = left out by "Lean", still openable from a link
function catList() { const seen = []; for (const [, w] of LIB()) if (!seen.includes(w.cat)) seen.push(w.cat); const base = ['Tanakh', 'Mishnah', 'Talmud']; return [...base.filter(c => seen.includes(c)), ...seen.filter(c => !base.includes(c))].map(c => [c, CAT_TITLES[c] || c]); }
let HIER = {};
async function loadCatalog(fresh) {
  try { HIER = await (await fetch('/hier.json')).json(); } catch { HIER = {}; }
  try {
    let r; for (let i = 0; i < 4; i++) { r = await fetch('/api/catalog', fresh ? { cache: 'reload' } : {}).catch(() => null); if (r && r.ok) break; await new Promise(z => setTimeout(z, 400 * (i + 1))); }
    const cat = await r.json(); if (!cat.books || !cat.books.length) return;
    for (const k of Object.keys(WORKS)) delete WORKS[k];
    for (const b of cat.books) {
      if (PROFILE.bookOut(b.id)) continue;
      const daf = b.type === 'daf';
      WORKS[b.id] = { cat: b.cat, group: b.group, order: b.order, photo: b.photo, orig: b.orig, partial: b.partial, he: (daf ? 'גמרא ' : '') + b.he + (b.photo ? ' (צילום)' : ''), en: (daf ? 'Gemara ' : '') + b.title + (b.photo ? ' (photos)' : ''), type: b.type, secs: b.secs,
        label: daf ? dafLabel : (s => { const r = b.secLabels && b.secLabels[s] != null ? String(b.secLabels[s]).trim() : s; return /[A-Za-z\u0590-\u05FF]/.test(r) ? r : (b.secWord || 'פרק') + ' ' + (/^\d+$/.test(r) ? gem(+r) : r); }), lab2: daf ? (s => 'Daf ' + s) : (s => { const r = b.secLabels && b.secLabels[s] != null ? String(b.secLabels[s]).trim() : s; return /[A-Za-z\u0590-\u05FF]/.test(r) ? r : (b.secWordEn || 'Chapter') + ' ' + r; }), num: daf ? (i => i) : (i => gem(i)), targum: b.id === 'tanakh-exodus', commentaries: b.commentaries, secLabels: b.secLabels, hid: !PROFILE.inLean(b) };
    }
  } catch { /* keep the built-in books */ }
}

// ---------- hierarchy: family > group > sub-group > book (> chapter), from Sefaria's table of contents (hier.json)
const shortHe = w => w.he.replace(/^גמרא /, '').replace(/^משנה (?!תורה)/, '').replace(/^משנה תורה, /, '');
const shortEn = w => w.en.replace(/^Gemara /, '').replace(/^Mishneh Torah, /, '');
const pathOf = (id, w) => { const h = HIER[id]; if (h && h.length) return h.map(([en, he]) => ({ en, he })); return (w.group || '').split(' / ').filter(Boolean).map(g => ({ en: g, he: HEGROUP[g] || '' })); };
function treeOf(cat) {
  const root = { kids: new Map(), books: [], ord: 1e9 };
  for (const [id, w] of LIB()) if (w.cat === cat) {
    let n = root; for (const p of pathOf(id, w)) { if (!n.kids.has(p.en)) n.kids.set(p.en, { en: p.en, he: p.he, kids: new Map(), books: [], ord: 1e9 }); n = n.kids.get(p.en); }
    n.books.push([id, w]);
  }
  const fin = n => { n.books.sort((a, b) => (a[1].order ?? 0) - (b[1].order ?? 0)); let o = n.books.length ? n.books[0][1].order ?? 0 : 1e9; for (const k of n.kids.values()) o = Math.min(o, fin(k)); n.ord = o; n.list = [...n.kids.values()].sort((a, b) => a.ord - b.ord); return o; };
  fin(root); return root;
}
const countBooks = n => n.books.length + n.list.reduce((a, k) => a + countBooks(k), 0);
const nodeName = n => lang === 'he' ? (n.he || n.en) : (n.en + (n.he && n.he !== n.en ? ' · ' + n.he : ''));
const bookChip = ([id, w]) => `<a class="chip" data-q="${esc((w.he + ' ' + w.en).toLowerCase())}" href="#/read/${id}/${w.secs[0]}">${esc(shortHe(w))}</a>`;
function nodeHTML(n, depth) {
  let out = '';
  if (n.books.length) out += `<div class="chips">${n.books.map(bookChip).join('')}</div>`;
  for (const k of n.list) {
    if (!k.list.length) out += `<div class="grpbox"><div class="mut grplabel">${esc(nodeName(k))}</div><div class="chips">${k.books.map(bookChip).join('')}</div></div>`;
    else out += `<details class="sub d${depth}" ${depth === 0 && countBooks(k) <= 40 ? 'open' : ''}><summary>${esc(nodeName(k))} <span class="count">${countBooks(k)}</span></summary>${nodeHTML(k, depth + 1)}</details>`;
  }
  return out;
}
function booksByCat() {
  const out = {}; for (const [id, w] of LIB()) { ((out[w.cat] = out[w.cat] || {})[w.group] = out[w.cat][w.group] || []).push([id, w]); }
  for (const c of Object.values(out)) for (const g of Object.values(c)) g.sort((a, b) => a[1].order - b[1].order);
  return out;
}
// ---------- the five chumashim by parsha: [hebrew, english, chapter, verse]
const PARSHIYOT = {
  'tanakh-genesis': [['בראשית', 'Bereshit', 1, 1], ['נח', 'Noach', 6, 9], ['לך לך', 'Lech Lecha', 12, 1], ['וירא', 'Vayera', 18, 1], ['חיי שרה', 'Chayei Sara', 23, 1], ['תולדות', 'Toldot', 25, 19], ['ויצא', 'Vayetze', 28, 10], ['וישלח', 'Vayishlach', 32, 4], ['וישב', 'Vayeshev', 37, 1], ['מקץ', 'Miketz', 41, 1], ['ויגש', 'Vayigash', 44, 18], ['ויחי', 'Vayechi', 47, 28]],
  'tanakh-exodus': [['שמות', 'Shemot', 1, 1], ['וארא', 'Vaera', 6, 2], ['בא', 'Bo', 10, 1], ['בשלח', 'Beshalach', 13, 17], ['יתרו', 'Yitro', 18, 1], ['משפטים', 'Mishpatim', 21, 1], ['תרומה', 'Terumah', 25, 1], ['תצוה', 'Tetzaveh', 27, 20], ['כי תשא', 'Ki Tisa', 30, 11], ['ויקהל', 'Vayakhel', 35, 1], ['פקודי', 'Pekudei', 38, 21]],
  'tanakh-leviticus': [['ויקרא', 'Vayikra', 1, 1], ['צו', 'Tzav', 6, 1], ['שמיני', 'Shemini', 9, 1], ['תזריע', 'Tazria', 12, 1], ['מצורע', 'Metzora', 14, 1], ['אחרי מות', 'Acharei Mot', 16, 1], ['קדושים', 'Kedoshim', 19, 1], ['אמור', 'Emor', 21, 1], ['בהר', 'Behar', 25, 1], ['בחוקותי', 'Bechukotai', 26, 3]],
  'tanakh-numbers': [['במדבר', 'Bamidbar', 1, 1], ['נשא', 'Naso', 4, 21], ['בהעלותך', 'Behaalotecha', 8, 1], ['שלח', 'Shelach', 13, 1], ['קרח', 'Korach', 16, 1], ['חקת', 'Chukat', 19, 1], ['בלק', 'Balak', 22, 2], ['פינחס', 'Pinchas', 25, 10], ['מטות', 'Matot', 30, 2], ['מסעי', 'Masei', 33, 1]],
  'tanakh-deuteronomy': [['דברים', 'Devarim', 1, 1], ['ואתחנן', 'Vaetchanan', 3, 23], ['עקב', 'Ekev', 7, 12], ['ראה', 'Reeh', 11, 26], ['שופטים', 'Shoftim', 16, 18], ['כי תצא', 'Ki Tetze', 21, 10], ['כי תבוא', 'Ki Tavo', 26, 1], ['נצבים', 'Nitzavim', 29, 9], ['וילך', 'Vayelech', 31, 1], ['האזינו', 'Haazinu', 32, 1], ['וזאת הברכה', 'Vezot Haberacha', 33, 1]]
};
// nested "Learn" menu: category > group (e.g. Torah / a seder) > book > (for chumash) parsha. Columns open as you hover, focus or tap.
let MENU = [], menuPath = [];
function menuTree() {
  const bc = booksByCat();
  const book = ([id, w]) => {
    const he = shortHe(w), href = `#/read/${id}/${w.secs[0]}`;
    if (PARSHIYOT[id]) return { label: he, sub: shortEn(w), kids: () => [{ label: 'כל הספר · Whole book', href }, ...PARSHIYOT[id].map(([h, e, ch, v]) => ({ label: h, sub: e, href: `#/read/${id}/${ch}/${v}` }))] };
    if (w.type !== 'daf' && w.secs.length > 1 && w.secs.length <= 90) return { label: he, sub: shortEn(w), kids: () => [{ label: 'כל הספר · Whole book', href }, ...w.secs.map(sc => ({ label: w.label(sc), href: `#/read/${id}/${encodeURIComponent(sc)}` }))] };
    return { label: he, href };
  };
  const conv = n => [...n.list.map(k => ({ label: k.he || k.en, sub: k.he ? k.en : '', kids: () => conv(k) })), ...n.books.map(book)];
  return catList().filter(([c]) => bc[c]).map(([c, title]) => ({ label: title, kids: () => conv(treeOf(c)) }));
}
function menuRender() {
  const drop = $('.menu .drop'); if (!drop) return;
  const ae = document.activeElement && drop.contains(document.activeElement) ? document.activeElement : null, fc = ae && ae.dataset ? [ae.dataset.c, ae.dataset.k] : null, sc = [...drop.querySelectorAll('.mcol')].map(x => x.scrollTop);
  const cols = [MENU]; let cur = MENU;
  for (const i of menuPath) { const it = cur[i]; if (it && it.kids) { if (typeof it.kids === 'function') it.kids = it.kids(); cols.push(it.kids); cur = it.kids; } else break; }
  drop.innerHTML = cols.map((items, ci) => `<div class="mcol" data-c="${ci}">${items.map((it, k) => it.href ? `<a class="mi" href="${it.href}" data-c="${ci}" data-k="${k}">${esc(it.label)}${it.sub ? ` <small>${esc(it.sub)}</small>` : ''}</a>` : `<button type="button" class="mi has ${menuPath[ci] === k ? 'on' : ''}" data-c="${ci}" data-k="${k}" aria-expanded="${menuPath[ci] === k}">${esc(it.label)}${it.sub ? ` <small>${esc(it.sub)}</small>` : ''} <span class="arr" aria-hidden="true">▸</span></button>`).join('')}</div>`).join('');
  drop.querySelectorAll('.mcol').forEach((x, i) => { if (sc[i]) x.scrollTop = sc[i]; });
  if (fc) { const t = drop.querySelector(`.mi[data-c="${fc[0]}"][data-k="${fc[1]}"]`); if (t) t.focus({ preventScroll: true }); }
}
function buildMenu() {
  const drop = $('.menu .drop'); if (!drop) return;
  MENU = menuTree(); menuPath = []; menuRender();
  if (drop._bound) return; drop._bound = true;
  const open = el => { const c = +el.dataset.c, k = +el.dataset.k; if (el.tagName === 'A') { menuPath = menuPath.slice(0, c); } else if (menuPath[c] !== k || menuPath.length !== c + 1) { menuPath = menuPath.slice(0, c).concat(k); } else return; menuRender(); const n = drop.querySelector(`.mcol[data-c="${c + 1}"]`); if (n && el.matches(':focus')) { } };
  drop.addEventListener('mouseover', e => { const el = e.target.closest('.mi'); if (el && el.classList.contains('has')) open(el); });
  drop.addEventListener('focusin', e => { const el = e.target.closest('.mi'); if (el && el.classList.contains('has')) open(el); });
  drop.addEventListener('click', e => { const el = e.target.closest('.mi'); if (!el) return; if (el.tagName === 'A') { document.activeElement && document.activeElement.blur(); return; } open(el); });
  drop.addEventListener('keydown', e => { const el = e.target.closest('.mi'); if (!el) return; const c = +el.dataset.c, k = +el.dataset.k;
    const go = (cc, kk) => { const t = drop.querySelector(`.mi[data-c="${cc}"][data-k="${kk}"]`); if (t) { t.focus(); e.preventDefault(); } };
    if (e.key === 'ArrowDown') go(c, k + 1); else if (e.key === 'ArrowUp') go(c, k - 1);
    else if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { if (el.classList.contains('has')) { open(el); go(c + 1, 0); } }
    if (e.key === 'ArrowLeft' && c > 0) { go(c - 1, menuPath[c - 1] ?? 0); } });
}
const layoutsLoaded = {};
async function ensureLayouts(work) {
  if (layoutsLoaded[work]) return; layoutsLoaded[work] = 1;
  try { const l = await (await fetch('/api/layouts?work=' + work)).json(); window.DAF_LAYOUTS = Object.assign(window.DAF_LAYOUTS || {}, l); } catch { }
}


// ---------- connections (links) from R2: links/<book>/<sec>.json and linksin/<book>/<sec>.json
const LINK_TYPES = [['quotation', 'Quotations (pesukim, mishnayos, gemara)'], ['parallel', 'Parallel sources'], ['halakhah', 'Halakhah'], ['midrash', 'Midrash'], ['commentary', 'Commentary in other works'], ['suggested', 'Suggested connections']];
function linkTarget(t) {
  if (!t) return null;
  if (t.work && WORKS[ALIAS[t.work] || t.work]) { const id = ALIAS[t.work] || t.work; return { href: `#/read/${id}/${t.sec}${t.idx ? '/' + t.idx : ''}`, label: secLabel(id, t.sec) + (t.idx ? ' · ' + t.idx : ''), site: true }; }
  if (t.sefaria) return { href: 'https://www.sefaria.org/' + encodeURIComponent(t.sefaria.replace(/ /g, '_')) + '?lang=he', label: t.sefaria.length > 64 ? t.sefaria.slice(0, 62) + '…' : t.sefaria, site: false };
  return t.work ? { href: null, label: `${t.work} ${t.sec || ''}${t.idx ? ':' + t.idx : ''}`, site: false } : null;
}
function renderLinksTab(tb, sel) {
  const L = S.links || { links: [], incoming: [] }, noise = l => { const s = (l.to && l.to.sefaria) || (l.from && l.from.sefaria) || ''; return /Dictionary|Jastrow|Footnotes to the English|Lexicon|Klein Dictionary/i.test(s); }, okc = l => (l.confidence ?? 1) >= 0.6 && !noise(l);
  const mine = L.links.filter(l => (l.from && (l.from.idx || 0)) === sel && okc(l));
  const inc = L.incoming.filter(l => ((l.to && l.to.idx) || 0) === sel && okc(l)).map(l => ({ ...l, _inc: true, _tgt: l.from }));
  const all = [...mine.map(l => ({ ...l, _tgt: l.to })), ...inc];
  if (!all.length) return false;
  tb.insertAdjacentHTML('beforeend', '<p class="mut" style="font-size:12px">Connections from Sefaria\'s official links and from word-matching. “auto” = found by matching, not yet reviewed. ← marks a connection that points TO this line from elsewhere.</p>');
  for (const [type, title] of LINK_TYPES) {
    const items = all.filter(l => l.type === type); if (!items.length) continue;
    items.sort((a, b) => (linkTarget(b._tgt)?.site ? 1 : 0) - (linkTarget(a._tgt)?.site ? 1 : 0) || (b.confidence || 0) - (a.confidence || 0));
    const box = h(`<div><div class="xcat">${title} <span class="mut">(${items.length})</span></div><div class="chipbox"></div></div>`), cb = $('.chipbox', box);
    items.forEach((l, i) => {
      const g = linkTarget(l._tgt); if (!g) return;
      const tag = (l.source === 'model' ? ' <i class="mut">suggested</i>' : (l.source === 'string-match' ? ' <i class="mut">auto</i>' : '')) + (l._inc ? ' ←' : '');
      const el = g.href ? `<a class="xi ${g.site ? 'site' : ''}" ${g.site ? '' : 'target="_blank" rel="noopener"'} href="${esc(g.href)}" title="${esc(l.note || '')}">${esc(g.label)}${tag}</a>` : `<span class="xi" title="${esc(l.note || '')}">${esc(g.label)}${tag}</span>`;
      const node = h(el); if (i >= 14) node.hidden = true; cb.append(node);
    });
    if (items.length > 14) { const more = h(`<button class="ghost sm">show all ${items.length}</button>`); more.onclick = () => { $$('a,span', cb).forEach(x => x.hidden = false); more.remove(); }; box.append(more); }
    tb.append(box);
  }
  tb.onclick = peekLink;
  return true;
}
// one connected paragraph shown in place, without leaving the page (first click); its title opens the full page
async function peekLink(e) {
  const a = e.target.closest('a.xi.site'); if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
  const m = /^#\/read\/([^/]+)\/([^/]+)(?:\/(\d+))?/.exec(a.getAttribute('href')); if (!m) return; e.preventDefault();
  const box = a.closest('.chipbox'), old = $('.peek', box); if (old) { const same = old._a === a; old.remove(); if (same) return; }
  const d = h('<div class="peek"><p class="mut">…</p></div>'); d._a = a; box.append(d);
  try {
    let j = await api(`/section?work=${m[1]}&sec=${m[2]}`); j = await PROFILE.section(m[1], decodeURIComponent(m[2]), j);
    const at = +(m[3] || 0), sg = at ? j.segments.filter(s => s.idx === at) : j.segments.slice(0, 2);
    d.innerHTML = `<a class="pkt" href="${esc(a.getAttribute('href'))}">${esc(secLabel(m[1], decodeURIComponent(m[2])))}${at ? ' · ' + at : ''} ↗</a><div class="he pkx">${sg.map(s => stripT(s.he)).join('<br>') || '—'}</div>`;
  } catch (x) { d.innerHTML = `<p class="mut">${esc(x.message)}</p>`; }
}


// ---------- preferences, theme, text flags
const pref = { get: (k, d) => { try { const v = localStorage.getItem('p:' + k); return v == null ? d : JSON.parse(v); } catch { return d; } }, set: (k, v) => { try { localStorage.setItem('p:' + k, JSON.stringify(v)); } catch { } } };

// ---------- graphics: line icons, hero art, library tiles, command palette, reading progress
const ICONS = {
  tanakh: '<path d="M5 4v16M19 4v16"/><circle cx="5" cy="4" r="1.4"/><circle cx="5" cy="20" r="1.4"/><circle cx="19" cy="4" r="1.4"/><circle cx="19" cy="20" r="1.4"/><path d="M5 7.5h14M5 16.5h14M8.5 11h7M8.5 13.5h7"/>',
  mishnah: '<path d="M12 6c-2-1.5-5-2-8-1.5v13c3-.5 6 0 8 1.5 2-1.5 5-2 8-1.5v-13c-3-.5-6 0-8 1.5z"/><path d="M12 6v13"/>',
  gemara: '<rect x="4" y="3" width="16" height="18" rx="2"/><rect x="9" y="7" width="6" height="10"/><path d="M6.5 6.5h1M6.5 9.5h1M6.5 12.5h1M16.5 6.5h1M16.5 9.5h1M16.5 12.5h1"/>',
  yerushalmi: '<path d="M4 20V10l8-6 8 6v10"/><path d="M9 20v-5a3 3 0 0 1 6 0v5"/><path d="M3 20h18"/>',
  tosefta: '<path d="M6 3h11a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H6z"/><path d="M6 3v18"/><path d="M13 3v8l2-1.5 2 1.5V3"/>',
  midrash: '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M18 16l.7 1.8 1.8.7-1.8.7L18 21l-.7-1.8-1.8-.7 1.8-.7z"/>',
  halakhah: '<path d="M12 4v16M7 20h10M5 7h14"/><path d="M5 7l-3 7a3.5 3.5 0 0 0 6 0z"/><path d="M19 7l-3 7a3.5 3.5 0 0 0 6 0z"/>',
  responsa: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 7 9-7"/>',
  musar: '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
  chasidut: '<path d="M12 3c1 3 5 5 5 10a5 5 0 0 1-10 0c0-2 1-3 2-4 .5 1 1 1.5 2 1.5C11 8 11 5 12 3z"/>',
  kabbalah: '<circle cx="12" cy="4.5" r="1.8"/><circle cx="7" cy="9" r="1.8"/><circle cx="17" cy="9" r="1.8"/><circle cx="12" cy="13" r="1.8"/><circle cx="7" cy="17" r="1.8"/><circle cx="17" cy="17" r="1.8"/><circle cx="12" cy="20.5" r="1.8"/><path d="M12 6.3l-4 2M12 6.3l4 2M8.5 10l3 2M15.5 10l-3 2M12 14.8l-4 2M12 14.8l4 2M8.8 18.4l2 1.2M15.2 18.4l-2 1.2"/>',
  thought: '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>',
  liturgy: '<path d="M12 3c.8 1.6 2 2.3 2 3.8a2 2 0 0 1-4 0C10 5.3 11.2 4.6 12 3z"/><rect x="9" y="10" width="6" height="11" rx="1"/>',
  temple: '<path d="M3 20h18M4 8l8-4 8 4M6 8v10M10 8v10M14 8v10M18 8v10"/>',
  search: '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l5 5"/>',
  star: '<path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.9L12 16.9 6.8 19.7l1-5.9L3.5 9.7l5.9-.8z"/>',
  chat: '<path d="M4 5h16v11H9l-5 4z"/>',
  sliders: '<path d="M4 7h10M18 7h2M4 17h2M10 17h10"/><circle cx="16" cy="7" r="2"/><circle cx="8" cy="17" r="2"/>',
  panel: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M15 4v16"/>',
  jump: '<path d="M5 12h14M13 6l6 6-6 6"/>'
};
const FAMILY_ICON = { Tanakh: 'tanakh', Mishnah: 'mishnah', Talmud: 'gemara', Yerushalmi: 'yerushalmi', Tosefta: 'tosefta', Midrash: 'midrash', Halakhah: 'halakhah', Responsa: 'responsa', Musar: 'musar', Chasidut: 'chasidut', Kabbalah: 'kabbalah', 'Jewish Thought': 'thought', Liturgy: 'liturgy', 'Second Temple': 'temple' };
const FAMILY_DESC = { Tanakh: 'Torah · Prophets · Writings', Mishnah: 'The six orders', Talmud: 'Bavli · with all mefarshim', Yerushalmi: 'The Talmud of the Land of Israel', Tosefta: 'Beraitot of the Tannaim', Midrash: 'Rabbah · Aggadah · Halakhah', Halakhah: 'Rambam · Shulchan Arukh · Tur', Responsa: 'Geonim · Rishonim · Acharonim', Musar: 'Character and growth', Chasidut: 'Breslov · Chabad · and more', Kabbalah: 'Zohar · Arizal · Ramchal', 'Jewish Thought': 'Philosophy and hashkafa', Liturgy: 'Siddur · Haggadah · Piyutim', 'Second Temple': 'Apocrypha · Philo · Josephus' };
const ico = (n, cls) => `<svg class="ic ${cls || ''}" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${ICONS[n] || ''}</svg>`;
const HERO_ART = `<div class="heroart" aria-hidden="true">
 <svg class="art art-royal" viewBox="0 0 220 150" width="220" height="150"><defs><linearGradient id="gA" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7fa2ff"/><stop offset="1" stop-color="#1b3a8a"/></linearGradient><linearGradient id="gB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c9d9ff"/><stop offset="1" stop-color="#3556b8"/></linearGradient><linearGradient id="gC" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2447a8"/><stop offset="1" stop-color="#0f1f5c"/></linearGradient><linearGradient id="gG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6e3a1"/><stop offset="1" stop-color="#b98a1c"/></linearGradient></defs>
  <g transform="translate(110 78)"><polygon points="-52,-18 -30,-48 30,-48 52,-18 0,50" fill="url(#gA)"/><polygon points="-52,-18 -22,-18 0,50" fill="url(#gC)"/><polygon points="52,-18 22,-18 0,50" fill="#16308a" opacity=".85"/><polygon points="-22,-18 22,-18 0,50" fill="url(#gB)" opacity=".9"/><polygon points="-30,-48 -22,-18 -52,-18" fill="#9db8ff"/><polygon points="30,-48 22,-18 52,-18" fill="#6f8fe6"/><polygon points="-30,-48 30,-48 22,-18 -22,-18" fill="#d6e2ff"/><polyline points="-52,-18 -22,-18 0,50 22,-18 52,-18" fill="none" stroke="url(#gG)" stroke-width="2" stroke-linejoin="round"/><polygon points="-52,-18 -30,-48 30,-48 52,-18" fill="none" stroke="url(#gG)" stroke-width="2.4" stroke-linejoin="round"/></g>
  <g fill="url(#gG)"><path class="tw t1" d="M28 36l3 8 8 3-8 3-3 8-3-8-8-3 8-3z"/><path class="tw t2" d="M190 30l2.4 6.4 6.4 2.4-6.4 2.4-2.4 6.4-2.4-6.4-6.4-2.4 6.4-2.4z"/><path class="tw t3" d="M178 118l2 5 5 2-5 2-2 5-2-5-5-2 5-2z"/><path class="tw t2" d="M38 112l1.8 4.6 4.6 1.8-4.6 1.8-1.8 4.6-1.8-4.6-4.6-1.8 4.6-1.8z"/></g></svg>
 <svg class="art art-family" viewBox="0 0 240 150" width="240" height="150"><defs><radialGradient id="fL" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffe3a0" stop-opacity=".95"/><stop offset="1" stop-color="#ffe3a0" stop-opacity="0"/></radialGradient></defs>
  <circle cx="120" cy="38" r="62" fill="url(#fL)"/><path d="M120 0v22" stroke="#8a5a2a" stroke-width="2"/><path d="M104 36a16 16 0 0 1 32 0z" fill="#d89a2b"/><rect x="108" y="36" width="24" height="5" rx="2" fill="#c4532f"/>
  <rect x="20" y="124" width="200" height="8" rx="4" fill="#b9825a"/><rect x="34" y="132" width="8" height="14" fill="#9a6a44"/><rect x="198" y="132" width="8" height="14" fill="#9a6a44"/>
  <g><rect x="56" y="100" width="72" height="12" rx="3" fill="#c4532f"/><rect x="62" y="88" width="62" height="12" rx="3" fill="#d89a2b"/><rect x="52" y="76" width="68" height="12" rx="3" fill="#4f6b2f"/><rect x="58" y="112" width="70" height="12" rx="3" fill="#8f3320"/><path d="M62 94h50M58 106h56M64 82h44" stroke="#fff6ea" stroke-opacity=".5" stroke-width="1.2"/></g>
  <g transform="translate(160 96)"><path d="M0 8h30v12a10 10 0 0 1-10 10H10A10 10 0 0 1 0 20z" fill="#fffdf9" stroke="#b4472a" stroke-width="2"/><path d="M30 12h4a5 5 0 0 1 0 10h-4" fill="none" stroke="#b4472a" stroke-width="2"/><path class="steam s1" d="M8 2c-3-3 3-5 0-8" fill="none" stroke="#b9825a" stroke-width="1.6" stroke-linecap="round"/><path class="steam s2" d="M18 2c-3-3 3-5 0-8" fill="none" stroke="#b9825a" stroke-width="1.6" stroke-linecap="round"/></g>
  <g transform="translate(196 96)"><path d="M6 28h22l-3 -14H9z" fill="#c4532f"/><path d="M17 14c-8-2-12-9-10-16 8 0 12 6 10 16z" fill="#4f6b2f"/><path d="M17 14c8-3 12-9 10-15-8 0-12 6-10 15z" fill="#6f8f45"/></g></svg>
 <svg class="art art-classic" viewBox="0 0 220 150" width="220" height="150"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" opacity=".55"><path d="M20 130V70a30 30 0 0 1 60 0v60M80 130V90a30 30 0 0 1 60 0v40M140 130V70a30 30 0 0 1 60 0v60"/><path d="M10 130h200"/><path d="M50 40v10M110 60v10M170 40v10"/></g></svg>
</div>`;
function libraryTiles(bc) {
  return `<section class="library" aria-label="Library"><h2 class="sech">${lang === 'he' ? 'הספרייה' : 'Library'}</h2><div class="libgrid">${catList().filter(([c]) => bc[c]).map(([c, title]) => { const n = Object.values(bc[c]).reduce((a, l) => a + l.length, 0); const parts = String(title).split(' · '); return `<button class="libtile" data-cat="${esc(c)}"><span class="libic">${ico(FAMILY_ICON[c] || 'mishnah')}</span><span class="libtx"><b>${esc(lang === 'he' ? (parts[1] || parts[0]) : parts[0])}</b><small>${esc(FAMILY_DESC[c] || '')}</small></span><span class="libn">${n}</span></button>`; }).join('')}</div></section>`;
}
function openFamily(c) {
  const t = [...$$('#cats details.cat')].find(d => d.dataset.cat === c); if (!t) return;
  t.open = true; t.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' }); t.classList.add('flash'); setTimeout(() => t.classList.remove('flash'), 1400);
}
// command palette (Ctrl/Cmd+K): jump to any book, search the texts, switch scheme/language
function cmdk() {
  const items = LIB().map(([id, w]) => ({ id, label: shortHe(w), sub: shortEn(w), href: `#/read/${id}/${encodeURIComponent(w.secs[0])}`, q: (w.he + ' ' + w.en + ' ' + id).toLowerCase(), cat: w.cat }));
  const actions = [
    { label: lang === 'he' ? 'מעבר לאנגלית' : 'Switch to Hebrew interface', sub: 'עב', act: () => $('#lang').click(), q: 'language hebrew english עברית' },
    { label: 'Color scheme: Classic', sub: '', act: () => applyScheme('classic', true), q: 'scheme theme classic color' },
    { label: 'Color scheme: Royal', sub: 'the King’s gift', act: () => applyScheme('royal', true), q: 'scheme theme royal gold color' },
    { label: 'Color scheme: Family', sub: 'warm & friendly', act: () => applyScheme('family', true), q: 'scheme theme family warm color' },
    { label: 'Toggle dark mode', sub: '', act: () => $('#theme').click(), q: 'dark light mode night' },
    { label: 'Shiurim', sub: '', href: '#/shiurim', q: 'shiurim lectures transcripts' }, { label: 'Torah sites & links', sub: '', href: '#/links', q: 'links sites shiurim yutorah chabad ou' }, { label: 'Mefarshim shelf', sub: '', href: '#/mefarshim', q: 'mefarshim commentary shelf' }, { label: 'Chavrusa', sub: '', href: '#/chavrusa', q: 'chavrusa partner' }, { label: 'Bookmarks', sub: '', href: '#/bookmarks', q: 'bookmarks saved' }
  ];
  const d = modal(`<div class="cmdk"><div class="cmdrow">${ico('search')}<input id="cmdq" type="text" dir="auto" autocomplete="off" spellcheck="false" placeholder="${lang === 'he' ? 'חיפוש ספר, פעולה או טקסט…' : 'Jump to a book, action, or search the texts…'}" aria-label="${lang === 'he' ? 'חיפוש מהיר' : 'Quick search'}"><kbd>Esc</kbd></div><ul id="cmdl" role="listbox"></ul></div>`);
  d.classList.add('cmdwrap'); const q = $('#cmdq', d), ul = $('#cmdl', d); let sel = 0, cur = [];
  const draw = () => {
    const v = q.value.trim().toLowerCase(); const toks = v.split(/\s+/).filter(Boolean);
    const score = it => { if (!toks.length) return it.cat === 'Tanakh' || it.cat === 'Talmud' ? 1 : 0.5; let sc = 0; for (const t of toks) { const i = it.q.indexOf(t); if (i < 0) return -1; sc += i === 0 ? 3 : (it.q.includes(' ' + t) ? 2 : 1); } return sc; };
    const list = [...actions.map(a => ({ ...a, kind: 'act' })), ...items.map(i => ({ ...i, kind: 'book' }))].map(it => ({ it, sc: score(it) })).filter(x => x.sc >= 0).sort((a, b) => b.sc - a.sc).slice(0, 9).map(x => x.it);
    if (v) list.push({ kind: 'search', label: (lang === 'he' ? 'חיפוש בטקסטים: ' : 'Search the texts for ') + q.value.trim(), sub: '', href: '#/search?q=' + encodeURIComponent(q.value.trim()) });
    cur = list; sel = Math.min(sel, list.length - 1); if (sel < 0) sel = 0;
    ul.innerHTML = list.map((it, i) => `<li role="option" aria-selected="${i === sel}" class="${i === sel ? 'on' : ''}" data-i="${i}"><span class="ci">${ico(it.kind === 'search' ? 'search' : it.kind === 'act' ? 'sliders' : (FAMILY_ICON[it.cat] || 'mishnah'))}</span><span class="cl">${esc(it.label)}</span><small>${esc(it.sub || '')}</small></li>`).join('') || `<li class="none">${lang === 'he' ? 'אין תוצאות' : 'No results'}</li>`;
  };
  const go = i => { const it = cur[i]; if (!it) return; closeModal(); if (it.href) location.hash = it.href; else if (it.act) it.act(); };
  q.oninput = () => { sel = 0; draw(); };
  q.onkeydown = e => { if (e.key === 'ArrowDown') { sel = Math.min(sel + 1, cur.length - 1); draw(); e.preventDefault(); } else if (e.key === 'ArrowUp') { sel = Math.max(sel - 1, 0); draw(); e.preventDefault(); } else if (e.key === 'Enter') { go(sel); e.preventDefault(); } };
  ul.onclick = e => { const li = e.target.closest('li[data-i]'); if (li) go(+li.dataset.i); };
  draw(); q.focus();
}
document.addEventListener('keydown', e => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); if ($('#cmdq')) closeModal(); else cmdk(); } });
document.addEventListener('click', e => { const t = e.target.closest('.libtile'); if (t) openFamily(t.dataset.cat); if (e.target.closest('#cmdbtn')) cmdk(); });
// thin reading-progress bar at the top of the window
(function () { let bar = document.createElement('div'); bar.id = 'rprog'; bar.setAttribute('aria-hidden', 'true'); document.body.append(bar); const upd = () => { const d = document.documentElement, max = d.scrollHeight - innerHeight; bar.style.transform = `scaleX(${max > 0 ? Math.min(1, scrollY / max) : 0})`; bar.style.opacity = /^#\/read\//.test(location.hash) && max > 200 ? 1 : 0; }; addEventListener('scroll', upd, { passive: true }); addEventListener('hashchange', () => setTimeout(upd, 200)); addEventListener('resize', upd); setTimeout(upd, 500); })();

// ---------- color schemes (classic / royal / family), each with light + dark
const SCHEMES = [
  ['classic', 'Classic', 'Calm blue and paper', ['#1f4e79', '#f5f3ed', '#8a5a10']],
  ['royal', 'Royal · the King’s gift', 'Sapphire, gold and ivory: Torah as a priceless jewel', ['#16275c', '#fbf7ee', '#c9a24a']],
  ['family', 'Family · warm & friendly', 'Honey, terracotta and cream: Torah as our home and life', ['#b4472a', '#fff6ea', '#d89a2b']]
];
const SCHEME_TAG = { royal: 'The Torah — the King’s treasure, entrusted to us.', family: 'Torah is our family’s life — come learn together.' };
const TC = { classic: '#1f4e79', royal: '#14224f', family: '#b4472a' };
function applyScheme(n, save) {
  n = SCHEMES.some(x => x[0] === n) ? n : 'classic';
  if (n === 'classic') delete document.documentElement.dataset.scheme; else document.documentElement.dataset.scheme = n;
  if (save) localStorage.scheme = n;
  const m = document.querySelector('meta[name=theme-color]'); if (m) m.content = TC[n];
  const tag = $('#schemetag'); if (tag) tag.textContent = SCHEME_TAG[n] || 'Learn the text. Add your notes and questions right on the words. See the mefarshim and links beside it.';
}
function schemePop() {
  const pop = $('#schemepop'), btn = $('#scheme'), cur = localStorage.scheme || 'classic';
  if (!pop.hidden) { pop.hidden = true; btn.setAttribute('aria-expanded', 'false'); return; }
  pop.innerHTML = '<div class="sphead">Color scheme</div>' + SCHEMES.map(([id, name, d, sw]) => `<button role="menuitemradio" aria-checked="${cur === id}" data-sc="${id}" class="scopt ${cur === id ? 'on' : ''}"><span class="sw">${sw.map(c => `<i style="background:${c}"></i>`).join('')}</span><span><b>${name}</b><small>${d}</small></span></button>`).join('');
  pop.hidden = false; btn.setAttribute('aria-expanded', 'true');
  $$('.scopt', pop).forEach(b => b.onclick = () => { applyScheme(b.dataset.sc, true); pop.hidden = true; btn.setAttribute('aria-expanded', 'false'); });
}
$('#scheme').onclick = e => { e.stopPropagation(); schemePop(); };
document.addEventListener('click', e => { const pop = $('#schemepop'); if (pop && !pop.hidden && !e.target.closest('.schemewrap')) { pop.hidden = true; $('#scheme').setAttribute('aria-expanded', 'false'); } });
document.addEventListener('keydown', e => { if (e.key === 'Escape') { const pop = $('#schemepop'); if (pop && !pop.hidden) { pop.hidden = true; $('#scheme').setAttribute('aria-expanded', 'false'); $('#scheme').focus(); } } });
applyScheme(localStorage.scheme || 'classic');
$('#theme').onclick = () => { const cur = document.documentElement.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'); const nx = cur === 'dark' ? 'light' : 'dark'; document.documentElement.dataset.theme = nx; try { localStorage.theme = nx; } catch { } };
const NIKUD_RE = /[ְ-ׇֽֿׁׂׅׄ]/g, TAAM_RE = /[֑-֯]/g;
function flags() { const type = S && S.W ? S.W.type : 'chumash', nk = localStorage.getItem('nikud:' + type) ?? (type === 'daf' ? localStorage.getItem('nikud') : null); return { nikud: nk == null ? type !== 'daf' : nk === '1', taamim: type === 'daf' ? false : pref.get('taamim', true) }; }
function stripT(s) { const f = flags(); if (!f.nikud) s = s.replace(NIKUD_RE, ''); if (!f.taamim) s = s.replace(TAAM_RE, ''); return s; }
// every control gets an accessible name (labels without `for`, selects with only a first option, placeholders)
let lblN = 0;
function autoLabel() {
  $$('label:not([for])').forEach(l => { const c = l.nextElementSibling; if (c && /^(INPUT|SELECT|TEXTAREA)$/.test(c.tagName) && !l.querySelector('input,select,textarea')) { if (!c.id) c.id = 'af' + (++lblN); l.setAttribute('for', c.id); } });
  $$('input,select,textarea').forEach(c => { if (c.type === 'hidden' || c.getAttribute('aria-label') || c.getAttribute('aria-labelledby') || (c.labels && c.labels.length)) return; const n = c.placeholder || (c.tagName === 'SELECT' && c.options[0] ? c.options[0].textContent : '') || c.name || c.dataset.f; if (n) c.setAttribute('aria-label', n); });
  $$('.scrollable,.pagewrap,.drop,#side').forEach(e => { if (e.scrollWidth > e.clientWidth || e.scrollHeight > e.clientHeight) e.tabIndex = 0; });
}
let alq = 0; new MutationObserver(() => { if (!alq) alq = requestAnimationFrame(() => { alq = 0; autoLabel(); }); }).observe(document.body, { childList: true, subtree: true });
// keyboard: / = search, arrows = next/previous section, Esc = close dialog or side sheet
document.addEventListener('keydown', e => {
  const tg = e.target, typing = tg && (/^(INPUT|TEXTAREA|SELECT)$/.test(tg.tagName) || tg.isContentEditable);
  if (e.key === 'Escape') { if (!$('#modal').hidden) { closeModal(); return; } if (S && S.sel && TWX.sheet()) { selectSeg(null); return; } }
  if (typing || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.key === '/') { e.preventDefault(); $('#sq').focus(); return; }
  if (S && S.W && /^#\/read\//.test(location.hash) && $('#next')) {
    const rtl = document.documentElement.dir === 'rtl', nextKey = rtl ? 'ArrowLeft' : 'ArrowRight', prevKey = rtl ? 'ArrowRight' : 'ArrowLeft';
    if (e.key === nextKey && !$('#next').disabled) $('#next').click(); else if (e.key === prevKey && !$('#prev').disabled) $('#prev').click();
  }
});
window.addEventListener('scroll', () => { const b = $('#rbar'); if (b) b.classList.toggle('stuck', scrollY > 8); }, { passive: true });
function pushRecent(work, sec) { const r = pref.get('recent', []).filter(x => x.work !== work); r.unshift({ work, sec, t: Date.now() }); pref.set('recent', r.slice(0, 8)); }

// ---------- router
const app = $('#app');
function route() {
  if (PROFILE.pageOut(location.hash.replace(/^#\/?/, '').split(/[/?]/)[0])) { location.replace('#/'); return; }
  const hash = location.hash.replace(/^#\/?/, ''), [path, qs] = hash.split('?'), p = path.split('/');
  window.scrollTo(0, 0);
  { // default tab title per page (pages that know more, e.g. the reader, overwrite it)
    const T = { find: ['Find a sefer', 'חיפוש ספר'], authors: ['Authors', 'מחברים'], chavrusa: ['Chavrusa', 'חברותא'], shiurim: ['Shiurim', 'שיעורים'], 'shiurim-download': ['Download shiurim', 'הורדת שיעורים'], shiur: ['Shiurim', 'שיעורים'], links: ['Links', 'קישורים'], mefarshim: ['Mefarshim', 'מפרשים'], shelf: ['Mefarshim', 'מפרשים'], search: ['Search', 'חיפוש'], handwriting: ['Handwriting to text', 'כתב יד לטקסט'], me: ['My account', 'החשבון שלי'], requests: ['Request a sefer', 'בקשת ספר'], topics: ['Topics', 'נושאים'] };
    if (T[p[0]]) document.title = T[p[0]][lang === 'he' ? 1 : 0] + ' — ' + (lang === 'he' ? 'עולם התורה' : 'Torah World');
  }
  if (p[0] === 'read') { if (ALIAS[p[1]]) { location.replace('#/read/' + ALIAS[p[1]] + '/' + (p[2] || '') + (p[3] ? '/' + p[3] : '')); return; } return readPage(p[1], decodeURIComponent(p[2] || ''), p[3] ? +p[3] : null); }
  if (p[0] === 'chavrusa') return CHAV.page(p[1], decodeURIComponent(p[2] || ''));
  if (p[0] === 'hizma') return window.hizmaPage();
  if (p[0] === 'download') return window.downloadPage();
  if (p[0] === 'about') return aboutPage(); if (p[0] === 'terms') return textPage('terms'); if (p[0] === 'privacy') return textPage('privacy');
  if (p[0] === 'bookmarks') return bookmarksPage();
  if (p[0] === 'requests') return requestsPage();
  if (p[0] === 'handwriting') return window.handwritingPage(+p[1] || 0);
  if (p[0] === 'find') return window.finderPage(qs); if (p[0] === 'authors') return window.authorsPage(); if (p[0] === 'author') return window.authorPage(p[1]);
  if (p[0] === 'shiurim-download') return window.shiurDownloadPage(decodeURIComponent(p[1] || ''));
  if (p[0] === 'shiurim') return window.shiurimPage(decodeURIComponent(p[1] || ''));
  if (p[0] === 'shiur') return window.shiurPage(+p[1]);
  if (p[0] === 'links') return window.linksPage(p[1]);
  if (p[0] === 'topics') return window.topicsPage(decodeURIComponent(p[1] || ''));
  if (p[0] === 'mefarshim') return mefarshimPage(decodeURIComponent(p[1] || ''));
  if (p[0] === 'shelf') return shelfPage(p[1], decodeURIComponent(p[2] || ''), decodeURIComponent(p[3] || ''));
  if (p[0] === 'search') return searchPage(new URLSearchParams(qs).get('q') || '');
  if (p[0] === 'me') return mePage();
  return home();
}
window.addEventListener('hashchange', route);
// ---------- reference lookup: "Berakhot 2a", "Genesis 1:1", "בראשית א:א" jump straight to the text
function ungem(t) { if (!/^ת{0,2}[קרש]?[כלמנסעפצ]?([טי][זו]|[א-ט])?$/.test(t) || !t) return 0; const V = { א: 1, ב: 2, ג: 3, ד: 4, ה: 5, ו: 6, ז: 7, ח: 8, ט: 9, י: 10, כ: 20, ל: 30, מ: 40, נ: 50, ס: 60, ע: 70, פ: 80, צ: 90, ק: 100, ר: 200, ש: 300, ת: 400 }; let n = 0; for (const c of t) n += V[c] || 0; return n; }
function refLookup(q) {
  q = q.trim().replace(/[׳'"״]/g, '').replace(/[֑-ׇ]/g, '').replace(/\s+/g, ' ');
  const m = q.match(/^(.+?)\s+(\d{1,3}[ab]?|[א-ת]{1,4})(?:\s*[:.,]\s*|\s+)?(\d{1,3}|[א-ת]{1,3})?$/i); if (!m) return null;
  const nrm = x => String(x).toLowerCase().replace(/^(tractate|masechet|masekhet|gemara|mishnah|mishna|גמרא|משנה|מסכת)\s+/, '').replace(/[^a-z\u05d0-\u05ea0-9]/g, '');
  const name = nrm(m[1]); if (!name) return null;
  let sec = m[2].toLowerCase(), idx = m[3] || '';
  if (/^[א-ת]+$/.test(sec)) { const n = ungem(sec); if (!n) return null; sec = String(n); }
  if (/^[א-ת]+$/.test(idx)) { const n = ungem(idx); if (!n) return null; idx = String(n); }
  const dafish = /^\d+[ab]$/.test(sec), RANK = { Tanakh: 0, Mishnah: 1, Talmud: 2, Halakhah: 3 };
  const c = Object.entries(WORKS).filter(([id, W]) => [W.en, W.he].some(x => nrm(x) === name) && W.secs.map(String).includes(sec) && (dafish ? W.type === 'daf' : W.type !== 'daf'))
    .sort((a, b) => (RANK[a[1].cat] ?? 9) - (RANK[b[1].cat] ?? 9) || (a[1].order ?? 0) - (b[1].order ?? 0));
  if (!c.length) return null; return { id: c[0][0], sec, idx };
}
$('#sform').onsubmit = e => { e.preventDefault(); const q = $('#sq').value.trim(); if (!q) return; const rf = refLookup(q); location.hash = rf ? `#/read/${rf.id}/${rf.sec}${rf.idx ? '/' + rf.idx : ''}` : '#/search?q=' + encodeURIComponent(q); };
function home() {
  document.title = lang === 'he' ? 'עולם התורה' : 'Torah World · עולם התורה';
  const bc = booksByCat(), recent = pref.get('recent', []).filter(r => WORKS[r.work]).slice(0, 6), total = LIB().length;
  app.innerHTML = `<div class="hero">${HERO_ART}<h1>עולם התורה</h1><p class="mut" id="schemetag">Learn the text. Add your notes and questions right on the words. See the mefarshim and links beside it.</p>
    <form class="finder" id="finder" role="search" aria-label="Find a book"><input id="bookq" type="search" placeholder="Find a book… (e.g. Berakhot, תהילים)" aria-label="Find a book" autocomplete="off"><button>Find</button></form>
    <div class="mut" style="font-size:13px">${total} books · press <kbd>/</kbd> to search the texts</div>
    <p style="margin:10px 0 0"><a class="btnlink" style="color:var(--ink);background:var(--card)" href="#/download">⬇ ${lang === 'he' ? 'להורדה: בלי אינטרנט' : 'Download: without internet'}</a></p></div>
  <section class="starts"><h2>Start here</h2><div class="startrow">${[['tanakh-genesis', '1', 'בראשית', 'Genesis'], ['tanakh-psalms', '1', 'תהילים', 'Psalms'], ['mishnah-berakhot', '1', 'משנה ברכות', 'Mishnah'], ['bavli-berakhot', '2a', 'גמרא ברכות', 'Gemara'], ['halakhah-shulchan-arukh-orach-chayim', '1', 'שולחן ערוך', 'Halakhah'], ['chasidut-tanya', '1.1', 'תניא', 'Chasidut']].filter(x => WORKS[x[0]]).map(x => `<a class="start" href="#/read/${x[0]}/${x[1]}"><b class="he">${x[2]}</b><span>${x[3]}</span></a>`).join('')}</div></section>
  ${libraryTiles(bc)}
  <div class="feats"><a class="feat" href="#/find"><span class="ic">⌕</span><span><b>Find a sefer</b><span class="d">By author, subject, time or the sefer it explains</span></span></a><a class="feat" href="#/shiurim"><span class="ic">🎧</span><span><b>Shiurim</b><span class="d">Listen, read transcripts, search them</span></span></a><a class="feat" href="#/links"><span class="ic">↗</span><span><b>Torah sites &amp; links</b><span class="d">YUTorah, OU, Chabad, Kol Halashon and more</span></span></a><a class="feat" href="#/search"><span class="ic">⌕</span><span><b>Search the texts</b><span class="d">Words and phrases across all ${total} books</span></span></a><a class="feat" href="#/mefarshim"><span class="ic">❖</span><span><b>Mefarshim shelf</b><span class="d">Read each commentary on its own</span></span></a><a class="feat" href="#/chavrusa"><span class="ic">⚭</span><span><b>Find a chavrusa</b><span class="d">Learn with a partner, now or scheduled</span></span></a><a class="feat" href="#/bookmarks"><span class="ic">★</span><span><b>Bookmarks</b><span class="d">Pick up where you left off</span></span></a></div>
  ${bookmarks().filter(b => WORKS[b.work]).length ? `<section class="recent"><h2>Bookmarks</h2><div class="chips">${bookmarks().filter(b => WORKS[b.work]).slice(0, 8).map(b => `<a class="chip" href="#/read/${b.work}/${b.sec}">${esc(secLabel(b.work, b.sec))}</a>`).join('')}</div><p><a href="#/bookmarks">All bookmarks</a></p></section>` : ''}
  ${recent.length ? `<section class="recent"><h2>Continue reading</h2><div class="chips">${recent.map(r => `<a class="chip" href="#/read/${r.work}/${r.sec}">${esc(secLabel(r.work, r.sec))}</a>`).join('')}</div></section>` : ''}
  <div id="cats">${catList().filter(([c]) => bc[c]).map(([c, title], i) => { const n = Object.values(bc[c]).reduce((a, l) => a + l.length, 0); return `<details class="cat" data-cat="${esc(c)}" ${i < 3 ? 'open' : ''}><summary><span class="cic">${ico(FAMILY_ICON[c] || 'mishnah')}</span>${title} <span class="count">${n} books</span></summary>${nodeHTML(treeOf(c), 0)}</details>`; }).join('')}</div>
  <h2 style="font-size:18px;margin:18px 0 6px">חברותא</h2><div class="grid"><a class="card tile" href="#/chavrusa"><b>חברותא</b><div class="mut">Find a learning partner — now or scheduled</div></a></div>
  <details class="card" style="font-size:14px"><summary><b>How it works</b></summary><p>Click any verse or line to open its mefarshim, cross-references and the community notes. Select words to attach a note or a question to exactly those words. Notes can be private, public, professionals-only, or group-only. Anyone can answer, comment and vote. Every text and commentary shows its source and license under the page.</p><p class="mut">Keyboard: <kbd>/</kbd> search · <kbd>←</kbd> <kbd>→</kbd> previous / next section · <kbd>Esc</kbd> close.</p></details><p class="mut hzlink"><a href="#/hizma">A hope: Hizma</a></p>`;
  applyScheme(localStorage.scheme || 'classic');
  const q = $('#bookq'), chips = $$('#cats .chip'), cats = $$('#cats details.cat');
  q.oninput = () => { const v = q.value.trim().toLowerCase(); chips.forEach(c => c.hidden = !!v && !c.dataset.q.includes(v)); $$('#cats .grpbox').forEach(g => g.hidden = !!v && !$$('.chip:not([hidden])', g).length); $$('#cats details.sub').forEach(d => { d.hidden = !!v && !$$('.chip:not([hidden])', d).length; if (v) d.open = true; }); cats.forEach(d => { if (v) d.open = true; d.hidden = !!v && !$$('.chip:not([hidden])', d).length; }); };
  $('#finder').onsubmit = e => { e.preventDefault(); const vis = chips.filter(c => !c.hidden); if (q.value.trim() && vis.length === 1) location.hash = vis[0].getAttribute('href'); else if (q.value.trim() && !vis.length) location.hash = '#/search?q=' + encodeURIComponent(q.value.trim()); else if (vis.length) vis[0].focus(); };
}
// ---------- reader
let S = null; // reader state
let navId = 0;
function notHere() { app.innerHTML = `<div class="empty"><h1>This book is not part of the version you chose</h1><p><button class="ghost" onclick="PROFILE.open()">Choose your version</button> · <a href="#/">Home</a></p></div>`; }
window.TWLIB = () => LIB(); window.TWCAT = c => (CAT_TITLES[c] || '').split(' · ')[1]; window.TWWHO = w => HEWHO[w];
const freshTried = new Set();
async function readPage(work, sec, sel) {
  const my = ++navId; let W = WORKS[work];
  if (!PROFILE.bookOut(work) && (!W || (sec && !W.secs.includes(sec))) && !freshTried.has(work + '/' + sec)) {   // a page that was open before the sefer was added still has the old list: ask for the new one once
    freshTried.add(work + '/' + sec); app.innerHTML = '<div class="skel" style="width:40%;height:28px"></div><div class="skel"></div>'; await loadCatalog(true); if (my !== navId) return; W = WORKS[work];
  }
  if (!W) { if (PROFILE.bookOut(work)) return notHere(); app.innerHTML = `<div class="empty"><h1>${lang === 'he' ? 'הספר הזה לא נמצא באתר' : 'This sefer is not on the site'}</h1><p>${lang === 'he' ? 'אולי הקישור ישן או לא שלם.' : 'The link may be old or incomplete.'}</p><p><a href="#/find">${lang === 'he' ? 'חיפוש ספר' : 'Find a sefer'}</a> · <a href="#/">${lang === 'he' ? 'בית' : 'Home'}</a></p></div>`; return; }
  if (!sec || !W.secs.includes(sec)) sec = W.secs[0];
  app.innerHTML = '<div class="skel" style="width:40%;height:28px"></div><div class="skel"></div><div class="skel"></div><div class="skel" style="width:80%"></div><div class="skel"></div><div class="skel" style="width:60%"></div>';
  let data; try { data = await api(`/section?work=${work}&sec=${encodeURIComponent(sec)}`); } catch (e) { if (my === navId) app.innerHTML = `<div class="empty"><h1>This section isn't available yet</h1><p>${esc(e.message)}</p><p><a href="#/read/${work}/${W.secs[0]}">Go to the beginning of ${esc(W.he)}</a> · <a href="#/">Home</a></p></div>`; return; }
  if (my !== navId) return;
  try { await COMPANIONS.add(work, sec, data); } catch { /* the page works without them */ }
  data = await PROFILE.section(work, sec, data);
  if (my !== navId) return;
  const i = W.secs.indexOf(sec), type = W.type;
  S = { work, sec, W, data, sel: null, tab: 'commentary', notes: [], layers: { mk: true, hl: true }, links: { links: [], incoming: [] } };
  document.title = `${W.he} · ${W.label(sec)} — ${lang === 'he' ? 'עולם התורה' : 'Torah World'}`; pushRecent(work, sec);
  fetch(`/api/links?work=${work}&sec=${encodeURIComponent(sec)}`).then(r => r.ok ? r.json() : null).then(j => { if (j && my === navId && S.work === work && S.sec === sec) { S.links = PROFILE.links(j); if (S.sel) renderSide(); } }).catch(() => { });
  const catName = (CAT_TITLES[W.cat] || W.cat || '').split(' · ')[0], f = flags();
  const chk = (id, label, on) => `<label class="chk"><input type="checkbox" id="${id}" ${on ? 'checked' : ''}> ${label}</label>`;
  app.innerHTML = `<nav class="crumbs" aria-label="Breadcrumb"><a href="#/">Home</a> › <span>${esc(catName)}</span> › <span>${esc(W.group ? (HEGROUP[W.group] || W.group) : '')}</span></nav>
    <div class="rbar" id="rbar"><h1 class="he">${esc(W.he)} · ${esc(W.label(sec))}</h1>
      <div class="pager"><button class="ghost icon" id="prev" aria-label="Previous ${type === 'daf' ? 'page' : 'section'} (arrow key)" ${i ? '' : 'disabled'}>◀</button>
        <select id="secsel" aria-label="Go to ${type === 'daf' ? 'page' : 'chapter'}">${W.secs.map(s => `<option value="${s}" ${s === sec ? 'selected' : ''}>${optLabel(W, s)}</option>`).join('')}</select>
        <button class="ghost icon" id="next" aria-label="Next ${type === 'daf' ? 'page' : 'section'} (arrow key)" ${i < W.secs.length - 1 ? '' : 'disabled'}>▶</button></div>
      <button class="ghost icon" id="bm" aria-label="Bookmark this page" aria-pressed="${isBookmarked(work, sec)}" title="Bookmark">${ico('star', isBookmarked(work, sec) ? 'fill' : '')}</button>
      <button class="ghost only-sheet" id="opensb" aria-label="Open commentary and notes panel">☰ Panel</button>
      <button class="ghost" id="tzbtn" aria-label="מפרשים – choose mefarshim to show" title="Choose mefarshim">מפרשים</button>
      <a class="ghost btnlink" id="chbtn" href="#/chavrusa" title="Learn this page with a chavrusa">חברותא</a>
      <button class="ghost xbtn" id="enbtn" aria-pressed="false" title="Show the English translation" hidden>English</button>
      <button class="ghost xbtn" id="scbtn" aria-pressed="false" title="Show a photo of the original printed page" hidden>Original page</button>
      <details class="view" id="viewmenu"><summary>⚙ View</summary><div class="viewpanel">
        ${type !== 'daf' && tzAvail().length ? `<h4>Layout</h4><select id="tview" aria-label="Page layout"><option value="page" ${tzOn() ? 'selected' : ''}>צורת הדף · Vilna-style page with mefarshim</option><option value="simple" ${tzOn() ? '' : 'selected'}>Simple text</option></select>` : ''}
        ${type === 'daf' ? `<h4>Layout</h4><select id="dview" aria-label="Page layout"><option value="page" ${dafView() === 'page' ? 'selected' : ''}>צורת הדף · Printed page (fixed)</option><option value="live" ${dafView() === 'live' ? 'selected' : ''}>Adaptive layout (fits window)</option><option value="simple" ${dafView() === 'simple' ? 'selected' : ''}>Simple text (best on phones)</option></select>` : ''}
        <h4>Text</h4>${chk('lnk', 'ניקוד · Nikud (vowels)', f.nikud)}${type === 'chumash' ? chk('ltaam', 'טעמים · Cantillation marks', f.taamim) : ''}${W.targum ? chk('ltg', 'תרגום אונקלוס · Onkelos', localStorage.targum === '1') : ''}${chk('lrs', 'כתב רש״י · Rashi script (off = regular letters)', pref.get('rs', true))}${chk('lbrk', 'Short lines · one phrase per line (simple layout)', pref.get('brk', false))}
        <div class="sizer" id="sizer1"><span class="mut" style="font-size:13px;flex:1">Text size</span><button class="ghost sm" id="tdown" aria-label="Smaller text">A−</button><button class="ghost sm" id="tup" aria-label="Larger text">A+</button></div>
        <div class="sizer"><span class="mut" style="font-size:13px;flex:1">Commentary size</span><button class="ghost sm" id="cdown" aria-label="Smaller commentary text">A−</button><button class="ghost sm" id="cup" aria-label="Larger commentary text">A+</button></div>
        <h4>Show</h4>${chk('lmk', 'Markers (◆ commentary, ★ notes)', pref.get('mk', true))}${chk('lhl', 'Highlights of notes', pref.get('hl', true))}${chk('lsb', 'Side panel', pref.get('sb', true))}
      </div></details></div>
    <div class="reader${type === 'daf' ? ' isdaf' : ''}" id="rd"><div id="rmain"><div class="xsplit"><section class="card" id="scanpane" aria-label="Original page" hidden></section><div class="xtext"><div class="card" id="text"></div><section class="card" id="enpane" aria-label="English" hidden></section></div></div><div class="bottompager"><button class="ghost" id="prev2" ${i ? '' : 'disabled'}>◀ ${W.label(W.secs[i - 1] || sec)}</button><button class="ghost" id="next2" ${i < W.secs.length - 1 ? '' : 'disabled'}>${W.label(W.secs[i + 1] || sec)} ▶</button></div></div>
      <aside class="card" id="side" aria-label="Commentary, links and notes"></aside></div><div class="backdrop" id="bd" hidden></div>`;
  const go = k => { if (W.secs[k] != null) location.hash = `#/read/${work}/${W.secs[k]}`; };
  $('#prev').onclick = $('#prev2').onclick = () => go(i - 1); $('#next').onclick = $('#next2').onclick = () => go(i + 1);
  $('#secsel').onchange = e => location.hash = `#/read/${work}/${e.target.value}`;
  const applyView = () => {
    const tx = $('#text'); if (!tx) return; tx.classList.toggle('hidemk', !pref.get('mk', true)); tx.classList.toggle('hidehl', !pref.get('hl', true));
    $('#rd').classList.toggle('nosb', !pref.get('sb', true)); tx.style.setProperty('--ts', pref.get('ts', 1)); $('#side').style.setProperty('--cs', pref.get('cs', 1));
    const fixedPage = type === 'daf' && dafView() === 'page'; $('#sizer1').style.display = fixedPage ? 'none' : '';
  };
  $('#lmk').onchange = e => { pref.set('mk', e.target.checked); applyView(); }; $('#lhl').onchange = e => { pref.set('hl', e.target.checked); applyView(); };
  $('#lsb').onchange = e => { pref.set('sb', e.target.checked); applyView(); if (type === 'daf') renderText().then(paintHighlights); };
  const step = (k, d, lo, hi) => { pref.set(k, Math.max(lo, Math.min(hi, +(pref.get(k, 1) + d).toFixed(2)))); applyView(); };
  $('#tdown').onclick = () => step('ts', -0.1, 0.7, 1.8); $('#tup').onclick = () => step('ts', 0.1, 0.7, 1.8); $('#cdown').onclick = () => step('cs', -0.1, 0.7, 1.8); $('#cup').onclick = () => step('cs', 0.1, 0.7, 1.8);
  if ($('#ltg')) $('#ltg').onchange = e => { localStorage.targum = e.target.checked ? '1' : '0'; renderText().then(paintHighlights); };
  if ($('#ltaam')) $('#ltaam').onchange = e => { pref.set('taamim', e.target.checked); renderText().then(paintHighlights); };
  if ($('#tview')) $('#tview').onchange = e => { localStorage.setItem('tzview:' + tzKind(), e.target.value); renderText().then(paintHighlights); };
  $('#tzbtn').onclick = mefarshimModal;
  if ($('#dview')) $('#dview').onchange = e => { localStorage.dafView = e.target.value; applyView(); renderText().then(paintHighlights); };
  $('#lrs').onchange = e => { pref.set('rs', e.target.checked); renderText().then(paintHighlights); };
  $('#lbrk').onchange = e => { pref.set('brk', e.target.checked); renderText().then(paintHighlights); };
  $('#lnk').onchange = e => { localStorage.setItem('nikud:' + type, e.target.checked ? '1' : '0'); renderText().then(paintHighlights); };
  $('#bm').onclick = () => { const on = toggleBookmark(work, sec); $('#bm').innerHTML = ico('star', on ? 'fill' : ''); $('#bm').setAttribute('aria-pressed', on); toast(on ? 'Bookmarked' : 'Bookmark removed'); };
  $('#opensb').onclick = () => { $('#side').classList.add('open'); $('#bd').hidden = false; };
  $('#bd').onclick = () => { if (S.sel) selectSeg(null); $('#side').classList.remove('open'); $('#bd').hidden = true; };
  applyView();
  await EDITIONS.load(work, sec, data); if (my !== navId) return;
  await renderText();
  if (my !== navId) return;
  TWX.load(work, sec); COMPANIONS.tie(work, sec);
  if (window.VISUALS) VISUALS.load(work, sec);
  if (window.dafShiur) window.dafShiur(work, sec);
  if (window.seriesShiur) window.seriesShiur(work, sec);
  if (window.harbrachaShiur) window.harbrachaShiur(work, sec);
  if (window.ygShiur) window.ygShiur(work, sec);
  if (window.avigdorShiur) window.avigdorShiur(work, sec);
  if (window.dafDigest) window.dafDigest(work, sec);
  if (window.realClearDaf) window.realClearDaf(work, sec);
  if (window.yuTorah) window.yuTorah(work, sec);
  if (WORKS[work] && WORKS[work].partial) $('#rmain').insertAdjacentHTML('afterbegin', `<p class="mrnote"><span dir="rtl">${esc(WORKS[work].partial.he)}</span><br><span dir="ltr">${esc(WORKS[work].partial.en)}</span></p>`);
  if (data.sources && /machine[- ]read/i.test(data.sources.text.version || '')) $('#rmain').insertAdjacentHTML('afterbegin', `<p class="mrnote">Read from the print by a computer. Expect some wrong words; check the printed sefer before relying on it.</p>`);
  if (data.sources && /toratemetfreeware/i.test(data.sources.text.source || '')) $('#rmain').insertAdjacentHTML('afterbegin', `<p class="mrnote">כל הזכויות שמורות לתורת אמת, בכפוף לתנאי רשיון <a href="https://creativecommons.org/licenses/by-nc-sa/2.5/" target="_blank" rel="noopener">CC BY-NC-SA 2.5</a> - אסור בשימוש מסחרי. <a href="http://www.toratemetfreeware.com" target="_blank" rel="noopener">תורת אמת</a></p>`);   // their condition: this notice at the head of every book
  if (data.sources) {
    const s = data.sources, lic = x => `${/GNU FDL/.test(x.license || '') ? '<a href="/licenses/gfdl-1.3.txt" target="_blank">GNU FDL 1.3</a>' : esc(x.license)}${x.source ? ` · <a href="${esc(x.source)}" target="_blank" rel="noopener">source</a>` : ''}`;
    $('#rmain').insertAdjacentHTML('beforeend', `<details class="card src" style="font-size:12px"><summary>Sources &amp; licenses</summary><div><b>Text:</b> ${esc(s.text.version)} — ${lic(s.text)}</div>${s.commentary.slice().sort((a, b) => whoSort(a.who, b.who)).map(c => `<div><b>${esc(c.who)}:</b> ${esc(c.version)} — ${lic(c)}</div>`).join('')}${(s.others || []).length ? `<div style="margin-top:6px"><b>${lang === 'he' ? 'מהדורות נוספות להשוואה' : 'Other versions to compare'}:</b> ${s.others.map(o => `<a href="${esc(o.url)}" target="_blank" rel="noopener">${esc(o.name)}</a>`).join(' · ')}</div>` : ''}<div class="mut" style="margin-top:6px">Texts come from <a href="https://www.sefaria.org" target="_blank" rel="noopener">Sefaria</a> and keep their own licenses. Non-commercial use; attribution required.</div></details>`);
  }
  await loadSectionNotes();
  if (my !== navId) return;
  selectSeg(sel || null);
}
function counts() {
  const { data } = S, nc = {}, cc = {}; data.noteCounts.forEach(n => nc[n.idx] = n.c); data.comments.forEach(c => cc[c.idx] = (cc[c.idx] || 0) + 1); return { nc, cc };
}
const star = (nc, idx) => nc[idx] ? `<sup class="mk n" title="${nc[idx]} notes">★${nc[idx]}</sup>` : '';
function segHTML(sg, num, nc, lead) {
  const w = wrapWords(sg.he, 0, S.data && S.data.clauses && S.data.clauses[sg.idx]);
  return `<span class="sg" data-idx="${sg.idx}">${lead || ''}${num ? `<sup class="vn">${num}</sup>` : ''}${EDITIONS.mark(sg.idx, w.html)}${star(nc, sg.idx)}</span> `;
}

// ---------- Vilna-style layout (tzuras hadaf) for every kind of book, with a live choice of mefarshim
const TZ_DEFAULT = { daf: { inner: ['Rashi'], outer: ['Tosafot'] }, mishnah: { inner: ['Bartenura'], outer: ['Tosafot Yom Tov', 'Ikar Tosafot Yom Tov'] }, tanakh: { inner: ['Rashi'], outer: ['Ibn Ezra', 'Ramban'] }, chumash: { inner: ['Onkelos'], outer: ['Rashi'] }, yerushalmi: { inner: ['Penei Moshe'], outer: ['Korban HaEdah', 'Mareh HaPanim'] }, tosefta: { inner: ['Tosefta Kifshutah'], outer: ['Masoret HaTosefta'] },
  rambam: { inner: ["Hasagot HaRa'avad", 'Kessef Mishneh'], outer: ['Maggid Mishneh', 'Lechem Mishneh'] },
  tur: { inner: ['Beit Yosef', 'Darkhei Moshe'], outer: ['Bach'] },
  saoc: { inner: ['Turei Zahav'], outer: ['Magen Avraham'] }, sayd: { inner: ['Turei Zahav'], outer: ['Siftei Kohen'] }, saeh: { inner: ['Chelkat Mechokek'], outer: ['Beit Shmuel'] }, sacm: { inner: ["Me'irat Einayim"], outer: ['Siftei Kohen'] },
  rif: { inner: ['Hagahot HaBach'], outer: [] },
  midrash: { inner: ['Matnot Kehunah', 'Rashi'], outer: ['Etz Yosef', 'Perush Maharzu'] } };
Object.assign(HEWHO, COMPANIONS.NAMES, { "Hasagot HaRa'avad": 'השגות הראב״ד', 'Kessef Mishneh': 'כסף משנה', 'Maggid Mishneh': 'מגיד משנה', 'Lechem Mishneh': 'לחם משנה', 'Turei Zahav': 'ט״ז', "Me'irat Einayim": 'סמ״ע', 'Hagahot HaBach': 'הגהות הב״ח', 'Matnot Kehunah': 'מתנות כהונה', 'Etz Yosef': 'עץ יוסף', 'Perush Maharzu': 'פירוש מהרז״ו', "Yefeh To'ar": 'יפה תואר' });
const TZ_BOOKS = [[/^halakhah-mishneh-torah/, 'rambam'], [/^halakhah-tur(-|$)/, 'tur'], [/^halakhah-shulchan-arukh-orach/, 'saoc'], [/^halakhah-shulchan-arukh-yoreh/, 'sayd'], [/^halakhah-shulchan-arukh-even/, 'saeh'], [/^halakhah-shulchan-arukh-choshen/, 'sacm'], [/^halakhah-rif-/, 'rif'], [/^midrash-/, 'midrash']];
const CHUMASH = ['tanakh-genesis', 'tanakh-exodus', 'tanakh-leviticus', 'tanakh-numbers', 'tanakh-deuteronomy'];
const tzKind = () => S.W.type === 'daf' ? 'daf' : /^mishnah-/.test(S.work) ? 'mishnah' : CHUMASH.includes(S.work) ? 'chumash' : /^tanakh-/.test(S.work) ? 'tanakh' : /^yerushalmi-/.test(S.work) ? 'yerushalmi' : /^tosefta-/.test(S.work) ? 'tosefta' : (TZ_BOOKS.find(([re]) => re.test(S.work)) || [0, 'other'])[1];
function tzAvail() { const c = {}; S.data.comments.forEach(x => c[x.who] = (c[x.who] || 0) + 1); return Object.entries(c).sort((a, b) => b[1] - a[1]).map(([who, n]) => ({ who, n })); }
function tzCfg() {
  const av = new Set(tzAvail().map(x => x.who)), kind = tzKind(), d = S.work === 'bavli-bava-batra' ? { inner: ['Rashi', 'Rashbam'], outer: ['Tosafot'] } : TZ_DEFAULT[kind] || { inner: [], outer: [] };   // Bava Batra from daf 29: Rashbam stands in Rashi's place
  let saved = null; try { saved = JSON.parse(localStorage.getItem('tzcfg:' + kind)); } catch { }
  const raw = saved || d, keep = l => (l || []).filter(w => av.has(w));
  const out = { inner: keep(raw.inner), outer: keep(raw.outer), custom: !!saved };
  if (!out.inner.length && !out.outer.length && !saved) { const top = tzAvail().slice(0, 3).map(x => x.who); out.inner = top.slice(0, 1); out.outer = top.slice(1); }
  else if (!saved && (!out.inner.length || !out.outer.length) && S.W.type !== 'daf') { const used = new Set([...out.inner, ...out.outer]), fill = tzAvail().map(x => x.who).find(w => !used.has(w)); if (fill) (out.inner.length ? out.outer : out.inner).push(fill); }
  return out;
}
const tzSetCfg = (cfg) => localStorage.setItem('tzcfg:' + tzKind(), JSON.stringify({ inner: cfg.inner, outer: cfg.outer }));
// is the Vilna-style page the chosen layout for this book?
function tzOn() {
  if (S.W.type === 'daf') return dafView() !== 'simple';
  if (S.data.segments.length > 250) return false;
  const kind = tzKind(), v = localStorage.getItem('tzview:' + kind) || (kind !== 'other' && innerWidth >= 760 ? 'page' : 'simple');
  if (v !== 'page') return false;
  const c = tzCfg(); if (c.inner.length + c.outer.length === 0) return false;
  const on = new Set([...c.inner, ...c.outer]); return S.data.comments.some(x => on.has(x.who));
}
function feedbackModal(kind) {
  const he = lang === 'he', L = he ? { t: 'דיווח על באג / הצעה לתכונה', bug: 'באג', feat: 'הצעה לתכונה', msg: 'ספרו לנו מה קרה או מה הייתם רוצים', con: 'איך לחזור אליכם? (אימייל, לא חובה)', send: 'שליחה', cancel: 'ביטול', ok: 'תודה! קיבלנו.' }
    : { t: 'Report a bug / suggest a feature', bug: 'Bug', feat: 'Feature idea', msg: 'Tell us what happened or what you would like', con: 'How can we reach you? (email, optional)', send: 'Send', cancel: 'Cancel', ok: 'Thank you - received!' };
  const d = modal(`<h3>${L.t}</h3><div class="row"><label><input type="radio" name="fbk" value="bug" ${kind === 'feature' ? '' : 'checked'}> ${L.bug}</label> <label><input type="radio" name="fbk" value="feature" ${kind === 'feature' ? 'checked' : ''}> ${L.feat}</label></div>
    <textarea id="fbm" rows="6" maxlength="4000" placeholder="${L.msg}" aria-label="${L.msg}" style="width:100%"></textarea>
    <input id="fbc" type="text" maxlength="200" placeholder="${L.con}" aria-label="${L.con}" style="width:100%;margin-top:8px">
    <input id="fbw" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px">
    <div class="row" style="margin-top:10px"><button class="ghost" id="fbx">${L.cancel}</button><button id="fbs">${L.send}</button></div>`);
  $('#fbx', d).onclick = closeModal;
  $('#fbs', d).onclick = async () => { const b = $('#fbs', d); b.disabled = true;
    try { await api('/feedback', { body: { kind: $('input[name=fbk]:checked', d).value, message: $('#fbm', d).value, contact: $('#fbc', d).value, website: $('#fbw', d).value, page: location.href } }); closeModal(); toast(L.ok); }
    catch (er) { toast(er.message); b.disabled = false; } };
}
document.addEventListener('click', e => { const a = e.target.closest && e.target.closest('a[data-fb]'); if (a) { e.preventDefault(); feedbackModal(); } });
// ---------- request a sefer: anyone (no login) names a book they want added; the list shows what was asked and how many asked
async function requestsPage() {
  const he = lang === 'he', L = he ? { h: 'בקשת ספר', p: 'חסר לכם ספר? כתבו את שמו ונבדוק אם אפשר להוסיפו (רק ספרים שמותר להעתיק, או קישור אליהם). לא צריך להתחבר.', btn: '+ בקשת ספר', none: 'עדיין אין בקשות.', v: 'ביקשו', done: 'נוסף', by: 'מאת' }
    : { h: 'Request a sefer', p: 'Missing a book? Write its name and we will check whether it can be added (only books we are allowed to copy, or a link to them). No login needed.', btn: '+ Request a sefer', none: 'No requests yet.', v: 'asked', done: 'added', by: 'by' };
  document.title = L.h + ' — ' + (he ? 'עולם התורה' : 'Torah World');
  app.innerHTML = `<div class="card"><h1 style="font-size:26px">${L.h}</h1><p class="mut">${L.p}</p><p><button id="srq">${L.btn}</button></p></div><div id="srl" class="mut">…</div>`;
  $('#srq').onclick = () => sefersModal(requestsPage);
  let r = []; try { r = (await api('/sefer-requests')).requests || []; } catch { }
  $('#srl').outerHTML = `<div id="srl">${r.length ? r.map(x => `<div class="card"><b class="he">${esc(x.title)}</b>${x.author ? ` <span class="mut">${L.by} ${esc(x.author)}</span>` : ''} <span class="pill">${x.votes} ${L.v}</span>${x.status !== 'open' ? ` <span class="pill">${L.done}</span>` : ''}${x.link ? ` <a href="${esc(x.link)}" target="_blank" rel="noopener nofollow">↗</a>` : ''}</div>`).join('') : `<p class="mut">${L.none}</p>`}</div>`;
}
function sefersModal(after) {
  const he = lang === 'he', L = he ? { t: 'בקשת ספר', ti: 'שם הספר', au: 'מחבר (לא חובה)', li: 'קישור לספר (לא חובה)', co: 'איך לחזור אליכם? (אימייל, לא חובה)', send: 'שליחה', cancel: 'ביטול', ok: 'תודה! הבקשה נקלטה.' }
    : { t: 'Request a sefer', ti: 'Name of the sefer', au: 'Author (optional)', li: 'Link to the book (optional)', co: 'How can we reach you? (email, optional)', send: 'Send', cancel: 'Cancel', ok: 'Thank you - request received!' };
  const d = modal(`<h3>${L.t}</h3><input id="sft" type="text" maxlength="150" placeholder="${L.ti}" aria-label="${L.ti}" style="width:100%"><input id="sfa" type="text" maxlength="100" placeholder="${L.au}" aria-label="${L.au}" style="width:100%;margin-top:8px"><input id="sfl" type="url" maxlength="300" dir="ltr" placeholder="${L.li}" aria-label="${L.li}" style="width:100%;margin-top:8px"><input id="sfc" type="text" maxlength="200" placeholder="${L.co}" aria-label="${L.co}" style="width:100%;margin-top:8px">
    <input id="sfw" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px">
    <div class="row" style="margin-top:10px"><button class="ghost" id="sfx">${L.cancel}</button><button id="sfs">${L.send}</button></div>`);
  $('#sfx', d).onclick = closeModal;
  $('#sfs', d).onclick = async () => { const b = $('#sfs', d); b.disabled = true;
    try { await api('/sefer-request', { body: { title: $('#sft', d).value, author: $('#sfa', d).value, link: $('#sfl', d).value, contact: $('#sfc', d).value, website: $('#sfw', d).value } }); closeModal(); toast(L.ok); if (after) after(); }
    catch (er) { toast(er.message); b.disabled = false; } };
}
function mefarshimModal() {
  const cfg = tzCfg(), av = tzAvail(), val = w => cfg.inner.includes(w) ? 'i' : cfg.outer.includes(w) ? 'o' : '';
  const d = modal(`<h3>מפרשים · Mefarshim on the page</h3><p class="mut" style="font-size:13px">Choose which mefarshim appear around the text. Inner = next to the text, outer = the outside column. Changes show immediately.</p>
    <div class="tzlist">${av.map(a => `<div class="tzrow"><span class="he">${esc(HEWHO[a.who] || a.who)}</span> <span class="mut" style="font-size:12px">${(HEWHO[a.who] ? esc(a.who) + ' · ' : '')}${a.n}</span><select data-who="${esc(a.who)}" aria-label="Where to show ${esc(a.who)}"><option value="">Off</option><option value="i" ${val(a.who) === 'i' ? 'selected' : ''}>Inner</option><option value="o" ${val(a.who) === 'o' ? 'selected' : ''}>Outer</option></select></div>`).join('')}</div>
    <div class="row"><button class="ghost" id="tzreset">Reset to default</button><button id="tzdone">Done</button></div>`);
  const apply = () => { const c = { inner: [], outer: [] }; $$('select[data-who]', d).forEach(x => { if (x.value === 'i') c.inner.push(x.dataset.who); if (x.value === 'o') c.outer.push(x.dataset.who); }); tzSetCfg(c); if (S.W.type !== 'daf') localStorage.setItem('tzview:' + tzKind(), 'page'); renderText().then(paintHighlights); };
  $$('select[data-who]', d).forEach(x => x.onchange = apply);
  $('#tzreset', d).onclick = () => { localStorage.removeItem('tzcfg:' + tzKind()); closeModal(); renderText().then(paintHighlights); };
  $('#tzdone', d).onclick = closeModal;
}
async function renderText() {
  const box = $('#text'); box.innerHTML = ''; box.className = 'card page ' + S.work;
  const full = S.data.segments, big = S.W.type !== 'daf' && full.length > 250;
  if (big) { S.vis = S.vis || 120; S.data.segments = full.slice(0, S.vis); }
  try { await renderTextInner(box); } finally { S.data.segments = full; }
  TWX.afterText();
  EDITIONS.after();
  if (window.VISUALS) VISUALS.mark();
  if (big && S.vis < full.length) {
    const more = h(`<div class="morebar"><button class="ghost" id="showmore">Show the next 120 of ${full.length - S.vis} remaining sections ▾</button></div>`);
    box.append(more); $('#showmore', more).onclick = () => { S.vis += 120; renderText().then(paintHighlights); };
  }
}
async function renderTextInner(box) {
  if (S.data.noAlt) { box.innerHTML = '<p class="mut" style="text-align:center;padding:30px">This page has no text edition yet in the version you chose. The mefarshim and the original page are available.</p>'; return; }
  const { nc } = counts();
  if (S.W.type === 'daf' && dafView() === 'simple') renderSimple(box, nc);
  else if (S.W.type === 'daf' || tzOn()) await renderDaf(box, nc);
  else if (S.W.type === 'chumash') renderChumash(box, nc);
  else box.innerHTML = S.data.segments.map(sg => `<p class="mish">${segHTML({ idx: sg.idx, he: stripT(sg.he) }, '', nc, `<b class="mnum">${gem(sg.idx)}.</b> `)}</p>`).join('');
  box.classList.toggle('brk', !!pref.get('brk', false) && !(S.W.type === 'daf' || tzOn()));
  box.onmouseup = onSelect;
  box.onclick = e => {
    if (getSelection().toString().trim()) return;
    const hl = e.target.closest('.w.hl'), cs = e.target.closest('.cs'), sg = e.target.closest('.sg');
    if (hl && sg) return selectSeg(+sg.dataset.idx, 'notes');
    if (cs) return selectSeg(+cs.dataset.idx, 'commentary', cs.dataset.who);
    if (sg) { const w = e.target.closest('.w'); selectSeg(+sg.dataset.idx, undefined, undefined, w && w.dataset.cl != null ? +w.dataset.cl : null); }
  };
  paintHighlights();
}
function renderChumash(box, nc) {
  const { data, W } = S, tg = localStorage.targum === '1';
  const al = {}; (data.align || []).forEach(a => { try { al[a.idx] = JSON.parse(a.pairs); } catch { } });
  const on = {}; data.comments.filter(c => c.who === 'Onkelos').forEach(c => on[c.idx] = (on[c.idx] ? on[c.idx] + ' ' : '') + c.he);
  let html = '<div class="flow">';
  for (const sg of data.segments) {
    if (!tg) { html += segHTML({ idx: sg.idx, he: stripT(sg.he) }, W.num(sg.idx), nc); continue; }
    const pairs = (al[sg.idx] || [[sg.he, on[sg.idx] || '']]).map(([he, ar]) => [stripT(he), stripT(ar)]);
    let n = 0, inner = '';
    for (const [he, ar] of pairs) { const w = wrapWords(he, n); n = w.next; inner += `<span class="pair"><span class="phe">${w.html}</span><span class="par">${ar}</span></span> `; }
    html += `<span class="sg" data-idx="${sg.idx}"><sup class="vn">${W.num(sg.idx)}</sup>${inner}${star(nc, sg.idx)}</span> `;
  }
  box.innerHTML = html + '</div>';
}
const dafView = () => localStorage.dafView || (innerWidth < 760 ? 'simple' : 'page');
const PAGE_W = 1000; // design width of the tzuras hadaf; layout numbers are stored for this size and scaled proportionally to the screen
const PAGE_MIN = 0.62; // below this the page scrolls sideways instead of shrinking further
const NIK = /[֑-ׇ]/g;
function renderSimple(box, nc) {
  const nikud = flags().nikud, strip = stripT;
  box.innerHTML = '<div class="mut dafkey" style="text-align:center;font-size:12px">Simple text · tap a line for Rashi, Tosafot and the other mefarshim</div><div class="flow simple">' + S.data.segments.map(sg => segHTML({ idx: sg.idx, he: strip(sg.he) }, S.W.num(sg.idx), nc)).join('') + '</div>';
  window.__dafDone = { work: S.work, sec: S.sec, nikud, view: 'simple', stored: false, scale: 1, spacers: null, height: 0 };
}
// the renderer reckons the heights from areas; on a few pages one last line then lies on the wide lines under it: move those down
function tzApart(r, line) {
  const c = r.containers, h = { ...r.spacerHeights }, rects = (el, q) => [...el.querySelectorAll(q)].flatMap(x => [...x.getClientRects()]).filter(x => x.width > 2); let moved = false;
  const on = (A, B) => A.some(x => B.some(y => Math.min(x.right, y.right) - Math.max(x.left, y.left) > 3 && Math.min(x.bottom, y.bottom) - Math.max(x.top, y.top) > Math.min(x.height, y.height) * .3));
  for (let n = 0; n < 8; n++) {
    const m = rects(c.main.el, '.sg'), i = rects(c.inner.el, '.cs'), o = rects(c.outer.el, '.cs'), hit = [...(on(m, i) ? ['inner'] : []), ...(on(m, o) ? ['outer'] : [])], end = !hit.length && h.end > 0 && on(i, o);
    if (!hit.length && !end) break; moved = true;
    for (const x of end ? ['end'] : Math.abs(h.inner - h.outer) < 1 ? ['inner', 'outer'] : hit) { h[x] += line / 3; c.el.style.setProperty('--spacerHeights-' + x, h[x] + 'px'); }
  }
  if (moved) { c.el.style.height = 'auto'; c.el.style.height = Math.max(...['main', 'inner', 'outer'].map(x => c[x].el.offsetHeight)) + 'px'; }
  return moved;
}
async function renderDaf(box, nc) {
  const { data, sec } = S, isDaf = S.W.type === 'daf', amud = isDaf ? (sec.endsWith('a') ? 'a' : 'b') : 'a';
  const cfg = tzCfg(), isDefault = isDaf && !cfg.custom;
  const nikud = flags().nikud, view = (isDaf && dafView() !== 'live' && isDefault) ? 'page' : 'live';
  const strip = stripT;
  const main = data.segments.map(sg => segHTML({ idx: sg.idx, he: strip(sg.he) }, '', nc)).join('');
  const side = whos => { const ord = whos.slice(); return data.comments.filter(c => ord.includes(c.who)).map((c, k) => ({ c, k })).sort((a, b) => ((a.c.pos ?? a.c.idx) - (b.c.pos ?? b.c.idx)) || (ord.indexOf(a.c.who) - ord.indexOf(b.c.who)) || (a.k - b.k)).map(({ c }) => `<span class="cs" data-idx="${c.idx}" data-who="${esc(c.who)}">${ord.length > 1 ? `<span class="cn">${esc(HEWHO[c.who] || c.who)}</span> ` : ''}${dhBold(strip(c.he), c.who)}</span>`).join(' '); };
  const nm = l => l.map(w => HEWHO[w] || w).join(' · ') || '—';
  box.insertAdjacentHTML('afterbegin', `<div class="mut dafkey" style="text-align:center;font-size:12px">${view === 'page' ? 'צורת הדף' : 'Live layout'} · ${esc(nm(cfg.inner))} (inner) · ${esc(nm(cfg.outer))} (outer) — click any part for notes &amp; the full commentary · <button class="linkbtn" id="tzopen">⚙ Mefarshim</button></div>`);
  const tzb = $('#tzopen', box); if (tzb) tzb.onclick = mefarshimModal;
  const rs = pref.get('rs', true); const holder = document.createElement('div'); holder.id = 'daf'; if (rs) holder.className = 'rs';
  const wrap = document.createElement('div'); wrap.className = 'pagewrap'; wrap.append(holder); box.append(wrap);
  if (view === 'page') await ensureLayouts(S.work);
  const bcs = getComputedStyle(box), inW = box.clientWidth - (parseFloat(bcs.paddingLeft) || 0) - (parseFloat(bcs.paddingRight) || 0), fixed = view === 'page', avail = inW - 2; box.classList.add('tz');
  const s = window.__PRECOMPUTE ? 1 : (fixed ? Math.max(document.querySelector('.reader.xscan') ? 0.54 : PAGE_MIN, Math.min(1.15, avail / PAGE_W)) : 1);
  const width = fixed ? Math.round(PAGE_W * s) : Math.max(Math.min(520, inW), Math.min(960, inW - 2));
  const stored = fixed && isDefault && !cfg.inner.includes('Rashbam') && rs && !data.alt && !window.__PRECOMPUTE && window.DAF_LAYOUTS ? window.DAF_LAYOUTS[S.work + '|' + sec + '|' + (nikud ? 1 : 0) + '|f3'] : null;
  const k = fixed ? s : 1, px = v => (v * k) + 'px';
  const opts = {
    contentWidth: width + 'px', mainWidth: '46%', padding: { vertical: px(8), horizontal: px(14) }, innerPadding: px(4), outerPadding: px(4),
    fontFamily: { main: '"Frank Ruhl Libre",serif', inner: '"Frank Ruhl Libre",serif', outer: '"Frank Ruhl Libre",serif' },
    fontSize: { main: px(19), side: px(13) }, lineHeight: { main: px(27), side: px(17) }
  };
  if (stored) opts.preSpacers = { start: stored.start * k, inner: stored.inner * k, outer: stored.outer * k, end: stored.end * k, exception: stored.exception };
  const r = dafRenderer(holder, opts);
  try { await document.fonts.load('19px "Frank Ruhl Libre"'); await document.fonts.load('700 19px "Frank Ruhl Libre"'); await document.fonts.load('13px "Noto Rashi Hebrew"'); await document.fonts.load('13px "Frank Ruhl Libre"'); await document.fonts.ready; } catch { }
  if (!holder.isConnected) return;
  r.amud = '';   // always set the sides: the style is shared, and going from amud b to amud a kept Rashi on the wrong side
  r.render(main, side(cfg.inner), side(cfg.outer), amud);
  if (!(r.spacerHeights instanceof Error)) tzApart(r, 27 * k);
  window.__lastDaf = r;
  if (fixed) { wrap.classList.add('fixedpage'); S.fitW = avail; }
  window.__dafDone = { work: S.work, sec, nikud, view, spacers: r.spacerHeights, height: holder.offsetHeight, stored: !!stored, scale: k };
}
if (!window.__fitBound) {
  window.__fitBound = 1; let tm;
  window.addEventListener('resize', () => { clearTimeout(tm); tm = setTimeout(() => { if (S && S.W && S.W.type === 'daf' && S.fitW && $('#daf') && Math.abs(($('#text').clientWidth - 12) - S.fitW) > 24) renderText().then(paintHighlights); }, 250); });
}
function paintHighlights() {
  $$('.w.hl').forEach(w => { w.classList.remove('hl', 'me'); w.removeAttribute('title'); });
  for (const n of S.notes) {
    if (n.ws == null || n.we == null || n.work !== S.work || n.sec !== S.sec) continue;
    const seg = $(`.sg[data-idx="${n.idx}"]`); if (!seg) continue;
    for (let k = n.ws; k <= n.we; k++) { const w = $(`.w[data-w="${k}"]`, seg); if (w) { w.classList.add('hl'); if (ME && n.user_id === ME.id) w.classList.add('me'); w.title = (n.title || n.body).slice(0, 80) + ' — ' + n.author; } }
  }
}
async function loadSectionNotes() {
  try { S.notes = (await api(`/notes?work=${S.work}&sec=${encodeURIComponent(S.sec)}&limit=200`)).notes; } catch { S.notes = []; }
  paintHighlights();
}
let selBtn = null;
function onSelect() {
  if (selBtn) { selBtn.remove(); selBtn = null; }
  const sel = getSelection(); if (!sel.rangeCount || sel.isCollapsed) return;
  const rg = sel.getRangeAt(0);
  const sa = $$('.sg').find(g => rg.intersectsNode(g)); if (!sa) return;   // first segment touched by the selection
  const words = $$('.w', sa).filter(w => !w.classList.contains('pet') && !w.classList.contains('set') && rg.intersectsNode(w) && rg.toString().includes(w.textContent.trim().slice(0, 2)));
  if (!words.length) return;
  const ws = +words[0].dataset.w, we = +words[words.length - 1].dataset.w, idx = +sa.dataset.idx;
  const quote = $$('.w', sa).filter(w => +w.dataset.w >= ws && +w.dataset.w <= we).map(w => w.textContent).join(' ');
  const r = sel.getRangeAt(0).getBoundingClientRect();
  selBtn = h(`<button class="selbtn sm">＋ ${t('addnote')}</button>`); selBtn.style.top = (window.scrollY + r.bottom + 6) + 'px'; selBtn.style.left = Math.max(8, window.scrollX + r.left) + 'px';
  selBtn.onmousedown = e => e.preventDefault();
  selBtn.onclick = () => { selBtn.remove(); selBtn = null; getSelection().removeAllRanges(); noteModal({ idx, ws, we, quote }); };
  document.body.append(selBtn);
}
document.addEventListener('mousedown', e => { if (selBtn && e.target !== selBtn) { selBtn.remove(); selBtn = null; } });
function selectSeg(idx, tab, who, cl) {
  S.sel = idx; if (tab) S.tab = tab; S.openWho = who || null; S.selCl = cl == null ? null : cl;
  $$('.w.clsel').forEach(x => x.classList.remove('clsel'));
  if (idx && S.selCl != null) $$(`.sg[data-idx="${idx}"] .w[data-cl="${S.selCl}"]`).forEach(x => x.classList.add('clsel'));
  $$('.sg').forEach(r => r.classList.toggle('sel', +r.dataset.idx === idx));
  if (idx) { const r = $(`.sg[data-idx="${idx}"]`); if (r && !tab) r.scrollIntoView({ block: 'nearest' }); }
  history.replaceState(null, '', `#/read/${S.work}/${S.sec}${idx ? '/' + idx : ''}`);
  renderSide(); TWX.mark(idx);
  if (TWX.sheet() && $('#side')) { $('#side').classList.toggle('open', !!idx); const bd = $('#bd'); if (bd) bd.hidden = !idx; }
}
function linkCount(sel, xr) {
  const L = S.links || { links: [], incoming: [] }, noise = l => { const s = (l.to && l.to.sefaria) || (l.from && l.from.sefaria) || ''; return /Dictionary|Jastrow|Footnotes to the English|Lexicon|Klein Dictionary/i.test(s); }, okc = l => (l.confidence ?? 1) >= 0.6 && !noise(l);
  const n = L.links.filter(l => ((l.from && l.from.idx) || 0) === sel && okc(l)).length + L.incoming.filter(l => ((l.to && l.to.idx) || 0) === sel && okc(l)).length;
  return n || xr.reduce((a, x) => a + x.items.length, 0);
}
function renderSide() {
  const { data, sel, W } = S, side = $('#side');
  const hidden = new Set(pref.get('hiddenWho', []));
  const whoBlock = (who, list, open) => { const d = h(`<details class="cm" ${open ? 'open' : ''}><summary>${esc(HEWHO[who] || who)} <span class="mut">${HEWHO[who] ? esc(who) + ' · ' : ''}${list.length}</span></summary><div class="cmt-tools"><a href="#/shelf/${S.work}/${encodeURIComponent(S.sec)}/${encodeURIComponent(who)}">Read ${esc(who)} on its own page ↗</a></div></details>`); list.forEach(c => { const x = document.createElement('div'); x.className = 'cmt'; x.innerHTML = dhBold(c.he, who); d.append(x); }); return d; };
  if (!sel) {
    side.innerHTML = `<div class="inner"><p class="mut">${lang === 'he' ? `לחצו על ${t('seg')} כדי לראות את המפרשים והקישורים. סמנו מילים כדי לצרף להן הערה.` : `Click a ${t('seg').toLowerCase()} to see its commentary and links. Select words to attach a note to them.`}</p><div id="pgc"></div><h2 style="font-size:17px">${t('notes')} — ${W.label(S.sec)}</h2><div id="nb"></div></div>`;
    const pg = data.comments.filter(c => c.idx === 0);
    if (pg.length) {
      const by = {}; pg.forEach(c => (by[c.who] = by[c.who] || []).push(c));
      const box = $('#pgc', side); box.innerHTML = '<h2 style="margin:6px 0;font-size:17px">Commentary on the whole page</h2><p class="mut" style="font-size:12px">These mefarshim are organized by their own sections, so they are not tied to a single line here.</p>';
      Object.keys(by).sort(whoSort).forEach(who => box.append(whoBlock(who, by[who], false)));
    }
    notesBrowser($('#nb', side), { scope: 'page' }); return;
  }
  const cmAll = data.comments.filter(c => c.idx === sel), xr = data.xrefs.filter(x => x.idx === sel);
  const hasCl = !!(data.clauses && data.clauses[sel]) && S.selCl != null;
  const cm = hasCl ? cmAll.filter(c => c.cl == null || c.cl === S.selCl) : cmAll;
  const clText = hasCl ? $$(`.sg[data-idx="${sel}"] .w[data-cl="${S.selCl}"]`).map(x => x.textContent).join(' ') : '';
  const tabBtn = (k, label) => `<button role="tab" aria-selected="${S.tab === k}" data-tab="${k}" class="${S.tab === k ? 'on' : ''}">${label}</button>`;
  side.innerHTML = `<div class="sidehead"><div class="bar"><b class="he">${esc(secLabel(S.work, S.sec))} · ${W.num(sel)}</b><button class="ghost sm" id="clr" aria-label="Close panel">✕</button></div>
    <div class="tabs" role="tablist">${tabBtn('commentary', `${t('commentary')} (${cm.length})`)}${tabBtn('links', `${t('links')} (${linkCount(sel, xr)})`)}${tabBtn('notes', t('notes'))}</div></div><div class="inner" id="tb" role="tabpanel"></div>`;
  $('#clr', side).onclick = () => selectSeg(null);
  $$('.tabs button', side).forEach(b => b.onclick = () => { S.tab = b.dataset.tab; renderSide(); });
  const tb = $('#tb', side);
  if (S.tab === 'commentary') {
    if (hasCl) { const nb = h(`<div class="clbanner"><span>Mefarshim on this phrase: <b class="he">${esc(clText)}</b>${cmAll.length > cm.length ? (lang === 'he' ? ` · ${cmAll.length - cm.length} נוספים בחלקים אחרים` : ` · ${cmAll.length - cm.length} more on other parts of this ${t('seg').toLowerCase()}`) : ''}</span> <button class="ghost sm" id="allcl">${lang === 'he' ? 'כל ה' + esc(t('seg')) : 'Whole ' + esc(t('seg').toLowerCase())}</button></div>`); tb.append(nb); $('#allcl', nb).onclick = () => { S.selCl = null; $$('.w.clsel').forEach(x => x.classList.remove('clsel')); renderSide(); }; }
    if (!cm.length) tb.insertAdjacentHTML('beforeend', '<p class="mut">No imported commentary on this segment.</p>');
    const by = {}; cm.forEach(c => (by[c.who] = by[c.who] || []).push(c));
    const whos = Object.keys(by).sort(whoSort);
    if (whos.length > 3) {
      const chips = h(`<div class="who-chips" role="group" aria-label="Choose which mefarshim to show">${whos.map(w => `<button class="ghost" data-w="${esc(w)}" aria-pressed="${!hidden.has(w)}" title="Show or hide ${esc(w)}">${esc(HEWHO[w] || w)}</button>`).join('')}</div>`);
      chips.onclick = e => { const b = e.target.closest('[data-w]'); if (!b) return; const w = b.dataset.w, hs = new Set(pref.get('hiddenWho', [])); hs.has(w) ? hs.delete(w) : hs.add(w); pref.set('hiddenWho', [...hs]); renderSide(); };
      tb.append(chips);
      const tools = h('<div class="sidetools"><button class="ghost sm" id="expall">Expand all</button><button class="ghost sm" id="colall">Collapse all</button><button class="ghost sm" id="showall">Show all mefarshim</button></div>');
      tb.append(tools); $('#expall', tools).onclick = () => $$('details.cm', tb).forEach(d => d.open = true); $('#colall', tools).onclick = () => $$('details.cm', tb).forEach(d => d.open = false);
      $('#showall', tools).onclick = () => { pref.set('hiddenWho', []); renderSide(); };
    }
    const shown = whos.filter(w => !hidden.has(w));
    shown.forEach((who, k) => tb.append(whoBlock(who, by[who], S.openWho ? who === S.openWho : k === 0)));
    if (whos.length && !shown.length) tb.insertAdjacentHTML('beforeend', '<p class="mut">All mefarshim are hidden. Use "Show all mefarshim".</p>');
    if (window.VISUALS) VISUALS.side(tb, sel);
  } else if (S.tab === 'links') {
    if (renderLinksTab(tb, sel)) { /* new connections shown */ } else if (!xr.length) tb.innerHTML = '<p class="mut">No cross-reference links for this segment yet. Links for the newer books (everything except Shemos, Mishnah Berakhos and Gemara Berakhos) are still being imported and checked.</p>';
    if (xr.length) tb.insertAdjacentHTML('beforeend', '<p class="mut" style="font-size:12px">Imported from the Sefaria link graph. Opens the source on Sefaria.</p>');
    const order = ['Commentary', 'Talmud', 'Mishnah', 'Tosefta', 'Midrash', 'Halakhah', 'Tanakh', 'Targum', 'Kabbalah', 'Chasidut', 'Musar', 'Jewish Thought', 'Responsa', 'Liturgy'];
    xr.sort((a, b) => (order.indexOf(a.cat) + 1 || 99) - (order.indexOf(b.cat) + 1 || 99)).forEach(x => {
      tb.append(h(`<div><div class="xcat">${esc(x.cat)}</div>${x.items.map(i => `<a class="xi" target="_blank" rel="noopener" href="https://www.sefaria.org/${encodeURIComponent(i.r.replace(/ /g, '_'))}?lang=he" title="${esc(i.r)}">${esc(i.h || i.t)}${i.n > 1 ? ` <span class="mut">×${i.n}</span>` : ''}</a>`).join('')}</div>`));
    });
  } else {
    tb.append(h(`<div class="row"><button id="an">＋ ${t('addnote')}</button></div>`)); $('#an', tb).onclick = () => noteModal({ idx: sel });
    const nb = h('<div></div>'); tb.append(nb); notesBrowser(nb, { scope: 'verse' });
  }
}
// ---------- notes browser (filters + list)
async function notesBrowser(root, init) {
  const f = { scope: init.scope || 'verse', author: '', level: '', kind: '', answered: '', tag: '', q: '', sort: 'votes', mine: '' };
  let facets = { authors: [], levels: [], tags: [] }; try { facets = await api('/facets'); } catch { }
  root.innerHTML = `<div class="filters"><input data-f="q" type="search" placeholder="Search these notes" aria-label="Search these notes"><select data-f="sort" aria-label="Sort notes"><option value="votes">Top voted</option><option value="new">Newest</option><option value="long">Longest</option><option value="idx">By position</option></select></div>
   <details class="fl"><summary>Filters</summary><div class="filters">
   <select data-f="scope" aria-label="Where"><option value="verse">This ${S.sel ? 'segment' : 'page'}</option><option value="page">This page</option><option value="work">Whole book</option></select>
   <select data-f="kind" aria-label="Type"><option value="">All types</option><option value="note">Notes</option><option value="question">Questions</option></select>
   <select data-f="answered" aria-label="Answer state"><option value="">Any answer state</option><option value="0">Unanswered</option><option value="1">Answered</option></select>
   <select data-f="level" aria-label="Author level"><option value="">Any level</option>${facets.levels.map(l => `<option value="${l.level}">${esc(LEVELS[l.level] || l.level)} (${l.c})</option>`).join('')}</select>
   <select data-f="author" aria-label="Author"><option value="">Any author</option>${facets.authors.map(a => `<option>${esc(a.name)}</option>`).join('')}</select>
   <select data-f="tag" aria-label="Topic"><option value="">Any topic</option>${facets.tags.map(a => `<option>${esc(a.tag)}</option>`).join('')}</select>
   <label class="chk"><input type="checkbox" data-f="mine"> Only my notes</label></div></details><div class="nl" aria-live="polite"></div>`;
  if (init.scope === 'page' && !S.sel) $('[data-f=scope]', root).value = 'page'; else if (S.sel) $('[data-f=scope]', root).value = 'verse';
  const load = async () => {
    $$('[data-f]', root).forEach(e => f[e.dataset.f] = e.type === 'checkbox' ? (e.checked ? '1' : '') : e.value);
    const p = new URLSearchParams({ work: S.work, sort: f.sort }); if (f.scope !== 'work') p.set('sec', S.sec);
    if (f.scope === 'verse' && S.sel) p.set('idx', S.sel);
    ['author', 'level', 'kind', 'answered', 'tag', 'q', 'mine'].forEach(k => f[k] && p.set(k, f[k]));
    const nl = $('.nl', root); nl.innerHTML = '<p class="mut">…</p>';
    try { const { notes } = await api('/notes?' + p); nl.innerHTML = notes.length ? '' : '<p class="mut">No notes here yet. Be the first!</p>'; notes.forEach(n => nl.append(noteCard(n, { onchange: load }))); }
    catch (e) { nl.innerHTML = '<p class="err">' + esc(e.message) + '</p>'; }
  };
  $$('[data-f]', root).forEach(e => e.onchange = load); $('[data-f=q]', root).oninput = (() => { let tm; return () => { clearTimeout(tm); tm = setTimeout(load, 350); }; })();
  load();
}
function noteCard(n, ctx) {
  const mine = ME && n.user_id === ME.id, isQ = n.kind === 'question';
  const el = h(`<div class="note ${isQ ? 'q' : ''} ${mine ? 'mine' : ''}" id="n${n.id}">
   <div class="meta"><b>${isQ ? '❓ Question' : n.kind === 'answer' ? '✔ Answer' : n.kind === 'comment' ? '💬' : '📝 Note'}</b><span>${esc(n.author)}</span>
   <span class="badge ${PROS.includes(n.level) ? 'pro' : ''}" title="self-declared">${esc(LEVELS[n.level] || n.level)}</span>
   ${n.visibility !== 'public' ? `<span class="badge priv">${esc(n.visibility)}</span>` : ''}<span>${ago(n.created)}</span>${n.accepted ? '<span class="badge pro">accepted ✓</span>' : ''}${n.dups ? `<span class="badge priv">duplicate? ×${n.dups}</span>` : ''}
   ${(ALIAS[n.work] || n.work) !== S.work || n.sec !== S.sec ? `<a href="#/read/${ALIAS[n.work] || n.work}/${n.sec}/${n.idx}">${esc(secLabel(n.work, n.sec))} · ${n.idx}</a>` : ''}</div>
   ${n.title ? `<div><b>${esc(n.title)}</b></div>` : ''}${n.quote ? `<div class="quote">${esc(n.quote)}</div>` : ''}<div class="body-t">${esc(n.body)}</div>
   <div>${(n.tags || '').split(',').filter(Boolean).map(x => `<span class="tag">${esc(x)}</span>`).join('')}</div>
   ${n.links?.length ? `<div class="mut" style="font-size:12px">↔ ${n.links.map(l => `<a href="#/read/${ALIAS[l.work] || l.work}/${l.sec}/${l.idx}">${esc(secLabel(l.work, l.sec))}${l.idx ? ' · ' + l.idx : ''}</a>`).join(' · ')}</div>` : ''}
   <div class="acts"><span class="vote"><button data-v="1" class="${n.myvote === 1 ? 'on' : ''}">▲</button><b class="sc">${n.score}</b><button data-v="-1" class="${n.myvote === -1 ? 'on' : ''}">▼</button></span>
   <button class="ghost sm" data-a="reply">${isQ ? t('answer') : t('comment')}</button>
   ${n.replies ? `<button class="ghost sm" data-a="open">${n.replies} ${n.replies === 1 ? 'reply' : 'replies'}</button>` : ''}
   ${isQ ? `<button class="ghost sm" data-a="dup">${t('dup')}</button>` : ''}${n.kind === 'answer' && ctx.asker && !n.accepted ? `<button class="ghost sm" data-a="acc">${t('accept')}</button>` : ''}
   ${mine ? `<button class="ghost sm" data-a="del">${t('del')}</button>` : `<button class="ghost sm" data-a="rep" title="Report this note as inappropriate">Report</button>`}</div><div class="replies"></div></div>`);
  $$('[data-v]', el).forEach(b => b.onclick = async () => { if (!await needLogin()) return; try { const v = +b.dataset.v; const r = await api(`/notes/${n.id}/vote`, { body: { v: n.myvote === v ? 0 : v } }); ctx.onchange?.(); } catch (e) { toast(e.message); } });
  $$('.tag', el).forEach(tg => tg.onclick = () => { const s = $('[data-f=tag]'); if (s) { if (![...s.options].some(o => o.value === tg.textContent)) s.append(new Option(tg.textContent)); s.value = tg.textContent; s.onchange(); } });
  const open = async () => { const box = $('.replies', el); box.innerHTML = ''; const { notes } = await api('/notes?parent=' + n.id + '&sort=idx&limit=100'); notes.sort((a, b) => (b.accepted - a.accepted) || (b.score - a.score)); notes.forEach(r => box.append(noteCard(r, { onchange: open, asker: mine && isQ }))); };
  el.addEventListener('click', async e => {
    const b = e.target.closest('[data-a]'); if (!b) return; const a = b.dataset.a;
    if (a === 'open') open();
    if (a === 'rep') { if (!await needLogin()) return; const why = prompt('Why are you reporting this? (spam, offensive, wrong place...)'); if (why !== null) try { await api(`/notes/${n.id}/report`, { body: { reason: why } }); toast('Thanks - reported'); } catch (er) { toast(er.message); } }
    if (a === 'reply') { if (!await needLogin()) return; replyModal(n, async () => { await open(); ctx.onchange?.(); }); }
    if (a === 'dup') { if (!await needLogin()) return; const of = prompt('Id of the original question (see its #id):'); if (of) try { await api(`/notes/${n.id}/dup`, { body: { of: +of } }); toast('Flagged'); ctx.onchange?.(); } catch (er) { toast(er.message); } }
    if (a === 'acc') try { await api(`/notes/${n.id}/accept`, { body: {} }); ctx.onchange?.(); } catch (er) { toast(er.message); }
    if (a === 'del' && confirm('Delete this note and its replies?')) try { await api(`/notes/${n.id}/delete`, { body: {} }); ctx.onchange?.(); S && loadSectionNotes(); } catch (er) { toast(er.message); }
  });
  if (n.answers) setTimeout(open, 0);
  return el;
}
function replyModal(n, done) {
  const isQ = n.kind === 'question';
  const d = modal(`<h3>${isQ ? t('answer') : t('comment')} <span class="mut" style="font-size:13px">→ #${n.id}</span></h3><textarea id="rb" maxlength="8000"></textarea>
    <div class="row"><label>Visible to</label><select id="rv"><option value="public">Everyone</option><option value="professionals">Professionals only</option></select>
    ${isQ ? '<label><input type="checkbox" id="rc"> comment only (not an answer)</label>' : ''}</div><div class="row"><button id="rs">${t('add')}</button><button class="ghost" id="rx">${t('cancel')}</button></div>`);
  $('#rx', d).onclick = closeModal;
  $('#rs', d).onclick = async () => { try { await api('/notes', { body: { parent_id: n.id, work: n.work, sec: n.sec, idx: n.idx, kind: $('#rc', d)?.checked ? 'comment' : (isQ ? 'answer' : 'comment'), body: $('#rb', d).value, visibility: $('#rv', d).value } }); closeModal(); done(); } catch (e) { toast(e.message); } };
}
async function noteModal(a) {
  if (!await needLogin()) return;
  let groups = []; try { groups = (await api('/groups')).groups; } catch { }
  const d = modal(`<h3>${t('addnote')} <span class="mut" style="font-size:13px">${esc(secLabel(S.work, S.sec))} · ${a.idx}</span></h3>
    ${a.quote ? `<div class="quote">${esc(a.quote)}</div>` : '<p class="mut" style="font-size:12px">Tip: select specific words in the text first to anchor the note to them.</p>'}
    <div class="row"><label>Type</label><select id="nk"><option value="note">📝 Note / insight</option><option value="question">❓ Question</option></select></div>
    <div class="row"><label>Title</label><input id="nt" maxlength="200" placeholder="optional short title"></div><textarea id="nb" maxlength="8000" placeholder="Write here…"></textarea>
    <div class="row"><label>Visible to</label><select id="nv"><option value="public">Everyone</option><option value="private">Only me (private)</option><option value="professionals">Professionals only (avreich+)</option><option value="group">A group</option></select>
    <select id="ng" hidden>${groups.map(g => `<option value="${g.id}">${esc(g.name)}</option>`).join('') || '<option value="">(no groups — join one in My page)</option>'}</select></div>
    <div class="row"><label>Topics</label><input id="ntg" placeholder="comma separated — topics are also added automatically"></div>
    <div class="row"><label>Also link to</label><select id="lw"><option value="">— nothing —</option>${Object.entries(WORKS).map(([k, w]) => `<option value="${k}">${w.he}</option>`).join('')}</select><select id="ls" hidden></select><input id="li" type="number" min="0" placeholder="# verse/line" hidden style="max-width:110px"></div>
    <div class="row"><button id="ns">${t('add')}</button><button class="ghost" id="nx">${t('cancel')}</button></div>`);
  $('#nv', d).onchange = e => $('#ng', d).hidden = e.target.value !== 'group';
  $('#lw', d).onchange = e => { const w = e.target.value, ls = $('#ls', d); ls.hidden = $('#li', d).hidden = !w; if (w) ls.innerHTML = WORKS[w].secs.map(s => `<option value="${s}">${WORKS[w].label(s)}</option>`).join(''); };
  $('#nx', d).onclick = closeModal;
  $('#ns', d).onclick = async () => {
    const lw = $('#lw', d).value, links = lw ? [{ work: lw, sec: $('#ls', d).value, idx: +$('#li', d).value || 0 }] : [];
    try {
      const r = await api('/notes', { body: { work: S.work, sec: S.sec, idx: a.idx, ws: a.ws, we: a.we, quote: a.quote, kind: $('#nk', d).value, title: $('#nt', d).value, body: $('#nb', d).value, visibility: $('#nv', d).value, group_id: $('#ng', d).value, tags: $('#ntg', d).value, links } });
      closeModal(); toast('Posted · topics: ' + r.tags.join(', ')); await loadSectionNotes(); const c = await api(`/section?work=${S.work}&sec=${encodeURIComponent(S.sec)}`); S.data.noteCounts = c.noteCounts; renderText(); selectSeg(a.idx, 'notes');
    } catch (e) { toast(e.message); }
  };
}
// ---------- search
// the subject the question is about (343 hand-made topics, matched by words and by meaning), shown above the paragraphs
async function topicInSearch(q) {
  if (PROFILE.lean || q.trim().split(/\s+/).length > 14) return;
  try {
    const j = await api('/topics?q=' + encodeURIComponent(q)), T = (j.topics || []).filter(t => t.score >= (/words/.test(t.how) ? 0.8 : 0.74)).slice(0, 3); if (!T.length || !$('#so-r') || $('#sq').value.trim() !== q.trim()) return;
    const d = await api('/topics/' + encodeURIComponent(T[0].id)).catch(() => null), refs = [];
    for (const arr of Object.values((d && d.passages) || {})) for (const x of (Array.isArray(arr) ? arr : arr.items || [])) if (x.w && (pref.get('kab', false) || !/^kabbalah-/.test(x.w)) && WORKS[x.w] && !WORKS[x.w].hid) refs.push(x);
    const he = lang === 'he', nm = t => he ? t.he : `${t.en} · ${t.he}`;
    $('#so-r').insertAdjacentHTML('beforebegin', `<div class="card tpin"><span class="mut">${/words/.test(T[0].how) ? (he ? 'נושא' : 'Topic') : (he ? 'אולי הנושא' : 'Perhaps the topic')}</span> <a class="tpin1" href="#/topics/${esc(T[0].id)}">${esc(nm(T[0]))}</a>${T[0].d && !he ? `<div class="mut">${esc(T[0].d)}</div>` : ''}${refs.length ? `<div class="chips">${refs.slice(0, 8).map(x => `<a class="chip he" href="#/read/${esc(x.w)}/${esc(x.s)}${x.i ? '/' + (+x.i) : ''}">${esc(secLabel(x.w, x.s))}</a>`).join('')}</div>` : ''}${T.length > 1 ? `<div class="mut" style="margin-top:6px">${he ? 'אולי גם' : 'Also'}: ${T.slice(1).map(t => `<a href="#/topics/${esc(t.id)}">${esc(nm(t))}</a>`).join(' · ')}</div>` : ''}</div>`);
  } catch { /* results stand without it */ }
}
// seforim whose own name is what was typed ("turei even", "aruch laner sukkah"): shown above the text results
function seferInSearch(q) {
  const nrm = x => String(x || '').toLowerCase().replace(/[\u0591-\u05c7'"׳״”’]/g, '').replace(/\bon\b|(^| )על(?= )/g, ' ').replace(/[^a-z\u05d0-\u05ea0-9]+/g, ' ').trim(), Q = nrm(q).split(' ').filter(Boolean); if (!Q.length) return;
  const set = new Set(Q.flatMap(w => [w, w.replace(/^ה(?=...)/, '')])), hit = LIB().map(([id, W]) => { let n = 0; for (const t of [W.he, W.en]) { const T = nrm(t).replace(/^(גמרא|משנה|מסכת|תלמוד ירושלמי|jerusalem talmud|mishnah) (?=.)/, '').split(' ').filter(w => w.length > 1); if (!T.length) continue; const m = T.filter(w => set.has(w) || set.has(w.replace(/^ה(?=...)/, ''))).length; if (m === T.length && (m > 1 || Q.length === 1)) n = Math.max(n, 10 + m); else if ((m === Q.length && m > 1) || (T.length > 2 && set.has(T[0]) && set.has(T[1]))) n = Math.max(n, m); } return [n, id, W]; }).filter(x => x[0]).sort((a, b) => b[0] - a[0]).slice(0, 8); if (!hit.length) return;
  const h2 = $$('h2', app)[0]; if (h2) h2.insertAdjacentHTML('beforebegin', `<div class="card" id="so-sefer"><b>${lang === 'he' ? 'ספרים בשם הזה' : 'Seforim with this name'}</b><div>${hit.map(([, id, W]) => `<a class="chip he" href="#/read/${id}/${encodeURIComponent(W.secs[0])}">${esc(W.he)}</a>`).join(' ')}</div></div>`);
}
async function searchPage(q) {
  const o = window._so || (window._so = { layer: 'all', pref: false, phrase: false, cat: '', book: '', who: '', sort: 'relevance' });
  // book filter: a box that narrows as you type (a list of about 2,700 books was unusable on a phone)
  const BL = {}, BID = {}, seen = {}; LIB().forEach(([id]) => { const n = WORKS[id].he || WORKS[id].en || id; seen[n] = (seen[n] || 0) + 1; });
  LIB().forEach(([id]) => { const W = WORKS[id], n = W.he || W.en || id, l = seen[n] > 1 ? n + ' · ' + (W.en || id) : n; BL[id] = l; BID[l] = id; if (W.en) BID[W.en] = BID[W.en] || id; });
  const bookOpts = Object.keys(BL).map(id => `<option value="${esc(BL[id])}">${WORKS[id].en && WORKS[id].en !== BL[id] ? esc(WORKS[id].en) : ''}</option>`).join('');
  const bookId = v => { v = String(v || '').trim(); return v ? (BID[v] || (WORKS[v] ? v : '')) : ''; };
  const card = x => `<div class="card"><a href="#/read/${ALIAS[x.work] || x.work}/${x.sec}/${x.idx}">${esc(secLabel(x.work, x.sec))} · ${x.idx}</a>${x.kind === 'comm' ? ` <span class="pill">${esc(x.who)}</span>` : ''}${x.fuzzy ? ` <span class="pill fzp" title="Matched by close spelling">~ ${esc((x.matched || []).join(', '))}</span>` : ''}<div class="he">${x.kind ? x.he : esc(String(x.he).replace(/<[^>]+>/g, ''))}</div></div>`;
  async function run(after) {
    const qs = new URLSearchParams({ q, layer: o.layer }); if (o.sort && o.sort !== 'relevance') qs.set('sort', o.sort); if (o.pref) qs.set('pref', '1'); if (o.phrase) qs.set('phrase', '1');
    if (o.cat) qs.set('cat', o.cat); if (o.book) qs.set('book', o.book); if (o.who) qs.set('who', o.who); if (after) qs.set('after', after);
    if (!pref.get('kab', false) && !o.cat && !o.book) qs.set('kab', '0');
    const res = await api('/search?' + qs); res.text = PROFILE.hits(res.text || []); return res;
  }
  $('#sq').value = q; app.innerHTML = `<h1 style="font-size:28px">Search: ${esc(q)}</h1><p class="mut">…</p>`;
  try {
    const r = await run('');
    const sug = (r.suggest || []).map(x => `<a href="#/search?q=${encodeURIComponent(x.q)}" class="chip sugchip" title="${esc(x.why || '')}">${esc(x.q)}</a>`).join(' ');
    const exl = r.meta && r.meta.idea ? `<p class="mut">${lang === 'he' ? 'חיפוש לפי הרעיון — מציג תוצאות עבור' : 'Searching by idea — showing results for'}: ${r.meta.idea.he.map(h => `<a class="chip he" href="#/search?q=${encodeURIComponent(h)}">${esc(h)}</a>`).join(' ')}${/^ai/.test(r.meta.idea.via) ? ` <span class="pill">AI</span>` : ''}</p>` : '';
    const trl = r.meta && r.meta.translit ? `<p class="mut">Showing results for <b class="he">${esc(r.meta.translit)}</b></p>` : '';
    app.innerHTML = `<h1 style="font-size:28px">Search: ${esc(q)}</h1>${sug ? `<p class="suggest">Did you mean: ${sug}</p>` : ''}${exl}${trl}
      <div class="card" style="font-size:13px"><div class="row"><label>In</label><select id="so-l"><option value="all">text + commentary</option><option value="base">text only</option><option value="comm">commentary only</option></select>
      <select id="so-c"><option value="">all categories</option><option value="tanakh">Tanakh</option><option value="mishnah">Mishnah</option><option value="bavli">Talmud Bavli</option><option value="yerushalmi">Yerushalmi</option><option value="tosefta">Tosefta</option><option value="midrash">Midrash</option><option value="halakhah">Halakhah</option><option value="kabbalah">Kabbalah</option><option value="chasidut">Chasidut</option><option value="musar">Musar</option><option value="liturgy">Liturgy</option></select>
      <input id="so-b" list="so-bl" autocomplete="off" placeholder="${lang === 'he' ? 'כל הספרים (הקלידו שם)' : 'all books (type a name)'}" aria-label="${lang === 'he' ? 'ספר' : 'Book'}" style="max-width:220px"><datalist id="so-bl">${bookOpts}</datalist><input id="so-w" placeholder="commentator (e.g. Rashi)" style="max-width:170px" value="${esc(o.who)}"></div>
      <div class="row"><label for="so-s">Sort</label><select id="so-s"><option value="relevance">relevance</option><option value="reading">reading order</option></select>
      <details class="tips"><summary>Search tips</summary><ul><li>Several words: all must appear (closest first)</li><li>"in quotes": exact phrase</li><li>-word: leave a word out</li><li>near:3 : all words within 3 words</li><li>You can type in Latin letters (bereshis, shema yisroel) and misspell: close spellings are found too</li></ul></details></div>
      <div class="row"><label><input type="checkbox" id="so-p" ${o.pref ? 'checked' : ''}> ignore prefixes (ו ה ב כ ל מ ש)</label><label><input type="checkbox" id="so-x" ${o.phrase ? 'checked' : ''}> exact phrase</label><button class="sm" id="so-g">Search</button><span class="mut">Nikud, trop, punctuation and final letters are ignored.</span></div></div>
      <h2 style="font-size:20px">Text &amp; commentary (${r.text.length}${r.more ? '+' : ''})</h2>${!o.cat && !o.book && !PROFILE.lean ? `<p class="kabn"><span>${pref.get('kab', false) ? (lang === 'he' ? 'הקבלה כלולה בחיפוש' : 'Kabbalah is included in the search') : (lang === 'he' ? 'קבלה כבויה כברירת מחדל' : 'Kabbalah is off by default')}</span> <button type="button" class="ghost sm" id="so-kab" role="switch" aria-checked="${pref.get('kab', false)}">${pref.get('kab', false) ? (lang === 'he' ? 'כיבוי' : 'Turn off') : (lang === 'he' ? 'הפעלה' : 'Turn on')}</button></p>` : ''}<div id="so-r">${r.text.map(card).join('') || '<p class="mut">No matches in the text.</p>'}</div>${r.more ? '<button class="ghost" id="so-m">More results</button>' : ''}
      <h2 style="font-size:20px">Notes (${r.notes.length})</h2>` + (r.notes.map(n => `<div class="card"><a href="#/read/${ALIAS[n.work] || n.work}/${n.sec}/${n.idx}">${esc(secLabel(n.work, n.sec))} · ${n.idx}</a> <span class="mut">${esc(n.author)} · ${esc(LEVELS[n.level] || n.level)}</span><div><b>${esc(n.title || '')}</b></div><div class="body-t">${esc(n.body.slice(0, 300))}</div></div>`).join('') || '<p class="mut">No matching notes.</p>');
    $('#so-l').value = o.layer; $('#so-s').value = o.sort || 'relevance'; $('#so-c').value = o.cat; $('#so-b').value = o.book ? (BL[o.book] || o.book) : '';
    $('#so-g').onclick = () => { o.layer = $('#so-l').value; o.cat = $('#so-c').value; o.book = bookId($('#so-b').value); o.who = $('#so-w').value.trim(); o.sort = $('#so-s').value; o.pref = $('#so-p').checked; o.phrase = $('#so-x').checked; searchPage(q); };
    const mb = $('#so-m'); let nxt = r.next;
    if (mb) mb.onclick = async () => { mb.disabled = true; try { const r2 = await run(nxt); $('#so-r').insertAdjacentHTML('beforeend', r2.text.map(card).join('')); nxt = r2.next; if (!r2.more) mb.remove(); else mb.disabled = false; } catch (e) { toast(e.message); mb.disabled = false; } };
    if ($('#so-kab')) $('#so-kab').onclick = () => { pref.set('kab', !pref.get('kab', false)); searchPage(q); };
    seferInSearch(q); topicInSearch(q); if (window.authorInSearch) authorInSearch(q, app);
    if (window.shiurimInSearch) shiurimInSearch(q, app);
  } catch (e) { app.innerHTML = '<p class="err">' + esc(e.message) + '</p>'; }
}

// ---------- about / licenses, terms, privacy
async function aboutPage() {
  document.title = 'About & licenses — Torah World';
  const opts = LIB().sort((a, b) => (a[1].order ?? 0) - (b[1].order ?? 0)).map(([id, w]) => `<option value="${esc(id)}">${esc(w.he)} — ${esc(w.en)}</option>`).join('');
  if (lang === 'he' && window.HE) { document.title = 'אודות ורישיונות — עולם התורה'; app.innerHTML = HE.ABOUT(opts); } else
  app.innerHTML = `<h1 style="font-size:30px">About &amp; licenses</h1>
  <div class="card"><h2 style="font-size:19px">What this is</h2><p>Torah World is a free, non-commercial site for learning Tanach, Mishnah, Gemara and many other sefarim with their mefarshim, with notes, questions and answers anchored to exact words, and a chavrusa board.</p>
  <h2 style="font-size:19px">Where the texts come from</h2><p>All texts and commentaries come from <a href="https://www.sefaria.org" target="_blank" rel="noopener">Sefaria</a>'s official open data export. Every text keeps its own license (Public Domain, CC0, CC-BY, CC-BY-SA or CC-BY-NC) and its own credit, shown below for each book and also under every page you read. Texts whose license is unknown or restricted are not copied. Because some texts are CC-BY-NC, the whole site is <b>non-commercial</b>.</p>
  <h2 style="font-size:19px">Code</h2><p>The site's code is published at <a href="https://github.com/yosef-ephriem-rosner/torah-world-public-side" target="_blank" rel="noopener">github.com/yosef-ephriem-rosner/torah-world-public-side</a> under the PolyForm Noncommercial License. The Vilna-style page layout uses the open-source <a href="https://github.com/TalmudLab/daf-renderer" target="_blank" rel="noopener">daf-renderer</a> (MIT); fonts are Frank Ruhl Libre and Noto Rashi Hebrew (SIL Open Font License).</p>
  <p class="mut"><a href="#/terms">Terms</a> · <a href="#/privacy">Privacy</a></p></div>
  <div class="card"><h2 style="font-size:19px">Sources &amp; licenses by book</h2><div class="row"><label for="abook">Book</label><select id="abook">${opts}</select></div><div id="alic" class="mut">Choose a book.</div></div>`;
  const show = async () => {
    const id = $('#abook').value, box = $('#alic'); box.innerHTML = lang === 'he' ? 'טוען…' : 'Loading…';
    try {
      const m = await api('/manifest?work=' + encodeURIComponent(id)), lic = x => `${/GNU FDL/.test(x.license || '') ? '<a href="/licenses/gfdl-1.3.txt" target="_blank">GNU FDL 1.3</a>' : esc(x.license)}${x.source ? ` · <a href="${esc(x.source)}" target="_blank" rel="noopener">source</a>` : ''}`;
      box.innerHTML = `<table class="lic"><thead><tr><th>${lang === 'he' ? 'טקסט' : 'Text'}</th><th>${lang === 'he' ? 'מהדורה' : 'Version'}</th><th>${lang === 'he' ? 'רישיון' : 'License'}</th></tr></thead><tbody><tr><td><b>${esc(m.book || id)}</b></td><td>${esc(m.base.version)}</td><td>${lic(m.base)}</td></tr>${m.commentaries.map(c => `<tr><td>${esc(c.who)}</td><td>${esc(c.version || '')}</td><td>${lic(c)}</td></tr>`).join('')}</tbody></table>${m.skipped.length ? `<p class="mut" style="font-size:13px">Not included (no allowed license): ${esc([...new Set(m.skipped.map(s => s.title))].join(', '))}</p>` : ''}`;
    } catch (e) { box.textContent = 'No license list is available for this book yet (' + e.message + ').'; }
  };
  $('#abook').onchange = show; show();
}
const TEXTS = {
  terms: ['Terms of use (draft)', ['These terms are a draft and not legal advice; they will be finalized before a public launch.', 'Torah World is free and non-commercial. Do not use it, or its texts, for commercial purposes.', 'The texts come from Sefaria and keep their own licenses and credits (see About &amp; licenses). You may use them only as those licenses allow.', 'Notes, questions and answers are written by users. They are opinions of their authors, labelled with a self-declared level, and are not rabbinic rulings (psak). For a halachic question ask your rav.', 'By posting a public note you allow other users to read it on this site. You can delete your own notes at any time. Private notes are visible only to you.', 'Do not post unlawful, abusive or misleading content, spam, or other people\'s private information. We may remove content or accounts that break these rules.', 'The site is provided as is, without any warranty.']],
  privacy: ['Privacy (draft)', ['This page is a draft and not legal advice.', 'What we store: your chosen username, your self-declared level, a salted hash of your passcode (we cannot read your passcode), your notes, questions, answers, votes, groups you join, your chavrusa posts and messages, and, if you fill it in, your chavrusa details: man or woman, languages, what you want to learn and your free times. People who fit see these details with your name and level.', 'Chavrusa calls go directly between the two browsers. The site does not carry or record them, but the other side\'s browser learns your internet (IP) address, as in most direct calls.', 'We do not ask for your email or real name and we use no advertising or tracking cookies. One sign-in cookie keeps you logged in (90 days). Your reading preferences (text size, dark mode, recent pages, bookmarks) are stored only in your own browser.', 'Cloudflare hosts the site and processes the web requests, which can include technical data such as IP addresses.', 'If you press "Helped me" on a visual, your browser makes a random number and keeps it. We store only a code made from that number and that one visual, the name of the visual and the time, so that one browser counts once. It is not linked to your account, and each visual gets a different code. Press again to take the vote back.', 'Private notes are visible only to you; public notes are visible to everyone; "professionals only" and "group only" notes are visible to the people those labels allow.', 'To delete an account or notes, delete your notes in the site or ask the site owner.']]
};
function textPage(k) {
  const [title, paras] = lang === 'he' && window.HE ? HE.TEXTS[k] : TEXTS[k]; document.title = title + ' — ' + (lang === 'he' ? 'עולם התורה' : 'Torah World');
  app.innerHTML = `<h1 style="font-size:30px">${title}</h1><div class="card">${paras.map(p => `<p>${p}</p>`).join('')}<p class="mut"><a href="#/about">${lang === 'he' ? 'אודות ורישיונות' : 'About &amp; licenses'}</a> · <a href="#/terms">${lang === 'he' ? 'תנאי שימוש' : 'Terms'}</a> · <a href="#/privacy">${lang === 'he' ? 'פרטיות' : 'Privacy'}</a> · <a href="#/hizma">${lang === 'he' ? 'תקווה: חיזמא' : 'A hope: Hizma'}</a></p></div>`;
}

// ---------- bookmarks (kept in this browser)
const bookmarks = () => pref.get('bookmarks', []);
const isBookmarked = (w, s) => bookmarks().some(b => b.work === w && b.sec === s);
function toggleBookmark(w, s) { const b = bookmarks(); const i = b.findIndex(x => x.work === w && x.sec === s); if (i >= 0) b.splice(i, 1); else b.unshift({ work: w, sec: s, t: Date.now() }); pref.set('bookmarks', b.slice(0, 200)); return i < 0; }
function bookmarksPage() {
  document.title = lang === 'he' ? 'סימניות — עולם התורה' : 'Bookmarks — Torah World'; const b = bookmarks().filter(x => WORKS[x.work]);
  app.innerHTML = `<h1 style="font-size:30px">Bookmarks</h1><p class="mut">Saved pages are kept in this browser.</p>${b.length ? `<div class="chips">${b.map(x => `<a class="chip" href="#/read/${x.work}/${x.sec}">${esc(secLabel(x.work, x.sec))}</a>`).join('')}</div>` : '<div class="empty">No bookmarks yet. Use the ☆ button on any page.</div>'}`;
}

// ---------- one mefaresh on its own page
async function mefarshimPage(work) {
  const app = $('#app');
  const books = LIB().map(([id, w]) => ({ ...w, id })).filter(w => !(w.commentaries === 0));
  if (!work) {
    app.innerHTML = `<h1>Mefarshim bookshelf</h1><p class="mut">Pick a book to see all of its commentaries. Each can be read on its own, chapter by chapter.</p><input id="mfq" type="search" placeholder="Filter books" aria-label="Filter books"><div id="mfl" class="chips"></div>`;
    const draw = q => { $('#mfl').innerHTML = books.filter(w => !q || (w.he + ' ' + (w.en || w.id)).toLowerCase().includes(q.toLowerCase())).slice(0, 300).map(w => `<a class="chip" href="#/mefarshim/${w.id}">${esc(w.he)}${w.en ? ' · ' + esc(w.en) : ''}</a>`).join(''); };
    draw(''); $('#mfq').oninput = e => draw(e.target.value); return;
  }
  const wid = ALIAS[work] || work, W0 = WORKS[wid]; if (!W0) { app.innerHTML = '<p>Unknown book.</p>'; return; } const W = { ...W0, id: wid };
  app.innerHTML = `<p><a href="#/mefarshim">← All books</a></p><h1 class="he">${esc(W.he)}</h1><p class="mut">Loading commentaries…</p>`;
  let m; try { m = await api('/manifest?work=' + W.id); } catch (e) { app.innerHTML += `<p>${esc(e.message)}</p>`; return; }
  const first = W.secs[0];
  app.innerHTML = `<p><a href="#/mefarshim">← All books</a> · <a href="#/read/${W.id}/${encodeURIComponent(first)}">Read ${esc(W.he)}</a></p><h1 class="he">${esc(W.he)}</h1>
  <p class="mut">${(m.commentaries || []).length} commentaries. Open one to read it on its own, section by section.</p>
  <div class="cards">${(m.commentaries || []).map(c => `<div class="card"><b>${esc(c.who)}</b><div class="mut" style="font-size:12px">${esc(c.version || '')} · ${esc(c.license || '')}${c.source ? ` · <a href="${esc(c.source)}" target="_blank" rel="noopener">source</a>` : ''}</div><a class="btn" href="#/shelf/${W.id}/${encodeURIComponent(first)}/${encodeURIComponent(c.who)}">Read on its own</a></div>`).join('') || '<p>No commentaries for this book.</p>'}</div>`;
}
async function shelfPage(work, sec, who) {
  const my = ++navId, W = WORKS[work]; if (!W) return home();
  if (!sec || !W.secs.includes(sec)) sec = W.secs[0];
  app.innerHTML = '<div class="skel" style="width:40%;height:28px"></div><div class="skel"></div><div class="skel"></div>';
  let data; try { data = await api(`/section?work=${work}&sec=${encodeURIComponent(sec)}`); } catch (e) { if (my === navId) app.innerHTML = `<div class="empty"><h1>Not available yet</h1><p>${esc(e.message)}</p><p><a href="#/read/${work}/${W.secs[0]}">Back to the book</a></p></div>`; return; }
  try { await COMPANIONS.add(work, sec, data); } catch { /* the page works without them */ }
  data = await PROFILE.section(work, sec, data);
  if (my !== navId) return;
  S = null; const whos = [...new Set(data.comments.map(c => c.who))].sort(whoSort); if (!who || !whos.includes(who)) who = whos[0] || '';
  const mine = data.comments.filter(c => c.who === who).sort((a, b) => (a.idx || 0) - (b.idx || 0) || a.n - b.n);
  const seg = Object.fromEntries(data.segments.map(s => [s.idx, s.he])), i = W.secs.indexOf(sec), go = k => W.secs[k] != null ? `#/shelf/${work}/${encodeURIComponent(W.secs[k])}/${encodeURIComponent(who)}` : null;
  const snippet = idx => { const he = (seg[idx] || '').replace(/<[^>]+>/g, '').replace(/[֑-ׇ]/g, ''); const w = he.split(/\s+/).slice(0, 10).join(' '); return w ? w + (he.split(/\s+/).length > 10 ? ' …' : '') : ''; };
  document.title = lang === 'he' ? `${HEWHO[who] || who} על ${W.he} ${W.label(sec)} — עולם התורה` : `${who} on ${W.he} ${W.label(sec)} — Torah World`;
  app.innerHTML = `<nav class="crumbs" aria-label="Breadcrumb"><a href="#/">Home</a> › <a href="#/read/${work}/${sec}">${esc(W.he)} ${esc(W.label(sec))}</a> › <span>${esc(who)}</span></nav>
   <div class="rbar" id="rbar"><h1 class="he">${esc(HEWHO[who] || who)} · ${esc(W.he)} · ${esc(W.label(sec))}</h1>
   <div class="pager">${go(i - 1) ? `<a class="ghost icon" style="display:inline-flex;align-items:center;border:1px solid var(--line);border-radius:8px;padding:6px 12px;text-decoration:none" href="${go(i - 1)}" aria-label="Previous section">◀</a>` : ''}
   <select id="swho" aria-label="Choose a mefaresh">${whos.map(x => `<option value="${esc(x)}" ${x === who ? 'selected' : ''}>${esc(HEWHO[x] || x)} (${data.comments.filter(c => c.who === x).length})</option>`).join('')}</select>
   ${go(i + 1) ? `<a class="ghost icon" style="display:inline-flex;align-items:center;border:1px solid var(--line);border-radius:8px;padding:6px 12px;text-decoration:none" href="${go(i + 1)}" aria-label="Next section">▶</a>` : ''}</div></div>
   <div class="card" style="--cs:${pref.get('cs', 1)}">${mine.length ? mine.map(c => `<div class="shelfc"><div class="mut" style="font-size:12px">${c.idx ? `<a href="#/read/${work}/${sec}/${c.idx}">${W.num(c.idx)} · ${esc(snippet(c.idx))}</a>` : 'whole page'}</div><div class="cmt">${dhBold(c.he, who)}</div></div>`).join('') : `<p class="mut">No comments by ${esc(who)} on this section.</p>`}</div>`;
  $('#swho').onchange = e => location.hash = `#/shelf/${work}/${encodeURIComponent(sec)}/${encodeURIComponent(e.target.value)}`;
  S = { work, sec, W, data, sel: null, notes: [], links: { links: [], incoming: [] } }; S.W = W;
}

// ---------- my page
async function mePage() {
  if (!await needLogin()) return home();
  const { groups } = await api('/groups');
  app.innerHTML = `<h1 style="font-size:28px">${esc(ME.name)}</h1><div class="card"><div class="row"><label>My level</label><select id="ml">${Object.entries(LEVELS).map(([k, v]) => `<option value="${k}" ${k === ME.level ? 'selected' : ''}>${v}</option>`).join('')}</select></div><p class="mut" style="font-size:12px">Self-declared. Older notes keep the level they were posted with.</p></div>
  <div class="card"><b>Groups</b> (for group-only notes)${groups.map(g => `<div>${esc(g.name)} — invite code: <code>${esc(g.code)}</code></div>`).join('') || '<p class="mut">None yet.</p>'}
  <div class="row"><input id="gn" placeholder="new group name"><button id="gc">Create</button></div><div class="row"><input id="gj" placeholder="invite code"><button id="gjb">Join</button></div></div>
  <div class="card"><b>My notes</b><div id="mn"></div></div>`;
  $('#ml').onchange = async e => { await api('/me/level', { body: { level: e.target.value } }); ME.level = e.target.value; renderWho(); toast('Saved'); };
  $('#gc').onclick = async () => { try { await api('/groups', { body: { name: $('#gn').value } }); mePage(); } catch (e) { toast(e.message); } };
  $('#gjb').onclick = async () => { try { await api('/groups/join', { body: { code: $('#gj').value } }); mePage(); } catch (e) { toast(e.message); } };
  S = { work: '', sec: '', notes: [], W: null }; const { notes } = await api('/notes?mine=1&sort=new&limit=100'); notes.forEach(n => $('#mn').append(noteCard(n, { onchange: mePage })));
}
// ---------- init
applyLang();
loadCatalog().then(() => { buildMenu(); return loadMe(); }).then(route);

window.needLogin = needLogin; window.modal = modal; window.closeModal = closeModal; window.api = api; window.toast = toast;
Object.defineProperty(window, 'ME', { get: () => ME });
