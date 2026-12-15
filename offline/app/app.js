(function () {
'use strict';
var $ = function (s, r) { return (r || document).querySelector(s); };
var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
var main = $('#main'), C, BY = {};

/* ================= text helpers ================= */
var NIK = /[֑-ׇֽֿׁׂׅׄ]/g, CANT = /[֑-֯]/g;
var FIN = { 'ך': 'כ', 'ם': 'מ', 'ן': 'נ', 'ף': 'פ', 'ץ': 'צ' };
var INLINE = /<\/?(?:big|small|b|i|strong|em|span|sup)\b[^>]*>/g;
function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
function normWord(w) { return w.replace(NIK, '').replace(/["'׳״‍]/g, '').replace(/[ךםןףץ]/g, function (c) { return FIN[c]; }); }
function normWords(s, minLen) { s = s.replace(INLINE, '').replace(/<[^>]*>/g, ' '); s = normWord(s); return s.split(/[^א-ת]+/).filter(function (w) { return w.length >= (minLen || 1); }); }
function skel(w) { return w.charAt(0) + w.slice(1).replace(/[וי]/g, ''); }          // ignores full/defective spelling (ktiv male/chaser)
var GEM = { 'א': 1, 'ב': 2, 'ג': 3, 'ד': 4, 'ה': 5, 'ו': 6, 'ז': 7, 'ח': 8, 'ט': 9, 'י': 10, 'כ': 20, 'ך': 20, 'ל': 30, 'מ': 40, 'ם': 40, 'נ': 50, 'ן': 50, 'ס': 60, 'ע': 70, 'פ': 80, 'ף': 80, 'צ': 90, 'ץ': 90, 'ק': 100, 'ר': 200, 'ש': 300, 'ת': 400 };
function gem(s) { s = s.replace(/["'׳״]/g, ''); if (/^\d+$/.test(s)) return +s; if (!s || /[^א-ת]/.test(s)) return 0; var n = 0; for (var i = 0; i < s.length; i++) n += GEM[s[i]]; return n; }
function hebNum(n) {
  if (n <= 0) return String(n); var s = '', t = [[400, 'ת'], [300, 'ש'], [200, 'ר'], [100, 'ק'], [90, 'צ'], [80, 'פ'], [70, 'ע'], [60, 'ס'], [50, 'נ'], [40, 'מ'], [30, 'ל'], [20, 'כ'], [10, 'י'], [9, 'ט'], [8, 'ח'], [7, 'ז'], [6, 'ו'], [5, 'ה'], [4, 'ד'], [3, 'ג'], [2, 'ב'], [1, 'א']];
  for (var i = 0; i < t.length; i++) while (n >= t[i][0]) { if (n === 15) { s += 'טו'; n = 0; break; } if (n === 16) { s += 'טז'; n = 0; break; } s += t[i][1]; n -= t[i][0]; }
  return s;
}
function secLabel(b, sec) {
  if (b.lab && b.lab[sec]) return b.lab[sec];
  var m = /^(\d+)([ab])$/.exec(sec); if (m) return 'דף ' + hebNum(+m[1]) + ' ע"' + (m[2] === 'a' ? 'א' : 'ב');
  if (/^\d+$/.test(sec)) return (b.sw || 'פרק') + ' ' + hebNum(+sec);
  return sec;
}
function segLabel(b, i) { return (b.cat === 'Tanakh' || b.cat === 'Mishnah') ? hebNum(i) : String(i); }
function catHe(id) { var r = C.cats.filter(function (c) { return c.id === id; })[0]; return r ? r.he : id; }

/* ================= settings, bookmarks, history ================= */
var S = { size: 22, theme: 'light', font: 'frank', lh: 1.75, width: 0, nikud: {}, cant: {}, comm: {}, open: false, view: '', marks: [], hist: [], qh: [] };
try { var o = JSON.parse(localStorage.getItem('tw.set') || '{}'); for (var k in o) S[k] = o[k]; if (o.dark && !o.theme) S.theme = 'dark'; } catch (e) { }
function save() { try { localStorage.setItem('tw.set', JSON.stringify(S)); } catch (e) { } }
var FONTS = { frank: '"Frank Ruhl Libre","David","Times New Roman",serif', david: '"David","Frank Ruhl Libre",serif', arial: 'Arial,"Segoe UI",sans-serif', times: '"Times New Roman",serif' };
function applyTheme() {
  document.body.className = 'th-' + S.theme;
  var r = document.documentElement.style; r.setProperty('--size', S.size + 'px'); r.setProperty('--lh', S.lh); r.setProperty('--tf', FONTS[S.font] || FONTS.frank); r.setProperty('--tw', S.width ? S.width + 'px' : 'none');
}
function nikudOn(cat) { return S.nikud[cat] !== undefined ? S.nikud[cat] : (cat === 'Tanakh' || cat === 'Mishnah'); }
function cantOn(cat) { return S.cant[cat] !== undefined ? S.cant[cat] : cat === 'Tanakh'; }
function ckey(b) { return C.default[b.cat] ? b.cat : b.id; }
function chosen(b) { var l = S.comm[ckey(b)]; if (!l) l = C.default[b.cat] || b.comm.slice(0, 3).map(function (c) { return c[0]; }); return l; }
function strip(html, cat) { html = html.replace(/<br\s*\/?>/g, '<br>'); if (!nikudOn(cat)) return html.replace(NIK, ''); if (!cantOn(cat)) return html.replace(CANT, ''); return html; }
function pushHist(b, sec) { S.hist = S.hist.filter(function (h) { return !(h.b === b.id && h.s === sec); }); S.hist.unshift({ b: b.id, s: sec, t: Date.now() }); S.hist = S.hist.slice(0, 40); save(); }
function isMarked(b, sec, seg) { return S.marks.some(function (m) { return m.b === b.id && m.s === sec && (m.g || 0) === (seg || 0); }); }
function toggleMark(b, sec, seg) {
  if (isMarked(b, sec, seg)) S.marks = S.marks.filter(function (m) { return !(m.b === b.id && m.s === sec && (m.g || 0) === (seg || 0)); });
  else S.marks.unshift({ b: b.id, s: sec, g: seg || 0, t: Date.now() });
  save();
}
function toast(msg) { var t = document.createElement('div'); t.className = 'toast'; t.textContent = msg; document.body.appendChild(t); setTimeout(function () { t.remove(); }, 1800); }
function copyText(txt) {
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(function () { toast('הועתק'); }, fb); else fb();
  function fb() { var ta = document.createElement('textarea'); ta.value = txt; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); toast('הועתק'); } catch (e) { toast('ההעתקה נכשלה'); } ta.remove(); }
}
function plain(html) { return html.replace(/<br\s*\/?>/g, '\n').replace(/<[^>]*>/g, '').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>'); }

/* ================= data loading ================= */
function chunkOf(bk, sec) { var i = bk.secs.indexOf(sec), n = 0; for (var j = 0; j < bk.ch.length; j++) if (bk.ch[j] <= i) n = j; return n; }
function secUrl(b, sec) { return 'data/b/' + b + '/' + chunkOf(BY[b], sec) + '.js'; }
function getSec(b, sec) {
  var k = b + '|' + sec; if (TW.secs[k]) return Promise.resolve(TW.secs[k]);
  return TW.load(secUrl(b, sec), 'c' + b + '|' + chunkOf(BY[b], sec)).then(function () { return TW.secs[k]; });
}

/* ================= match helper (search + highlighting) ================= */
var PREF = 'ובהכלמש'.split(''), PRE_RE = /^[ובהכלמש]+$/;
function makeMatch(words, mode, spell) { // returns fn(normalizedToken) -> index of matching query word or -1
  var sk = words.map(skel);
  return function (tok) {
    for (var i = 0; i < words.length; i++) {
      var q = words[i];
      if (mode === 'starts') { if (tok.indexOf(q) === 0 || (spell && skel(tok).indexOf(sk[i]) === 0)) return i; continue; }
      var cands = [tok]; if (mode === 'pref') { for (var p = 1; p <= 2; p++) if (tok.length - p >= 2 && PRE_RE.test(tok.slice(0, p))) cands.push(tok.slice(p)); }
      for (var c = 0; c < cands.length; c++) if (cands[c] === q || (spell && skel(cands[c]) === sk[i])) return i;
    }
    return -1;
  };
}
function hlHtml(html, spec) { // wrap matching Hebrew words in <mark>, leaving tags alone
  if (!spec) return html; var mt = spec.m;
  return html.split(/(<[^>]+>)/).map(function (part) {
    if (part.charAt(0) === '<') return part;
    return part.replace(/[א-ת][א-ת֑-ׇ"'׳״]*/g, function (tk) { return mt(normWord(tk)) >= 0 ? '<mark>' + tk + '</mark>' : tk; });
  }).join('');
}
function hlSpec(q) { if (!q.hl) return null; var w = q.hl.split(',').filter(Boolean); if (!w.length) return null; return { m: makeMatch(w, q.hm || 'pref', true) }; }

/* ================= router ================= */
var CUR = null, KEYH = null;
function route() {
  KEYH = null; closeSheet();
  var h = location.hash.replace(/^#/, '') || '/', p = h.split('?'), q = {};
  (p[1] || '').split('&').forEach(function (x) { if (x) { var kv = x.split('='); q[kv[0]] = decodeURIComponent(kv[1] || ''); } });
  var m = p[0].split('/').filter(Boolean).map(decodeURIComponent);
  var on = m[0] === 'b' ? 'home' : (m[0] || 'home'); $$('#top nav a').forEach(function (a) { a.classList.toggle('on', a.dataset.n === on); });
  window.scrollTo(0, 0);
  if (m[0] === 'b' && BY[m[1]]) return reader(BY[m[1]], m[2], q);
  if (m[0] === 'search') return searchPage(q);
  if (m[0] === 'marks') return marksPage();
  if (m[0] === 'about') return about();
  home();
}
window.addEventListener('hashchange', route);
document.addEventListener('keydown', function (e) {
  var tag = (e.target.tagName || '').toLowerCase(), typing = tag === 'input' || tag === 'textarea' || tag === 'select';
  if (e.key === '/' && !typing) { e.preventDefault(); $('#go').focus(); return; }
  if (e.key === 'Escape') { closeSheet(); var pn = $('#panel'); if (pn) pn.innerHTML = ''; }
  if (!typing && KEYH && !e.ctrlKey && !e.altKey && !e.metaKey) KEYH(e);
});
function href(b, sec, seg, extra) { return '#/b/' + b + '/' + encodeURIComponent(sec) + (seg || extra ? '?' + [seg ? 'seg=' + seg : '', extra || ''].filter(Boolean).join('&') : ''); }
function closeSheet() { var s = $('#side'); if (s) s.classList.remove('open'); }

/* ================= quick jump ================= */
var BOOKNAMES = null;
function bookNames() {
  if (BOOKNAMES) return BOOKNAMES; BOOKNAMES = [];
  C.books.forEach(function (b) {
    var names = [b.he, b.en]; var h2 = b.he.replace(/^(ספר|מסכת)\s+/, ''); if (h2 !== b.he) names.push(h2);
    names.forEach(function (n) { BOOKNAMES.push([normWord(n).toLowerCase().replace(/[,]/g, ''), b]); });
  });
  return BOOKNAMES;
}
function findBook(tokens) { // longest token prefix that names a book; returns {b, rest}
  var names = bookNames();
  for (var k = Math.min(4, tokens.length); k >= 1; k--) {
    var q = normWord(tokens.slice(0, k).join(' ')).toLowerCase(), best = null;
    for (var i = 0; i < names.length; i++) {
      var n = names[i][0]; if (n === q) { best = names[i][1]; break; }
      if (n.indexOf(q) === 0 && (!best || names[i][1].he.length < best.he.length)) best = names[i][1];
    }
    if (best) return { b: best, rest: tokens.slice(k) };
  }
  return null;
}
function parseRef(text) {
  var tokens = text.replace(/[,:;.]/g, ' ').replace(/["״]/g, '"').split(/\s+/).filter(Boolean); if (!tokens.length) return null;
  var f = findBook(tokens); if (!f) return null; var b = f.b, rest = f.rest, sec = b.secs[0], seg = 0;
  if (rest.length) {
    var n = gem(rest[0].replace(/"/g, '')) || 0;
    if (b.cat === 'Talmud' || /^\d+[ab]$/.test(b.secs[0])) {
      var side = 'a', r1 = (rest[1] || '').replace(/["'״׳]/g, ''); if (/^(עב|ב|b)$/i.test(r1) || /^עב/.test(r1)) side = 'b';
      var cand = n + side; if (b.secs.indexOf(cand) >= 0) sec = cand; else if (b.secs.indexOf(n + 'a') >= 0) sec = n + 'a'; else return { b: b, sec: sec, bad: 'אין דף כזה' };
    } else if (n) {
      var cs = String(n); if (b.secs.indexOf(cs) >= 0) sec = cs; else return { b: b, sec: sec, bad: 'אין פרק כזה בספר (יש ' + b.secs.length + ')' };
      var vtok = rest.slice(1).filter(function (t) { return !/^(פסוק|פרק)$/.test(t); })[0]; if (vtok) seg = gem(vtok.replace(/"/g, '')) || 0;
    }
  }
  return { b: b, sec: sec, seg: seg };
}
function goSubmit(e) {
  e.preventDefault(); var v = $('#go').value.trim(); if (!v) return;
  var r = parseRef(v); if (r && !r.bad) { location.hash = href(r.b.id, r.sec, r.seg); $('#go').blur(); return; }
  if (r && r.bad) { toast(r.bad); location.hash = href(r.b.id, r.sec); return; }
  location.hash = '#/search?q=' + encodeURIComponent(v);
}

/* ================= home ================= */
var HOMECAT = '';
function home() {
  var last = S.hist[0], lb = last && BY[last.b];
  var h = '<h1>ספריית עולם התורה</h1>';
  if (lb) h += '<div class="cont"><a class="btn pri" href="' + href(lb.id, last.s) + '">המשך מהמקום שעצרת: ' + esc(lb.he) + ' · ' + esc(secLabel(lb, last.s)) + '</a></div>';
  h += '<div class="chips" id="cats"><button data-c="">הכל</button>' + C.cats.map(function (c) { return '<button data-c="' + c.id + '">' + esc(c.he) + '</button>'; }).join('') + '</div>' +
    '<input class="find" type="search" id="find" placeholder="חפשו ספר… (למשל: בראשית, ברכות, רמב&quot;ם, שולחן ערוך)"><div id="shelf"></div>';
  main.innerHTML = h;
  function draw() {
    var f = normWord($('#find').value.trim()).toLowerCase(), out = '';
    $$('#cats button').forEach(function (b2) { b2.classList.toggle('on', b2.dataset.c === HOMECAT); });
    C.cats.forEach(function (c) {
      if (HOMECAT && c.id !== HOMECAT) return;
      var groups = {}, order = [];
      C.books.forEach(function (b) { if (b.cat !== c.id) return; if (f && normWord(b.he).toLowerCase().indexOf(f) < 0 && b.en.toLowerCase().indexOf(f) < 0) return; if (!groups[b.group]) { groups[b.group] = []; order.push(b.group); } groups[b.group].push(b); });
      if (!order.length) return;
      out += '<h2>' + esc(c.he) + '</h2>';
      order.forEach(function (g) {
        out += (g ? '<h3 class="muted">' + esc(C.groups[g] || g) + '</h3>' : '') + '<div class="books">';
        groups[g].forEach(function (b) { out += '<a href="' + href(b.id, b.secs[0]) + '">' + esc(b.he) + '<small>' + esc(b.en) + ' · ' + b.secs.length + '</small></a>'; });
        out += '</div>';
      });
    });
    $('#shelf').innerHTML = out || '<p class="muted">לא נמצא ספר.</p>';
  }
  $('#find').addEventListener('input', draw); $$('#cats button').forEach(function (b2) { b2.onclick = function () { HOMECAT = b2.dataset.c; draw(); }; }); draw();
}

/* ================= reader ================= */
function splitMode() { return (S.view || (window.innerWidth >= 980 ? 'split' : 'inline')) === 'split' && window.innerWidth >= 980; }
function reader(b, sec, q) {
  if (!sec || b.secs.indexOf(sec) < 0) sec = b.secs[0];
  var i = b.secs.indexOf(sec), parsha = TW.parsha && TW.parsha[b.id];
  pushHist(b, sec);
  main.innerHTML = '<div class="bar"><a class="crumb" href="#/">' + esc(catHe(b.cat)) + '</a><h1>' + esc(b.he) + '</h1>' +
    '<button id="prev" title="הקודם (→)">‹ הקודם</button><select id="sel">' + b.secs.map(function (s) { return '<option value="' + esc(s) + '"' + (s === sec ? ' selected' : '') + '>' + esc(secLabel(b, s)) + '</option>'; }).join('') + '</select><button id="next" title="הבא (←)">הבא ›</button>' +
    (parsha ? '<select id="par"><option value="">פרשה…</option>' + parsha.map(function (p, k) { return '<option value="' + k + '">' + esc(p[0]) + '</option>'; }).join('') + '</select>' : '') +
    '<span class="sp"></span><button id="star" title="סימנייה">☆</button><button id="viewb">תצוגה</button><button id="opt">הגדרות ומפרשים</button><button id="cp" title="העתק את הקטע">העתק</button><button id="pr">הדפס</button></div>' +
    '<div id="panel"></div><div class="rd"><div id="text"><p class="loading">טוען…</p></div><aside id="side"><div class="sidehead"><b id="sidet">מפרשים</b><button id="sidex" class="x">✕</button></div><div id="sidechips"></div><div id="sidebody"></div></aside></div>' +
    '<div class="pg"><button id="prev2">‹ הקודם</button><button id="next2">הבא ›</button></div>';
  var go = function (j) { if (j >= 0 && j < b.secs.length) location.hash = href(b.id, b.secs[j]); };
  $('#prev').onclick = $('#prev2').onclick = function () { go(i - 1); }; $('#next').onclick = $('#next2').onclick = function () { go(i + 1); };
  $('#prev').disabled = $('#prev2').disabled = i === 0; $('#next').disabled = $('#next2').disabled = i === b.secs.length - 1;
  $('#sel').onchange = function () { go(b.secs.indexOf(this.value)); };
  if (parsha) $('#par').onchange = function () { if (this.value === '') return; var p = parsha[+this.value]; location.hash = href(b.id, String(p[2]), p[3] > 1 ? p[3] : 0); };
  var star = $('#star'); function paintStar() { var on = isMarked(b, sec, 0); star.textContent = on ? '★' : '☆'; star.classList.toggle('on', on); } paintStar();
  star.onclick = function () { toggleMark(b, sec, 0); paintStar(); toast(isMarked(b, sec, 0) ? 'נוספה סימנייה' : 'הסימנייה הוסרה'); };
  $('#opt').onclick = function () { var p = $('#panel'); p.innerHTML ? p.innerHTML = '' : panel(b, p); };
  $('#viewb').onclick = function () { S.view = splitMode() ? 'inline' : 'split'; if (window.innerWidth < 980) toast('תצוגה מפוצלת דורשת מסך רחב'); save(); drawText(q); };
  $('#pr').onclick = function () { window.print(); };
  $('#cp').onclick = function () { if (!CUR) return; copyText(secLabelFull(b, sec) + '\n\n' + CUR.d.t.map(function (s, k) { return segLabel(b, k + 1) + ' ' + plain(strip(s, b.cat)); }).join('\n')); };
  $('#sidex').onclick = closeSheet;
  KEYH = function (e) {
    if (e.key === 'ArrowLeft') { go(i + 1); e.preventDefault(); } else if (e.key === 'ArrowRight') { go(i - 1); e.preventDefault(); }
    else if (e.key === 'j' || e.key === 'ArrowDown') { selectSeg(CUR && CUR.sel + 1); e.preventDefault(); } else if (e.key === 'k' || e.key === 'ArrowUp') { selectSeg(CUR && CUR.sel - 1); e.preventDefault(); }
  };
  getSec(b.id, sec).then(function (d) { CUR = { b: b, sec: sec, d: d, sel: 0 }; drawText(q); }, function () { $('#text').innerHTML = '<p>הקובץ לא נמצא: ' + esc(secUrl(b.id, sec)) + '</p>'; });
  if (i + 1 < b.secs.length) setTimeout(function () { getSec(b.id, b.secs[i + 1]).catch(function () { }); }, 800);
}
function secLabelFull(b, sec) { return b.he + ' ' + secLabel(b, sec); }
function commFor(n, want, d) { // list of {w, texts[]} for segment n (n=0: whole-section commentary)
  var out = []; want.forEach(function (w) { var arr = d.c[w] && d.c[w][String(n)]; if (arr && arr.length) out.push({ w: w, texts: arr }); }); return out;
}
function whoName(b, w) { for (var i = 0; i < b.comm.length; i++) if (b.comm[i][0] === w) return b.comm[i][1]; return w; }
function drawText(q) {
  var b = CUR.b, d = CUR.d, cat = b.cat, want = chosen(b), split = splitMode(), spec = hlSpec(q || {}), html = '';
  document.body.classList.toggle('split', split);
  var top = commFor(0, want, d);
  if (top.length && !split) html += '<div class="secc">' + top.map(function (c) { return comBlock(b, c, cat, spec); }).join('') + '</div>';
  var hit = q && q.seg ? +q.seg : 0;
  d.t.forEach(function (sg, idx) {
    var n = idx + 1, cs = commFor(n, want, d), cnt = cs.reduce(function (a, c) { return a + c.texts.length; }, 0);
    var tx = strip(sg, cat); if (spec) tx = hlHtml(tx, spec);
    html += '<div class="seg' + (n === hit ? ' hit' : '') + '" id="g' + n + '" data-n="' + n + '"><span class="n" data-n="' + n + '" title="לחצו לסימנייה/העתקה">' + segLabel(b, n) + '</span> <span class="t">' + tx + '</span>' +
      (cnt ? ' <button class="cbtn' + (!split && S.open ? ' on' : '') + '" data-n="' + n + '">' + (split ? cnt : 'מפרשים ' + cnt) + '</button>' : '') +
      (!split && cnt ? '<div class="cwrap" data-n="' + n + '"' + (S.open ? '' : ' hidden') + '>' + cs.map(function (c) { return comBlock(b, c, cat, spec); }).join('') + '</div>' : '') + '</div>';
  });
  var t = $('#text'); t.innerHTML = html || '<p>אין טקסט בקטע זה.</p>';
  t.onclick = function (e) {
    var seg = e.target.closest && e.target.closest('.seg'); if (!seg) return; var n = +seg.dataset.n;
    if (e.target.classList.contains('n')) return segMenu(b, CUR.sec, n, e.target);
    if (split) selectSeg(n);
    else if (e.target.classList.contains('cbtn')) { var w = t.querySelector('.cwrap[data-n="' + n + '"]'); w.hidden = !w.hidden; e.target.classList.toggle('on', !w.hidden); }
  };
  if (split) { var first = hit || (function () { for (var k = 1; k <= d.t.length; k++) if (commFor(k, want, d).length) return k; return 1; })(); CUR.q = q; CUR.spec = spec; selectSeg(first, !hit); }
  else { $('#sidebody').innerHTML = ''; if (hit) { var e2 = $('#g' + hit); if (e2) e2.scrollIntoView({ block: 'center' }); } }
}
function comBlock(b, c, cat, spec) {
  return c.texts.map(function (tx) { var h = strip(tx, cat); if (spec) h = hlHtml(h, spec); return '<div class="com' + (cat === 'Talmud' && /^(Rashi|Tosafot)$/.test(c.w) ? ' rashi' : '') + '"><span class="w">' + esc(whoName(b, c.w)) + '</span>' + h + '</div>'; }).join('');
}
function selectSeg(n, noScroll) {
  if (!CUR) return; var b = CUR.b, d = CUR.d; if (n < 1 || n > d.t.length) return; CUR.sel = n;
  $$('#text .seg.sel').forEach(function (e) { e.classList.remove('sel'); }); var el = $('#g' + n); if (el) { el.classList.add('sel'); if (!noScroll || CUR.q && CUR.q.seg) el.scrollIntoView({ block: 'nearest' }); }
  if (!splitMode()) return;
  var want = chosen(b), cs = commFor(n, want, d), top = commFor(0, want, d);
  $('#sidet').textContent = b.he + ' · ' + secLabel(b, CUR.sec) + ' · ' + segLabel(b, n);
  $('#sidechips').innerHTML = '<button class="chip pri" id="sc-open">' + (cs.length ? 'בחירת מפרשים' : 'בחירת מפרשים (אין לקטע זה)') + '</button>';
  $('#sc-open').onclick = function () { panel(b, $('#panel')); window.scrollTo(0, 0); };
  var body = cs.map(function (c) { return comBlock(b, c, b.cat, CUR.spec); }).join('');
  if (top.length) body += '<h4>על כל הקטע</h4>' + top.map(function (c) { return comBlock(b, c, b.cat, CUR.spec); }).join('');
  $('#sidebody').innerHTML = body || '<p class="muted">אין מפרשים נבחרים על קטע זה. אפשר לבחור מפרשים נוספים ב"בחירת מפרשים".</p>';
  $('#sidebody').scrollTop = 0; $('#side').classList.add('open');
  if (window.innerWidth >= 980) $('#side').classList.remove('open');
}
function segMenu(b, sec, n, anchor) {
  var old = $('.pop'); if (old) old.remove();
  var p = document.createElement('div'); p.className = 'pop';
  p.innerHTML = '<button data-a="mark">' + (isMarked(b, sec, n) ? '★ הסר סימנייה' : '☆ סימנייה לקטע') + '</button><button data-a="copy">העתק קטע</button><button data-a="copyc">העתק קטע + מפרשים</button>';
  var r = anchor.getBoundingClientRect(); p.style.top = (window.scrollY + r.bottom + 4) + 'px'; p.style.right = Math.max(8, document.documentElement.clientWidth - r.right - 10) + 'px';
  document.body.appendChild(p);
  p.onclick = function (e) {
    var a = e.target.dataset.a; if (!a) return; var d = CUR.d, ref = secLabelFull(b, sec) + ' · ' + segLabel(b, n), txt = plain(strip(d.t[n - 1], b.cat));
    if (a === 'mark') { toggleMark(b, sec, n); toast('נשמר'); }
    if (a === 'copy') copyText(ref + '\n' + txt);
    if (a === 'copyc') copyText(ref + '\n' + txt + '\n\n' + commFor(n, chosen(b), d).map(function (c) { return whoName(b, c.w) + ': ' + c.texts.map(function (t) { return plain(strip(t, b.cat)); }).join('\n'); }).join('\n\n'));
    p.remove();
  };
  setTimeout(function () { document.addEventListener('click', function f(ev) { if (!p.contains(ev.target)) { p.remove(); document.removeEventListener('click', f); } }); }, 0);
}
function panel(b, p) {
  var cat = b.cat, sel = chosen(b);
  var h = '<div class="panel"><div class="prow"><h3>תצוגה</h3>' +
    '<label>גודל אות <button id="sm">−</button> <button id="lg">+</button></label>' +
    '<label>גופן <select id="ft"><option value="frank">פרנק ריהל</option><option value="david">דוד</option><option value="arial">אריאל</option><option value="times">טיימס</option></select></label>' +
    '<label>ריווח <select id="lhs"><option value="1.5">צפוף</option><option value="1.75">רגיל</option><option value="2.1">רחב</option></select></label>' +
    '<label>רוחב טקסט <select id="wd"><option value="0">מלא</option><option value="700">צר</option><option value="900">בינוני</option></select></label>' +
    '<label>רקע <select id="th"><option value="light">בהיר</option><option value="sepia">חום-קלף</option><option value="dark">כהה</option></select></label>' +
    '<label><input type="checkbox" id="nk"' + (nikudOn(cat) ? ' checked' : '') + '> ניקוד</label><label><input type="checkbox" id="ct"' + (cantOn(cat) ? ' checked' : '') + '> טעמי מקרא</label></div>' +
    '<h3>מפרשים (' + b.comm.length + ') <span class="muted">בחרו אילו להציג</span></h3><div class="cclist">' + b.comm.map(function (c) { return '<label><input type="checkbox" class="cc" value="' + esc(c[0]) + '"' + (sel.indexOf(c[0]) >= 0 ? ' checked' : '') + '> ' + esc(c[1]) + '</label>'; }).join('') +
    '</div><div><button id="call">בחר הכל</button> <button id="cnone">נקה</button> <button id="cdef">ברירת מחדל</button> <button id="cls" class="pri">סגור</button></div></div>';
  p.innerHTML = h;
  $('#ft').value = S.font; $('#lhs').value = String(S.lh); $('#wd').value = String(S.width); $('#th').value = S.theme;
  $('#sm').onclick = function () { S.size = Math.max(14, S.size - 2); save(); applyTheme(); }; $('#lg').onclick = function () { S.size = Math.min(64, S.size + 2); save(); applyTheme(); };
  $('#ft').onchange = function () { S.font = this.value; save(); applyTheme(); }; $('#lhs').onchange = function () { S.lh = +this.value; save(); applyTheme(); };
  $('#wd').onchange = function () { S.width = +this.value; save(); applyTheme(); }; $('#th').onchange = function () { S.theme = this.value; save(); applyTheme(); };
  $('#nk').onchange = function () { S.nikud[cat] = this.checked; save(); drawText(CUR.q); }; $('#ct').onchange = function () { S.cant[cat] = this.checked; save(); drawText(CUR.q); };
  var upd = function () { S.comm[ckey(b)] = $$('.cc:checked', p).map(function (e) { return e.value; }); save(); var keep = CUR.sel; drawText(CUR.q); if (keep) selectSeg(keep, true); };
  $$('.cc', p).forEach(function (e) { e.onchange = upd; });
  $('#call').onclick = function () { $$('.cc', p).forEach(function (e) { e.checked = true; }); upd(); }; $('#cnone').onclick = function () { $$('.cc', p).forEach(function (e) { e.checked = false; }); upd(); };
  $('#cdef').onclick = function () { delete S.comm[ckey(b)]; save(); panel(b, p); var keep = CUR.sel; drawText(CUR.q); if (keep) selectSeg(keep, true); };
  $('#cls').onclick = function () { p.innerHTML = ''; };
}

/* ================= bookmarks & history ================= */
function marksPage() {
  var h = '<h1>סימניות והיסטוריה</h1><h2>סימניות</h2>';
  h += S.marks.length ? '<div class="list">' + S.marks.map(function (m, i) { var b = BY[m.b]; return b ? '<div class="row"><a href="' + href(b.id, m.s, m.g) + '">' + esc(b.he) + ' · ' + esc(secLabel(b, m.s)) + (m.g ? ' · ' + segLabel(b, m.g) : '') + '</a><button data-i="' + i + '" class="x">מחק</button></div>' : ''; }).join('') + '</div>' : '<p class="muted">אין סימניות. בקריאה לוחצים על ☆ (לסימון הקטע) או על מספר הפסוק.</p>';
  h += '<h2>נקרא לאחרונה</h2>' + (S.hist.length ? '<div class="list">' + S.hist.slice(0, 25).map(function (m) { var b = BY[m.b]; return b ? '<div class="row"><a href="' + href(b.id, m.s) + '">' + esc(b.he) + ' · ' + esc(secLabel(b, m.s)) + '</a></div>' : ''; }).join('') + '</div>' : '<p class="muted">עדיין לא נקרא דבר.</p>');
  h += '<h2>גיבוי והעברה בין מחשבים</h2><p class="muted">הסימניות וההגדרות נשמרות בדפדפן הזה בלבד. אפשר לשמור אותן לקובץ ולטעון במחשב אחר.</p><button id="exp">שמירה לקובץ</button> <label class="btn">טעינה מקובץ <input type="file" id="imp" accept=".json" hidden></label>';
  main.innerHTML = h;
  $$('.row .x').forEach(function (bt) { bt.onclick = function () { S.marks.splice(+bt.dataset.i, 1); save(); marksPage(); }; });
  $('#exp').onclick = function () { var a = document.createElement('a'); a.href = 'data:application/json;charset=utf-8,' + encodeURIComponent(JSON.stringify(S)); a.download = 'torah-world-settings.json'; document.body.appendChild(a); a.click(); a.remove(); };
  $('#imp').onchange = function () { var f = this.files[0]; if (!f) return; var r = new FileReader(); r.onload = function () { try { var o2 = JSON.parse(r.result); for (var k2 in o2) S[k2] = o2[k2]; save(); applyTheme(); toast('נטען'); marksPage(); } catch (e) { toast('קובץ לא תקין'); } }; r.readAsText(f); };
}

/* ================= search ================= */
function decode(s) { if (!s) return []; var a = s.split(','), out = new Array(a.length), v = 0; for (var i = 0; i < a.length; i++) { v += parseInt(a[i], 36); out[i] = v; } return out; }
function shardKey(w) { return w.length >= 3 ? w.slice(0, 3) : w + '_'; }
function metaReady() { return Promise.all([TW.sm ? 0 : TW.load('data/s/meta.js', 'smeta'), TW.sk ? 0 : TW.load('data/s/keys.js', 'skeys'), TW.sl ? 0 : TW.load('data/s/len.js', 'slen').catch(function () { })]); }
function loadShard(kind, key) {
  var id = kind + '_' + key; if (TW.shards && TW.shards[id]) return Promise.resolve(TW.shards[id]);
  var pk = (TW.sk[kind] || {})[key]; if (pk === undefined) return Promise.resolve({});
  return TW.load('data/s/' + kind + pk + '.js', 'p' + kind + pk).then(function () { return TW.shards[id] || {}; }, function () { return {}; });
}
function union(lists) { if (lists.length === 1) return lists[0]; var all = [].concat.apply([], lists).sort(function (a, b) { return a - b; }), out = []; for (var i = 0; i < all.length; i++) if (!i || all[i] !== all[i - 1]) out.push(all[i]); return out; }
function intersect(a, b) { var i = 0, j = 0, o = []; while (i < a.length && j < b.length) { if (a[i] === b[j]) { o.push(a[i]); i++; j++; } else if (a[i] < b[j]) i++; else j++; } return o; }
function difference(a, b) { var i = 0, j = 0, o = []; while (i < a.length) { while (j < b.length && b[j] < a[i]) j++; if (j >= b.length || b[j] !== a[i]) o.push(a[i]); i++; } return o; }
function spellVariants(w) { // full/defective spelling: drop or add one ו/י inside the word
  var v = {}; v[w] = 1; for (var i = 1; i < w.length; i++) { if (w[i] === 'ו' || w[i] === 'י') v[w.slice(0, i) + w.slice(i + 1)] = 1; if (i < w.length) { v[w.slice(0, i) + 'ו' + w.slice(i)] = 1; v[w.slice(0, i) + 'י' + w.slice(i)] = 1; } }
  return Object.keys(v).filter(function (x) { return x.length >= 2; });
}
function termVariants(w, mode, spell) {
  var base = spell ? spellVariants(w) : [w], out = {};
  base.forEach(function (t) { out[t] = 1; });
  if (mode === 'pref') { PREF.forEach(function (p) { base.forEach(function (t) { out[p + t] = 1; }); }); PREF.forEach(function (p) { PREF.forEach(function (p2) { out[p + p2 + w] = 1; }); }); }
  return Object.keys(out);
}
async function wordPostings(kind, w, mode, spell) {
  var lists = [];
  if (mode === 'starts') {
    var ks = Object.keys(TW.sk[kind] || {}).filter(function (k) { return w.length >= 3 ? k === w.slice(0, 3) : k.indexOf(w) === 0; });
    await Promise.all(ks.map(async function (k) { var sh = await loadShard(kind, k); Object.keys(sh).forEach(function (t) { if (t.indexOf(w) === 0) lists.push(decode(sh[t])); }); }));
  } else {
    var keys = {}; termVariants(w, mode, spell).forEach(function (t) { var k = shardKey(t); if ((TW.sk[kind] || {})[k] !== undefined) (keys[k] = keys[k] || []).push(t); });
    await Promise.all(Object.keys(keys).map(async function (k) { var sh = await loadShard(kind, k); keys[k].forEach(function (t) { if (sh[t]) lists.push(decode(sh[t])); }); }));
  }
  return lists.length ? union(lists) : [];
}
function locate(gid) {
  var M = TW.sm.meta, lo = 0, hi = M.length - 1;
  while (lo < hi) { var mid = (lo + hi + 1) >> 1; if (M[mid][0] <= gid) lo = mid; else hi = mid - 1; }
  var bm = M[lo], off = gid - bm[0], cum = bm[2], a = 0, z = cum.length - 1;
  while (a < z) { var m2 = (a + z) >> 1; if (cum[m2] > off) z = m2; else a = m2 + 1; }
  return { bi: lo, b: BY[TW.sm.books[lo]], sec: bm[1][a], seg: off - (a ? cum[a - 1] : 0) + 1 };
}
function parseQuery(text) { // "a b" quoted phrase, -word exclusion, plain words
  var groups = [], excl = [], re = /(-?)"([^"]+)"|(-?)(\S+)/g, m;
  while ((m = re.exec(text))) {
    var neg = (m[1] || m[3]) === '-', raw = m[2] || m[4], ws = normWords(raw, 2);
    if (!ws.length) continue;
    if (neg) { excl = excl.concat(ws); continue; }
    if (m[2]) groups.push({ words: ws, phrase: ws.length > 1 }); else ws.forEach(function (w) { groups.push({ words: [w], phrase: false }); });
  }
  return { groups: groups, excl: excl };
}
var KB_ROWS = ['קראטוןםפ', 'שדגכעיחלךף', 'זסבהנמצתץ'];
var PRIO = { Tanakh: 24, Mishnah: 20, Talmud: 16, Halakhah: 12, Midrash: 8 };

function searchPage(q) {
  var qs = q.q || '';
  main.innerHTML = '<h1>חיפוש</h1><div class="panel"><div class="qrow"><input type="search" id="q" class="find" style="margin:0" placeholder="מילים לחיפוש. ביטוי בגרשיים: &quot;שמע ישראל&quot;. החסרה: -מילה" value="' + esc(qs) + '"><button class="pri" id="gob">חפש</button><button id="kbb" title="מקלדת עברית על המסך">⌨</button></div>' +
    '<div id="kb" hidden></div><div class="opts">' +
    '<label>התאמה <select id="mode"><option value="pref" selected>עם אותיות שימוש (ו,ה,ב,כ,ל,מ,ש)</option><option value="exact">מילה מדויקת</option><option value="starts">תחילת מילה</option></select></label>' +
    '<label><input type="checkbox" id="spell" checked> כתיב חסר/מלא</label>' +
    '<label>איפה <select id="layer"><option value="all">טקסט ומפרשים</option><option value="base">טקסט בלבד</option><option value="comm">מפרשים בלבד</option></select></label>' +
    '<label>מיון <select id="sort"><option value="rel">לפי רלוונטיות</option><option value="ord">לפי סדר הספרים</option></select></label>' +
    '<label>ספר <select id="bk"><option value="">כל הספרים</option>' + C.cats.map(function (c) { return '<optgroup label="' + esc(c.he) + '">' + C.books.filter(function (b) { return b.cat === c.id; }).map(function (b) { return '<option value="' + b.id + '">' + esc(b.he) + '</option>'; }).join('') + '</optgroup>'; }).join('') + '</select></label>' +
    '<label>מפרש <select id="who"><option value="">כל המפרשים</option></select></label></div><div id="qh"></div></div><div id="res"></div>';
  // commentator list
  var whoSet = {}; Object.keys(TW.cat.who).forEach(function (id) { whoSet[id] = TW.cat.who[id]; });
  var heNames = {}; C.books.forEach(function (b) { b.comm.forEach(function (c) { heNames[c[2]] = c[1]; }); });
  var wl = Object.keys(heNames).map(function (id) { return [id, heNames[id]]; }).sort(function (a, b) { return a[1].localeCompare(b[1], 'he'); });
  $('#who').innerHTML += wl.map(function (w) { return '<option value="' + w[0] + '">' + esc(w[1]) + '</option>'; }).join('');
  var kb = $('#kb'); kb.innerHTML = KB_ROWS.map(function (r) { return '<div>' + r.split('').map(function (c) { return '<button type="button">' + c + '</button>'; }).join('') + '</div>'; }).join('') + '<div><button type="button" data-k=" " class="wide">רווח</button><button type="button" data-k="<">⌫</button></div>';
  $('#kbb').onclick = function () { kb.hidden = !kb.hidden; };
  kb.onclick = function (e) { var t = e.target; if (t.tagName !== 'BUTTON') return; var inp = $('#q'); if (t.dataset.k === '<') inp.value = inp.value.slice(0, -1); else inp.value += t.dataset.k || t.textContent; inp.focus(); };
  function drawQH() { $('#qh').innerHTML = S.qh.length ? '<span class="muted">חיפושים אחרונים:</span> ' + S.qh.map(function (s, i) { return '<a href="#" data-i="' + i + '" class="qhl">' + esc(s) + '</a>'; }).join(' · ') : ''; $$('.qhl').forEach(function (a) { a.onclick = function (ev) { ev.preventDefault(); $('#q').value = S.qh[+a.dataset.i]; run(); }; }); }
  drawQH();
  $('#gob').onclick = run; $('#q').addEventListener('keydown', function (e) { if (e.key === 'Enter') run(); });
  var ST = null, token = 0;
  if (qs) run(); else $('#q').focus();

  async function run() {
    var text = $('#q').value.trim(), res = $('#res'), my = ++token;
    var pq = parseQuery(text); if (!pq.groups.length) { res.innerHTML = '<p class="muted">הקלידו לפחות מילה אחת של שתי אותיות.</p>'; return; }
    S.qh = [text].concat(S.qh.filter(function (x) { return x !== text; })).slice(0, 12); save(); drawQH();
    var mode = $('#mode').value, layer = $('#layer').value, spell = $('#spell').checked, sort = $('#sort').value, bk = $('#bk').value, who = $('#who').value;
    if (who && layer === 'base') layer = 'comm';
    res.innerHTML = '<p class="loading">מחפש… (בפעם הראשונה נטען האינדקס, זה יכול לקחת כמה שניות)</p>';
    try { await metaReady(); } catch (e) { res.innerHTML = '<p>קבצי החיפוש חסרים (התיקייה data/s).</p>'; return; }
    if (layer !== 'base' && !TW.sm.comm) layer = 'base';
    var kinds = layer === 'all' ? ['b', 'c'] : [layer === 'comm' ? 'c' : 'b'];
    var G = [], W = [], BI = [], LOC = [];     // parallel arrays: gid, who(-1 = base text), book index
    var allWords = []; pq.groups.forEach(function (g) { allWords = allWords.concat(g.words); });
    for (var ki = 0; ki < kinds.length; ki++) {
      var kind = kinds[ki], acc = null;
      for (var wi = 0; wi < allWords.length; wi++) {
        var pl = await wordPostings(kind, allWords[wi], mode, spell); if (my !== token) return;
        acc = acc ? intersect(acc, pl) : pl; if (!acc.length) break;
      }
      (acc || []).forEach(function (v) { if (kind === 'c') { var wid = v % 4096; if (who && String(wid) !== who) return; G.push(Math.floor(v / 4096)); W.push(wid); } else { if (who) return; G.push(v); W.push(-1); } });
    }
    // scope filter + book index
    var books = {}; if (bk) books[bk] = 1;
    var keepG = [], keepW = [], keepB = [];
    for (var i = 0; i < G.length; i++) { var lc = locate(G[i]); if (bk && lc.b.id !== bk) continue; keepG.push(G[i]); keepW.push(W[i]); keepB.push(lc.bi); }
    var cats = {}; C.cats.forEach(function (c) { cats[c.id] = 1; });
    ST = { G: keepG, W: keepW, B: keepB, pq: pq, mode: mode, spell: spell, sort: sort, filt: { cat: '', book: '' }, order: null, pos: 0, out: [], text: text, match: makeMatch(allWords, mode, spell), spec: null, verified: 0 };
    ST.needVerify = pq.groups.some(function (g) { return g.phrase; }) || pq.excl.length > 0;
    renderShell(); await rebuild(my);
  }
  function cheap(i) {
    var g = ST.G[i], isBase = ST.W[i] < 0, len = TW.sl ? TW.sl[g] : 12, b = BY[TW.sm.books[ST.B[i]]];
    return (isBase ? 100 : 0) + 40 / (1 + len / 10) + (PRIO[b.cat] || 0);
  }
  function passFilter(i) { var b = BY[TW.sm.books[ST.B[i]]]; return (!ST.filt.cat || b.cat === ST.filt.cat) && (!ST.filt.book || b.id === ST.filt.book); }
  async function rebuild(my) {
    var idx = []; for (var i = 0; i < ST.G.length; i++) if (passFilter(i)) idx.push(i);
    if (ST.sort === 'rel') { var sc = {}; idx.forEach(function (i2) { sc[i2] = cheap(i2); }); idx.sort(function (a, b) { return sc[b] - sc[a] || ST.G[a] - ST.G[b]; }); }
    else idx.sort(function (a, b) { return ST.G[a] - ST.G[b] || ST.W[a] - ST.W[b]; });
    ST.order = idx; ST.pos = 0; ST.out = []; ST.verified = 0; $('#list').innerHTML = '';
    drawFacets(); await more(true, my);
  }
  function renderShell() {
    var tot = ST.G.length;
    $('#res').innerHTML = '<div class="resh"><b id="cnt"></b><span id="fil"></span></div><div class="resg"><aside id="facets"></aside><div><div id="list"></div><p><button id="more" hidden>עוד תוצאות</button></p></div></div>';
    $('#more').onclick = function () { more(false); };
    if (!tot) { $('#cnt').textContent = 'לא נמצאו תוצאות.'; $('.resg').hidden = true; var tips = suggest(); if (tips) $('#res').insertAdjacentHTML('beforeend', tips); }
  }
  function suggest() { return '<p class="muted">נסו: ביטול "תחילת מילה/מדויק", בחירה ב"טקסט ומפרשים", הקלדה בלי ניקוד, או מילה אחת בלבד.</p>'; }
  function drawFacets() {
    var byCat = {}, byBook = {}; for (var i = 0; i < ST.G.length; i++) { var b = BY[TW.sm.books[ST.B[i]]]; byCat[b.cat] = (byCat[b.cat] || 0) + 1; if (!ST.filt.cat || b.cat === ST.filt.cat) byBook[b.id] = (byBook[b.id] || 0) + 1; }
    var h = '<h4>סינון</h4><div><a href="#" data-c="">הכל (' + ST.G.length + ')</a></div>';
    C.cats.forEach(function (c) { if (byCat[c.id]) h += '<div><a href="#" data-c="' + c.id + '"' + (ST.filt.cat === c.id ? ' class="on"' : '') + '>' + esc(c.he) + ' (' + byCat[c.id] + ')</a></div>'; });
    var bl = Object.keys(byBook).sort(function (a, b) { return byBook[b] - byBook[a]; }).slice(0, 14);
    if (bl.length > 1) { h += '<h4>ספרים</h4>'; bl.forEach(function (id) { h += '<div><a href="#" data-b="' + id + '"' + (ST.filt.book === id ? ' class="on"' : '') + '>' + esc(BY[id].he) + ' (' + byBook[id] + ')</a></div>'; }); }
    var f = $('#facets'); if (!f) return; f.innerHTML = h;
    $$('#facets a').forEach(function (a) { a.onclick = function (ev) { ev.preventDefault(); if (a.dataset.b !== undefined) ST.filt.book = ST.filt.book === a.dataset.b ? '' : a.dataset.b; else { ST.filt.cat = a.dataset.c; ST.filt.book = ''; } var t2 = ++token; rebuild(t2); }; });
  }
  async function more(first, my) {
    var want = first ? 24 : 24, added = 0, batchEnd, shown = [];
    var L = $('#list'); if (!L) return; var btn = $('#more');
    while (ST.pos < ST.order.length && added < want) {
      batchEnd = Math.min(ST.order.length, ST.pos + 16); var items = ST.order.slice(ST.pos, batchEnd); ST.pos = batchEnd;
      var rs = await Promise.all(items.map(analyzeItem)); if (my && my !== token) return;
      rs = rs.filter(Boolean); if (ST.sort === 'rel') rs.sort(function (a, b) { return b.score - a.score; });
      rs.forEach(function (r) { L.appendChild(rowEl(r)); added++; ST.verified++; });
    }
    btn.hidden = ST.pos >= ST.order.length;
    $('#cnt').textContent = ST.verified ? ('מוצגות ' + ST.verified + ' תוצאות מתוך ' + ST.order.length + (ST.needVerify ? ' מקומות אפשריים' : ' מקומות')) : (ST.pos >= ST.order.length ? 'לא נמצאו תוצאות.' : '');
  }
  async function analyzeItem(i) {
    var g = ST.G[i], w = ST.W[i], lc = locate(g), d = await getSec(lc.b.id, lc.sec).catch(function () { return null; }); if (!d) return null;
    var texts = w < 0 ? [d.t[lc.seg - 1] || ''] : ((d.c[TW.cat.who[w]] || {})[String(lc.seg)] || []), best = null, bs = -1;
    for (var t = 0; t < texts.length; t++) { var a = analyze(texts[t]); if (a.ok && a.score > bs) { bs = a.score; best = texts[t]; } }
    if (best === null) { if (ST.needVerify || w >= 0) return null; best = texts[0] || ''; bs = 0; }
    return { lc: lc, w: w, text: best, score: bs + cheap(i) };
  }
  function analyze(raw) { // verifies phrases/exclusions on the real text; score = phrases + closeness
    var ws = normWords(raw, 1), pq = ST.pq, score = 0, lists = [];
    for (var gi = 0; gi < pq.groups.length; gi++) {
      var grp = pq.groups[gi], pos = [], k = grp.words.length;
      for (var p = 0; p + k <= ws.length; p++) {
        var ok = true; for (var j = 0; j < k; j++) { if (!matchWord(ws[p + j], grp.words[j])) { ok = false; break; } } if (ok) pos.push(p);
      }
      if (!pos.length) return { ok: false }; if (grp.phrase) score += 40; lists.push([pos, k]);
    }
    for (var e = 0; e < pq.excl.length; e++) for (var x = 0; x < ws.length; x++) if (matchWord(ws[x], pq.excl[e])) return { ok: false };
    if (pq.groups.length > 1 && pq.groups.every(function (g) { return g.words.length === 1; })) { // words typed in this order and next to each other
      for (var p0 = 0; p0 + pq.groups.length <= ws.length; p0++) { var adj = true; for (var j0 = 0; j0 < pq.groups.length; j0++) if (!matchWord(ws[p0 + j0], pq.groups[j0].words[0])) { adj = false; break; } if (adj) { score += 30; break; } }
    }
    if (lists.length > 1) { // smallest window that holds one occurrence of every group
      var ev = []; lists.forEach(function (l, li) { l[0].forEach(function (p2) { ev.push([p2, li, l[1]]); }); }); ev.sort(function (a, b) { return a[0] - b[0]; });
      var cnt = {}, have = 0, lo = 0, best = 1e9;
      for (var hi = 0; hi < ev.length; hi++) { if (!cnt[ev[hi][1]]) have++; cnt[ev[hi][1]] = (cnt[ev[hi][1]] || 0) + 1;
        while (have === lists.length) { best = Math.min(best, ev[hi][0] + ev[hi][2] - ev[lo][0]); cnt[ev[lo][1]]--; if (!cnt[ev[lo][1]]) have--; lo++; } }
      var tot = lists.reduce(function (a, l) { return a + l[1]; }, 0); score += 60 / (1 + Math.max(0, best - tot));
    }
    return { ok: true, score: score };
  }
  function matchWord(tok, q) { ST.mm = ST.mm || {}; var f = ST.mm[q] || (ST.mm[q] = makeMatch([q], ST.mode, ST.spell)); return f(tok) >= 0; }
  function rowEl(r) {
    var b = r.lc.b, row = document.createElement('div'); row.className = 'res';
    var hl = encodeURIComponent(ST.pq.groups.map(function (g) { return g.words.join(','); }).join(','));
    var who = r.w >= 0 ? (b.comm.filter(function (c) { return c[2] === r.w; })[0] || [0, TW.cat.who[r.w]])[1] : '';
    row.innerHTML = '<a class="ref" href="' + href(b.id, r.lc.sec, r.lc.seg, 'hl=' + hl + '&hm=' + ST.mode) + '"><span class="crumbs">' + esc(catHe(b.cat)) + ' › </span>' + esc(b.he) + ' ' + esc(secLabel(b, r.lc.sec)) + ' · ' + esc(segLabel(b, r.lc.seg)) + '</a>' +
      (who ? ' <span class="badge">' + esc(who) + '</span>' : ' <span class="badge t">טקסט</span>') + '<div class="sn">' + snippet(r.text, b.cat) + '</div>';
    return row;
  }
  function snippet(raw, cat) {
    var s = raw.replace(INLINE, '').replace(/<[^>]*>/g, ' ').replace(CANT, '').replace(/\s+/g, ' ');
    var parts = s.split(/([א-ת][א-ת֑-ׇ"'׳״]*)/), flag = parts.map(function (p) { return /^[א-ת]/.test(p) && ST.match(normWord(p)) >= 0; });
    var first = flag.indexOf(true), start = 0, total = 0, out = '';
    if (first > 0) { var before = 0; for (var i = 0; i < first; i++) before += parts[i].length; if (before > 140) { start = before - 120; } }
    var pos = 0; parts.forEach(function (p, i) { var e = pos + p.length; if (e > start && pos < start + 360) { out += flag[i] ? '<mark>' + esc(p) + '</mark>' : esc(p); } pos = e; });
    return (start ? '… ' : '') + out + (pos > start + 360 ? ' …' : '');
  }
}

/* ================= help ================= */
function about() {
  main.innerHTML = '<h1>עזרה, טיפים ורישיונות</h1><div class="panel big">' +
    '<h3>קריאה</h3><ul><li><b>מעבר מהיר</b> (התיבה למעלה): <i>בראשית ג</i>, <i>שמות כ ג</i>, <i>ברכות ב ע"א</i>, <i>שבת קכה ב</i>, <i>משנה אבות ב ד</i>. מקש <b>/</b> קופץ לתיבה.</li>' +
    '<li><b>תצוגה מפוצלת</b> (מסך רחב): הטקסט מימין, המפרשים של הקטע הנבחר משמאל. לחיצה על קטע, או החצים ↑ ↓, מחליפה קטע. ←/→ מחליפים פרק או דף.</li>' +
    '<li>הכפתור "הגדרות ומפרשים": בחירת מפרשים, ניקוד, טעמים, גופן, גודל, ריווח, רקע בהיר/קלף/כהה.</li>' +
    '<li>לחיצה על מספר הפסוק: סימנייה, העתקת הקטע, או העתקה עם המפרשים. ☆ בשורת הכלים שומר סימנייה לפרק/דף.</li></ul>' +
    '<h3>חיפוש</h3><ul><li>כמה מילים = כולן באותו קטע, ורצוי קרובות זו לזו. <b>"ביטוי בגרשיים"</b> = המילים ברצף. <b>-מילה</b> = בלי המילה הזו.</li>' +
    '<li>"עם אותיות שימוש" מוצא גם ובשמים, והשמים, לארץ ועוד. "כתיב חסר/מלא" מתעלם מהבדל ו/י (למשל יצחק / יצחק, מצות / מצוות).</li>' +
    '<li>אפשר לסנן לפי חלק בספרייה, ספר או מפרש מסוים, ולמיין לפי רלוונטיות או סדר הספרים. ⌨ פותח מקלדת עברית על המסך.</li></ul>' +
    '<h3>העתקה</h3><p>כדי להעתיק לכונן אחר: מעתיקים את כל התיקייה. אל תפתחו קובץ אחד לבד.</p>' +
    '<h3>מקורות ורישיון</h3><p>הטקסטים והמפרשים מ<a href="https://www.sefaria.org">ספריא</a>, כל אחד ברישיון שלו. <a href="SOURCES.html">רשימת כל המקורות והרישיונות</a>. ההפצה מותרת <b>בחינם בלבד</b> ועם ציון המקור. אסור למכור.</p>' +
    '<p class="muted">נבנה: ' + esc(C.built) + ' · ' + C.books.length + ' ספרים</p></div>';
}

/* ================= start ================= */
C = TW.cat; C.books.forEach(function (b) { BY[b.id] = b; });
$('#goform').addEventListener('submit', goSubmit);
$('#go').addEventListener('input', function () { var v = this.value.trim(); if (v.length < 2) { $('#golist').innerHTML = ''; return; } var q = normWord(v).toLowerCase(); $('#golist').innerHTML = bookNames().filter(function (n) { return n[0].indexOf(q) === 0; }).slice(0, 12).map(function (n) { return '<option value="' + esc(n[1].he) + '">'; }).join(''); });
applyTheme(); route();
})();
