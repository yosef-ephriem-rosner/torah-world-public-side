(function () {
'use strict';
var $ = function (s, r) { return (r || document).querySelector(s); };
var main = $('#main');
var C, BY = {};
var VOWEL = /[ְ-ׇֽֿׁׂׅׄ]/g, CANT = /[֑-֯]/g;
var NIK = /[֑-ׇֽֿׁׂׅׄ]/g, FIN = {'ך':'כ','ם':'מ','ן':'נ','ף':'פ','ץ':'צ'};
function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
function normWord(w) { return w.replace(NIK, '').replace(/["'׳״‍]/g, '').replace(/[ךםןףץ]/g, function (c) { return FIN[c]; }); }
function normWords(s, minLen) { s = s.replace(/<\/?(?:big|small|b|i|strong|em|span|sup)\b[^>]*>/g, '').replace(/<[^>]*>/g, ' ').replace(NIK, '').replace(/["'׳״‍]/g, '').replace(/[ךםןףץ]/g, function (c) { return FIN[c]; }); return s.split(/[^א-ת]+/).filter(function (w) { return w.length >= (minLen || 1); }); }
function hebNum(n) {
  if (n <= 0) return String(n); var s = '', t = [[400,'ת'],[300,'ש'],[200,'ר'],[100,'ק'],[90,'צ'],[80,'פ'],[70,'ע'],[60,'ס'],[50,'נ'],[40,'מ'],[30,'ל'],[20,'כ'],[10,'י'],[9,'ט'],[8,'ח'],[7,'ז'],[6,'ו'],[5,'ה'],[4,'ד'],[3,'ג'],[2,'ב'],[1,'א']];
  for (var i = 0; i < t.length; i++) while (n >= t[i][0]) { if (n === 15) { s += 'טו'; n = 0; break; } if (n === 16) { s += 'טז'; n = 0; break; } s += t[i][1]; n -= t[i][0]; }
  return s.length > 1 ? s.slice(0, -1) + '״' + s.slice(-1) : s + '׳';
}
function secLabel(b, sec) {
  var m = /^(\d+)([ab])$/.exec(sec); if (m) return 'דף ' + hebNum(+m[1]).replace(/[׳״]/g, '') + ' ע"' + (m[2] === 'a' ? 'א' : 'ב');
  if (b.lab && b.lab[sec]) return b.lab[sec];
  if (/^\d+$/.test(sec)) return (b.sw || 'פרק') + ' ' + hebNum(+sec).replace(/[׳״]/g, '');
  return sec;
}
function segLabel(b, i) { return (b.cat === 'Talmud' || b.cat === 'Halakhah' || b.cat === 'Midrash') ? String(i) : hebNum(i).replace(/[׳״]/g, ''); }

/* ---------- settings ---------- */
var S = { size: 22, dark: false, nikud: {}, cant: {}, comm: {}, open: false };
try { var o = JSON.parse(localStorage.getItem('tw.set') || '{}'); for (var k in o) S[k] = o[k]; } catch (e) { }
function save() { try { localStorage.setItem('tw.set', JSON.stringify(S)); } catch (e) { } }
function applyTheme() { document.body.classList.toggle('dark', !!S.dark); document.documentElement.style.setProperty('--size', S.size + 'px'); }
function nikudOn(cat) { return S.nikud[cat] !== undefined ? S.nikud[cat] : (cat === 'Tanakh' || cat === 'Mishnah'); }
function cantOn(cat) { return S.cant[cat] !== undefined ? S.cant[cat] : cat === 'Tanakh'; }
function ckey(b) { return C.default[b.cat] ? b.cat : b.id; }
function chosen(b) { var l = S.comm[ckey(b)]; if (!l) l = C.default[b.cat] || b.comm.slice(0, 3).map(function (c) { return c[0]; }); return l; }
function strip(html, cat) { if (!nikudOn(cat)) return html.replace(NIK, ''); if (!cantOn(cat)) return html.replace(CANT, ''); return html; }

/* ---------- data loading ---------- */
function chunkOf(bk, sec) { var i = bk.secs.indexOf(sec), n = 0; for (var j = 0; j < bk.ch.length; j++) if (bk.ch[j] <= i) n = j; return n; }
function secUrl(b, sec) { return 'data/b/' + b + '/' + chunkOf(BY[b], sec) + '.js'; }
function getSec(b, sec) {
  var k = b + '|' + sec; if (TW.secs[k]) return Promise.resolve(TW.secs[k]);
  return TW.load(secUrl(b, sec), 'c' + b + '|' + chunkOf(BY[b], sec)).then(function () { return TW.secs[k]; });
}
function hexkey(k) { var o = ''; for (var i = 0; i < k.length; i++) { var c = k.charCodeAt(i); o += c > 127 ? ('0000' + c.toString(16)).slice(-4) : k[i]; } return o; }

/* ---------- router ---------- */
function route() {
  var h = location.hash.replace(/^#/, '') || '/', p = h.split('?'), path = p[0], q = {};
  (p[1] || '').split('&').forEach(function (x) { if (x) { var kv = x.split('='); q[kv[0]] = decodeURIComponent(kv[1] || ''); } });
  var m = path.split('/').filter(Boolean).map(decodeURIComponent);
  ['home', 'search', 'about'].forEach(function (n) { var e = $('#n-' + n); if (e) e.classList.toggle('on', (m[0] || 'home') === (n === 'home' ? (m[0] === 'b' ? 'b' : (m[0] || 'home')) : n) && !(n === 'home' && m[0] && m[0] !== 'b' && m[0] !== 'home')); });
  window.scrollTo(0, 0);
  if (m[0] === 'b' && BY[m[1]]) return reader(BY[m[1]], m[2], q);
  if (m[0] === 'search') return searchPage(q);
  if (m[0] === 'about') return about();
  home();
}
window.addEventListener('hashchange', route);

/* ---------- home ---------- */
function home() {
  var h = '<h1>ספריית עולם התורה</h1><p class="muted">הספרייה פועלת ללא אינטרנט. בחרו ספר, או הקלידו את שמו.</p>' +
    '<input class="find" type="search" id="find" placeholder="חפשו ספר… (למשל: בראשית, ברכות, רש&quot;י)" autofocus><div id="shelf"></div>';
  main.innerHTML = h;
  function draw() {
    var f = normWord($('#find').value.trim()), out = '';
    C.cats.forEach(function (c) {
      var groups = {}, order = [];
      C.books.forEach(function (b) { if (b.cat !== c.id) return; if (f && normWord(b.he).indexOf(f) < 0 && b.en.toLowerCase().indexOf(f.toLowerCase()) < 0) return; if (!groups[b.group]) { groups[b.group] = []; order.push(b.group); } groups[b.group].push(b); });
      if (!order.length) return;
      out += '<h2>' + esc(c.he) + '</h2>';
      order.forEach(function (g) {
        out += '<h3 class="muted">' + esc(C.groups[g] || g) + '</h3><div class="books">';
        groups[g].forEach(function (b) { out += '<a href="#/b/' + b.id + '/' + encodeURIComponent(b.secs[0]) + '">' + esc(b.he) + '<small>' + esc(b.en) + ' · ' + b.secs.length + '</small></a>'; });
        out += '</div>';
      });
    });
    $('#shelf').innerHTML = out || '<p class="muted">לא נמצא ספר.</p>';
  }
  $('#find').addEventListener('input', draw); draw();
}

/* ---------- reader ---------- */
var CUR = null;
function reader(b, sec, q) {
  if (!sec || b.secs.indexOf(sec) < 0) sec = b.secs[0];
  var i = b.secs.indexOf(sec), cat = b.cat;
  main.innerHTML = '<div class="bar"><h1>' + esc(b.he) + '</h1>' +
    '<button id="prev">‹ הקודם</button><select id="sel">' + b.secs.map(function (s) { return '<option value="' + esc(s) + '"' + (s === sec ? ' selected' : '') + '>' + esc(secLabel(b, s)) + '</option>'; }).join('') + '</select><button id="next">הבא ›</button>' +
    '<button id="opt">הגדרות ומפרשים</button><button id="allc">פתח/סגור כל המפרשים</button></div>' +
    '<div id="panel"></div><div id="text"><p class="loading">טוען…</p></div><div class="pg"><button id="prev2">‹ הקודם</button><button id="next2">הבא ›</button></div>';
  var go = function (j) { if (j >= 0 && j < b.secs.length) location.hash = '#/b/' + b.id + '/' + encodeURIComponent(b.secs[j]); };
  $('#prev').onclick = $('#prev2').onclick = function () { go(i - 1); }; $('#next').onclick = $('#next2').onclick = function () { go(i + 1); };
  $('#prev').disabled = $('#prev2').disabled = i === 0; $('#next').disabled = $('#next2').disabled = i === b.secs.length - 1;
  $('#sel').onchange = function () { go(b.secs.indexOf(this.value)); };
  $('#opt').onclick = function () { var p = $('#panel'); p.innerHTML ? p.innerHTML = '' : panel(b, p); };
  $('#allc').onclick = function () { S.open = !S.open; save(); document.querySelectorAll('.com').forEach(function (e) { e.style.display = S.open ? '' : 'none'; }); document.querySelectorAll('.cbtn').forEach(function (e) { e.classList.toggle('on', S.open); }); };
  getSec(b.id, sec).then(function (d) { CUR = { b: b, sec: sec, d: d }; drawText(q); }, function () { $('#text').innerHTML = '<p>הקובץ לא נמצא: ' + esc(secUrl(b.id, sec)) + '</p>'; });
  // preload next
  if (i + 1 < b.secs.length) setTimeout(function () { getSec(b.id, b.secs[i + 1]).catch(function () { }); }, 600);
}
function drawText(q) {
  var b = CUR.b, d = CUR.d, cat = b.cat, want = chosen(b), html = '', who = {};
  b.comm.forEach(function (c) { who[c[0]] = c[1]; });
  var hit = q && q.seg ? +q.seg : 0, top = '';
  want.forEach(function (w) { var arr = d.c[w] && d.c[w]['0']; if (arr) arr.forEach(function (tx) { top += '<div class="com"><span class="w">' + esc(who[w] || w) + ' (על כל הקטע)</span>' + strip(tx, cat) + '</div>'; }); });
  html = top;
  d.t.forEach(function (sg, idx) {
    var n = idx + 1, cm = '', cnt = 0;
    want.forEach(function (w) {
      var arr = d.c[w] && d.c[w][String(n)]; if (!arr) return;
      arr.forEach(function (tx) { cnt++; cm += '<div class="com' + (/^(Rashi|Tosafot)$/.test(w) && cat === 'Talmud' ? ' rashi' : '') + '"><span class="w">' + esc(who[w] || w) + '</span>' + strip(tx, cat) + '</div>'; });
    });
    html += '<div class="seg' + (n === hit ? ' hit' : '') + '" id="g' + n + '"><span class="n" data-n="' + n + '">' + segLabel(b, n) + '</span> <span class="t">' + strip(sg, cat) + '</span>' +
      (cnt ? ' <button class="cbtn' + (S.open ? ' on' : '') + '" data-n="' + n + '">מפרשים ' + cnt + '</button>' : '') + '<div class="cwrap" data-n="' + n + '"' + (S.open ? '' : ' hidden') + '>' + cm + '</div></div>';
  });
  var extra = '';
  // commentary that is attached to no verse number we know
  var t = $('#text'); t.innerHTML = html || '<p>אין טקסט בקטע זה.</p>';
  t.querySelectorAll('.cbtn').forEach(function (btn) { btn.onclick = function () { var w = t.querySelector('.cwrap[data-n="' + btn.dataset.n + '"]'); w.hidden = !w.hidden; btn.classList.toggle('on', !w.hidden); }; });
  if (hit) { var e = $('#g' + hit); if (e) e.scrollIntoView({ block: 'center' }); }
}
function panel(b, p) {
  var cat = b.cat, sel = chosen(b);
  var h = '<div class="panel"><h3>תצוגה</h3><label>גודל אות <button id="sm">−</button> <button id="lg">+</button></label>' +
    '<label><input type="checkbox" id="nk"' + (nikudOn(cat) ? ' checked' : '') + '> ניקוד</label>' +
    '<label><input type="checkbox" id="ct"' + (cantOn(cat) ? ' checked' : '') + '> טעמי מקרא</label>' +
    '<label><input type="checkbox" id="dk"' + (S.dark ? ' checked' : '') + '> רקע כהה</label>' +
    '<h3>מפרשים (' + b.comm.length + ')</h3>' + b.comm.map(function (c) { return '<label><input type="checkbox" class="cc" value="' + esc(c[0]) + '"' + (sel.indexOf(c[0]) >= 0 ? ' checked' : '') + '> ' + esc(c[1]) + '</label>'; }).join('') +
    '<div><button id="call">בחר הכל</button> <button id="cnone">נקה</button></div></div>';
  p.innerHTML = h;
  $('#sm').onclick = function () { S.size = Math.max(14, S.size - 2); save(); applyTheme(); }; $('#lg').onclick = function () { S.size = Math.min(60, S.size + 2); save(); applyTheme(); };
  $('#nk').onchange = function () { S.nikud[cat] = this.checked; save(); drawText(); };
  $('#ct').onchange = function () { S.cant[cat] = this.checked; save(); drawText(); };
  $('#dk').onchange = function () { S.dark = this.checked; save(); applyTheme(); };
  var upd = function () { S.comm[ckey(b)] = [].slice.call(p.querySelectorAll('.cc:checked')).map(function (e) { return e.value; }); save(); drawText(); };
  p.querySelectorAll('.cc').forEach(function (e) { e.onchange = upd; });
  $('#call').onclick = function () { p.querySelectorAll('.cc').forEach(function (e) { e.checked = true; }); upd(); };
  $('#cnone').onclick = function () { p.querySelectorAll('.cc').forEach(function (e) { e.checked = false; }); upd(); };
}

/* ---------- search ---------- */
var PREF = 'ובהכלמש'.split(''), PREF2 = [];
PREF.forEach(function (a) { PREF.forEach(function (b2) { PREF2.push(a + b2); }); });
function metaReady() { if (TW.sm && TW.sk) return Promise.resolve(); return Promise.all([TW.sm ? 0 : TW.load('data/s/meta.js', 'smeta'), TW.sk ? 0 : TW.load('data/s/keys.js', 'skeys')]); }
function decode(s) { if (!s) return []; var a = s.split(','), out = new Array(a.length), v = 0; for (var i = 0; i < a.length; i++) { v += parseInt(a[i], 36); out[i] = v; } return out; }
function shardKey(w) { return w.length >= 3 ? w.slice(0, 3) : w + '_'; }
function loadShard(kind, key) {
  var id = kind + '_' + key; if (TW.shards && TW.shards[id]) return Promise.resolve(TW.shards[id]);
  var pk = (TW.sk[kind] || {})[key]; if (pk === undefined) return Promise.resolve({});
  return TW.load('data/s/' + kind + pk + '.js', 'p' + kind + pk).then(function () { return TW.shards[id] || {}; }, function () { return {}; });
}
function union(lists) { // sorted-merge union of sorted arrays
  if (lists.length === 1) return lists[0]; var all = [].concat.apply([], lists).sort(function (a, b) { return a - b; }), out = [];
  for (var i = 0; i < all.length; i++) if (!i || all[i] !== all[i - 1]) out.push(all[i]); return out;
}
function intersect(a, b) { var i = 0, j = 0, o = []; while (i < a.length && j < b.length) { if (a[i] === b[j]) { o.push(a[i]); i++; j++; } else if (a[i] < b[j]) i++; else j++; } return o; }
function variants(w, mode) { // returns {exact:[terms], starts: prefix|null}
  if (mode === 'starts') return { exact: [], starts: w };
  var v = [w]; if (mode === 'pref') { PREF.forEach(function (p) { v.push(p + w); }); PREF2.forEach(function (p) { v.push(p + w); }); } return { exact: v, starts: null };
}
async function wordPostings(kind, w, mode) {
  var vv = variants(w, mode), lists = [], keys = {};
  if (vv.exact.length) {
    vv.exact.forEach(function (t) { (keys[shardKey(t)] = keys[shardKey(t)] || []).push(t); });
    await Promise.all(Object.keys(keys).map(async function (k) { var sh = await loadShard(kind, k); keys[k].forEach(function (t) { if (sh[t]) lists.push(decode(sh[t])); }); }));
  } else {
    var ks = Object.keys(TW.sk[kind] || {}).filter(function (k) { return w.length >= 3 ? k === w.slice(0, 3) : k.indexOf(w) === 0; });
    await Promise.all(ks.map(async function (k) { var sh = await loadShard(kind, k); Object.keys(sh).forEach(function (t) { if (t.indexOf(w) === 0) lists.push(decode(sh[t])); }); }));
  }
  return lists.length ? union(lists) : [];
}
function locate(gid) { // -> {b, sec, seg}
  var M = TW.sm.meta, lo = 0, hi = M.length - 1;
  while (lo < hi) { var mid = (lo + hi + 1) >> 1; if (M[mid][0] <= gid) lo = mid; else hi = mid - 1; }
  var bm = M[lo], off = gid - bm[0], cum = bm[2], s = 0;
  while (s < cum.length - 1 && cum[s] <= off) s++;
  var seg = off - (s ? cum[s - 1] : 0) + 1;
  return { b: BY[TW.sm.books[lo]], sec: bm[1][s], seg: seg };
}
function searchPage(q) {
  var qs = q.q || '';
  main.innerHTML = '<h1>חיפוש</h1><div class="panel"><input type="search" id="q" class="find" style="margin:0" placeholder="הקלידו מילה או ביטוי (עברית)…" value="' + esc(qs) + '">' +
    '<div><label><input type="radio" name="mode" value="exact"> מילה מדויקת</label><label><input type="radio" name="mode" value="pref" checked> גם עם אותיות שימוש (ו,ה,ב,כ,ל,מ,ש)</label><label><input type="radio" name="mode" value="starts"> מתחיל ב…</label></div>' +
    '<div><label><input type="checkbox" id="phrase"> ביטוי מדויק (המילים ברצף)</label>' +
    '<label><input type="radio" name="layer" value="base" checked> בטקסט בלבד</label><label><input type="radio" name="layer" value="comm"> במפרשים בלבד</label><label><input type="radio" name="layer" value="all"> בטקסט ובמפרשים</label></div>' +
    '<div>' + C.cats.map(function (c) { return '<label><input type="checkbox" class="sc" value="' + c.id + '" checked> ' + esc(c.he) + '</label>'; }).join('') +
    ' <select id="bk"><option value="">כל הספרים</option>' + C.books.map(function (b) { return '<option value="' + b.id + '">' + esc(b.he) + '</option>'; }).join('') + '</select> <button class="pri" id="go">חפש</button></div></div><div id="res"></div>';
  $('#go').onclick = run; $('#q').addEventListener('keydown', function (e) { if (e.key === 'Enter') run(); });
  if (qs) run(); else $('#q').focus();
  var ST = null;
  async function run() {
    var text = $('#q').value.trim(), res = $('#res');
    var words = normWords(text, 2); if (!words.length) { res.innerHTML = '<p class="muted">הקלידו לפחות מילה אחת של שתי אותיות.</p>'; return; }
    var mode = document.querySelector('input[name=mode]:checked').value, layer = document.querySelector('input[name=layer]:checked').value, phrase = $('#phrase').checked && words.length > 1;
    var cats = [].slice.call(document.querySelectorAll('.sc:checked')).map(function (e) { return e.value; }), bk = $('#bk').value;
    res.innerHTML = '<p class="loading">מחפש…</p>';
    try { await metaReady(); } catch (e) { res.innerHTML = '<p>קבצי החיפוש חסרים (data/s).</p>'; return; }
    if (layer !== 'base' && !TW.sm.comm) { res.innerHTML = '<p>המהדורה הזו נבנתה בלי אינדקס מפרשים.</p>'; return; }
    var hits = [];
    var kinds = layer === 'all' ? ['b', 'c'] : [layer === 'comm' ? 'c' : 'b'];
    for (var ki = 0; ki < kinds.length; ki++) {
      var kind = kinds[ki], acc = null;
      for (var wi = 0; wi < words.length; wi++) {
        var pl = await wordPostings(kind, words[wi], mode);
        acc = acc ? intersect(acc, pl) : pl; if (!acc.length) break;
      }
      (acc || []).forEach(function (v) { hits.push(kind === 'c' ? { gid: Math.floor(v / 4096), who: v % 4096 } : { gid: v }); });
    }
    // scope filter
    var allowed = {}; C.books.forEach(function (b) { if (cats.indexOf(b.cat) >= 0 && (!bk || b.id === bk)) allowed[b.id] = 1; });
    hits = hits.filter(function (h) { h.loc = locate(h.gid); return allowed[h.loc.b.id]; });
    ST = { hits: hits, words: words, mode: mode, phrase: phrase, shown: 0, ok: 0, scan: 0, text: text };
    res.innerHTML = '<p class="muted" id="cnt"></p><div id="list"></div><p><button id="more" hidden>עוד תוצאות</button></p>';
    $('#more').onclick = more; await more();
  }
  async function more() {
    var L = $('#list'), want = 20, got = 0;
    while (ST.scan < ST.hits.length && got < want) {
      var h = ST.hits[ST.scan++], d = await getSec(h.loc.b.id, h.loc.sec).catch(function () { return null; }); if (!d) continue;
      var texts = h.who === undefined ? [d.t[h.loc.seg - 1] || ''] : ((d.c[TW.cat.who[h.who]] || {})[String(h.loc.seg)] || []);
      var best = null;
      for (var t = 0; t < texts.length && !best; t++) if (verify(texts[t], ST)) best = texts[t];
      if (best === null) { if (ST.phrase || h.who !== undefined) continue; best = texts[0] || ''; }
      got++; ST.ok++;
      var row = document.createElement('div'); row.className = 'res';
      row.innerHTML = '<a class="ref" href="#/b/' + h.loc.b.id + '/' + encodeURIComponent(h.loc.sec) + '?seg=' + h.loc.seg + '">' + esc(h.loc.b.he) + ' ' + esc(secLabel(h.loc.b, h.loc.sec)) + ' · ' + segLabel(h.loc.b, h.loc.seg) +
        (h.who !== undefined ? ' <small>(' + esc((h.loc.b.comm.filter(function (c) { return c[2] === h.who; })[0] || [0, TW.cat.who[h.who]])[1]) + ')</small>' : '') + '</a><div class="sn">' + snippet(best, ST) + '</div>';
      L.appendChild(row);
    }
    var rest = ST.scan < ST.hits.length; $('#more').hidden = !rest;
    $('#cnt').textContent = ST.ok ? ('מוצגות ' + ST.ok + ' תוצאות' + (rest ? ' · יש עוד' : '')) : 'לא נמצאו תוצאות.';
  }
  function matchTerm(w, st) { // does normalized token w match any query word under the mode?
    return st.words.some(function (q) { if (st.mode === 'starts') return w.indexOf(q) === 0; if (w === q) return true; if (st.mode === 'pref') { var p = w.length - q.length; return (p === 1 || p === 2) && w.slice(p) === q && /^[ובהכלמש]+$/.test(w.slice(0, p)); } return false; });
  }
  function verify(raw, st) {
    var ws = normWords(raw, 1);
    if (!st.phrase) return st.words.every(function (q) { return ws.some(function (w) { return matchTerm1(w, q, st.mode); }); });
    for (var i = 0; i + st.words.length <= ws.length; i++) { var ok = true; for (var j = 0; j < st.words.length; j++) if (!matchTerm1(ws[i + j], st.words[j], st.mode)) { ok = false; break; } if (ok) return true; }
    return false;
  }
  function matchTerm1(w, q, mode) { if (mode === 'starts') return w.indexOf(q) === 0; if (w === q) return true; if (mode === 'pref') { var p = w.length - q.length; return (p === 1 || p === 2) && w.slice(p) === q && /^[ובהכלמש]+$/.test(w.slice(0, p)); } return false; }
  function snippet(raw, st) {
    var s = raw.replace(/<\/?(?:big|small|b|i|strong|em|span|sup)\b[^>]*>/g, '').replace(/<[^>]*>/g, ' ').replace(CANT, '').replace(/\s+/g, ' ');
    var parts = s.split(/([א-ת֑-ׇ"'״׳]+)/), out = '', first = -1;
    parts.forEach(function (p, i) { if (/^[א-ת]/.test(p) && matchTerm(normWord(p), st)) { if (first < 0) first = i; out += '<mark>' + esc(p) + '</mark>'; } else out += esc(p); });
    if (out.length > 420 && first >= 0) { var plain = parts.slice(0, first).join('').length; var start = Math.max(0, plain - 120); out = (start ? '… ' : '') + highlightSlice(parts, st, start, 320); }
    return out;
  }
  function highlightSlice(parts, st, start, len) { var pos = 0, out = ''; parts.forEach(function (p) { var e = pos + p.length; if (e > start && pos < start + len) out += /^[א-ת]/.test(p) && matchTerm(normWord(p), st) ? '<mark>' + esc(p) + '</mark>' : esc(p); pos = e; }); return out + ' …'; }
}

/* ---------- about ---------- */
function about() {
  main.innerHTML = '<h1>הוראות ורישיונות</h1><div class="panel big">' +
    '<h3>איך משתמשים</h3><ol><li>פותחים את הקובץ <b>index.html</b> בדפדפן (אדג׳, כרום, פיירפוקס). לא צריך אינטרנט ולא התקנה.</li>' +
    '<li>בוחרים ספר, ואז פרק או דף. הכפתור "הגדרות ומפרשים" בוחר אילו מפרשים להציג, ניקוד, טעמים, גודל אות ורקע כהה.</li>' +
    '<li>לחיצה על "מפרשים" ליד פסוק או קטע פותחת את המפרשים שלו.</li>' +
    '<li>"חיפוש" מחפש בכל הספרייה. אפשר לחפש מילה מדויקת, מילה עם אותיות שימוש, תחילת מילה, או ביטוי ברצף.</li></ol>' +
    '<h3>העתקה</h3><p>כדי להעתיק לכונן אחר: מעתיקים את כל התיקייה. אל תפתחו קובץ אחד לבד, כי הקבצים תלויים זה בזה.</p>' +
    '<h3>מקורות ורישיון</h3><p>הטקסטים והמפרשים מ<a href="https://www.sefaria.org">ספריא</a>, כל אחד ברישיון שלו. <a href="SOURCES.html">רשימת כל המקורות והרישיונות</a>. ההפצה מותרת <b>בחינם בלבד</b> ועם ציון המקור. אסור למכור.</p>' +
    '<p class="muted">נבנה: ' + esc(C.built) + ' · ' + C.books.length + ' ספרים</p></div>';
}

/* ---------- start ---------- */
C = TW.cat; C.books.forEach(function (b) { BY[b.id] = b; });
applyTheme(); route();
})();
