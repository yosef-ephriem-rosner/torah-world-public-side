/* Vilna-style (tzuras hadaf) pages for paper: every daf is laid out again so that the text fills exactly one A4 (or A3 / Letter) sheet, then printed or saved as PDF by the browser.
   Uses the site's own renderer (daf-renderer.js) and the reader's helpers in app.js (S, WORKS, tzCfg, dhBold, HEWHO, api, modal, lang ...). */
(function () {
  const SIZES = { A4: [210, 297], A3: [297, 420], Letter: [216, 279] }, MM = 96 / 25.4, NIKUD = /[\u05b0-\u05bd\u05bf\u05c1\u05c2\u05c4\u05c5\u05c7]/g, TAAM = /[\u0591-\u05af]/g, FF = '"Frank Ruhl Libre",serif';
  const el = (c, html) => { const d = document.createElement('div'); if (c) d.className = c; if (html != null) d.innerHTML = html; return d; };
  const bail = () => { if (P.stop) throw new Error('stopped'); };
  const P = window.TWP = { stop: false, minFont: 99, log: [] };
  const clean = (s, o) => { s = String(s).replace(/<sup[^>]*footnote[^>]*>[\s\S]*?<\/sup>|<i class="footnote">[\s\S]*?<\/i>/g, ''); if (!o.taamim) s = s.replace(TAAM, ''); if (!o.nikud) s = s.replace(NIKUD, ''); return s; };
  // html of the three texts for segments a..b
  function texts(data, cfg, o, a, b, first) {
    const isDaf = S.W.type === 'daf', num = i => isDaf ? '' : `<b class="pn">${gem(i)}</b> `, inR = c => c.idx >= a && c.idx <= b || (c.idx === 0 && first);
    const main = data.segments.filter(x => x.idx >= a && x.idx <= b).map(x => `<span class="sg">${num(x.idx)}${clean(x.he, o)}</span>`).join(' ');
    const side = whos => data.comments.map((c, k) => ({ c, k })).filter(({ c }) => whos.includes(c.who) && inR(c)).sort((x, y) => x.c.idx - y.c.idx || whos.indexOf(x.c.who) - whos.indexOf(y.c.who) || x.k - y.k)
      .map(({ c }) => `<span class="cs" data-who="${esc(c.who)}">${whos.length > 1 ? `<b class="cn">${esc(HEWHO[c.who] || c.who)}</b> ` : ''}${dhBold(clean(c.he, o), c.who)}</span>`).join(' ');
    return { main, inner: side(cfg.inner), outer: side(cfg.outer) };
  }
  // the renderer keeps its sizes in one shared style rule; give every sheet its own copy so that sheets do not change each other
  let rule = null; const own = h => { rule = rule || [...document.styleSheets].map(x => { try { return x.cssRules[0]; } catch { } }).find(x => x && x.selectorText === '.' + h.classList[h.classList.length - 1] || x && /dafRoot/.test(x.selectorText)); for (const k of rule.style) if (k.startsWith('--')) h.style.setProperty(k, rule.style.getPropertyValue(k)); };
  // The renderer estimates where one text ends and the next one widens. Measure the real lines and move the widening point down until nothing overlaps.
  const lines = c => { const g = document.createRange(); g.selectNodeContents(c.text); const m = new Map(); for (const q of g.getClientRects()) { if (q.width < 2) continue; const k = Math.round((q.top + q.bottom) / 2 / 6), o = m.get(k) || m.get(k - 1); if (o) { o.l = Math.min(o.l, q.left); o.r = Math.max(o.r, q.right); o.t = Math.min(o.t, q.top); o.b = Math.max(o.b, q.bottom); } else m.set(k, { l: q.left, r: q.right, t: q.top, b: q.bottom }); } return [...m.values()]; };
  const clash = (A, B) => { let d = 0; for (const a of A) for (const b of B) if (a.l + 3 < b.r && b.l + 3 < a.r) { const v = Math.min(a.b, b.b) - Math.max(a.t, b.t); if (v > 5) d = Math.max(d, v); } return d; };
  function settle(h, c, sp) {
    const v = { inner: sp.inner || 0, outer: sp.outer || 0 }, up = (k, d) => { v[k] += Math.max(4, d); h.style.setProperty('--spacerHeights-' + k, v[k] + 'px'); }; let bad = 0;
    for (let i = 0; i < 24; i++) {
      const M = lines(c.main), I = lines(c.inner), O = lines(c.outer), a = clash(M, I), b = clash(M, O), e = clash(I, O); bad = Math.max(a, b, e); if (!bad) break;
      if (a) up('inner', a); if (b) up('outer', b); if (e && !a && !b) up(v.inner > v.outer ? 'inner' : 'outer', e);
    }
    const high = () => Math.max(c.main.el.offsetHeight, c.inner.el.offsetHeight, c.outer.el.offsetHeight), hit = () => { const M = lines(c.main), I = lines(c.inner), O = lines(c.outer); return clash(M, I) || clash(M, O) || clash(I, O); }, put = (k, x) => h.style.setProperty('--spacerHeights-' + k, x + 'px');
    // the other way round: a commentary that stays narrow below the end of the others may widen earlier
    if (!bad) for (const k of v.inner > v.outer ? ['inner', 'outer'] : ['outer', 'inner']) {
      if (v[k] < 60) continue; const H0 = high(); put(k, v[k] - 40); if (hit() || high() >= H0) { put(k, v[k]); continue; }
      let lo = 0, hi = v[k] - 40; for (let i = 0; i < 7 && hi - lo > 8; i++) { const m = (lo + hi) / 2; put(k, m); if (hit()) lo = m; else hi = m; } v[k] = hi; put(k, hi);
    }
    P.clash = bad; const H = high(); h.style.height = H + 'px';
    P.used = [c.main, c.inner, c.outer].reduce((a, x) => a + lines(x).reduce((q, l) => q + (l.r - l.l) * (x === c.main ? 27 : 17), 0), 0) / (H * h.offsetWidth); return H;
  }
  function lay(box, t, W, amud) {   // -> height at design width W (font 19/13)
    box.innerHTML = ''; const h = el('pdaf' + (P.rashi ? ' rs' : '')); h.style.width = W + 'px'; box.append(h);
    if (!t.inner && !t.outer) { h.classList.add('plain'); h.innerHTML = t.main; return h.offsetHeight; }
    const r = dafRenderer(h, { contentWidth: W + 'px', mainWidth: '46%', padding: { vertical: '8px', horizontal: '14px' }, innerPadding: '4px', outerPadding: '4px', fontFamily: { main: FF, inner: P.rashi ? '"Noto Rashi Hebrew",' + FF : FF, outer: P.rashi ? '"Noto Rashi Hebrew",' + FF : FF }, fontSize: { main: '19px', side: '13px' }, lineHeight: { main: '27px', side: '17px' } });
    r.render(t.main, t.inner, t.outer, amud); own(h); return settle(h, r.containers, r.spacerHeights);
  }
  // choose the design width whose height has the paper's proportions: the type is then as large as this page allows
  function fit(box, t, amud, w, hgt, minW, maxW) {
    const R = hgt / w; let W = 1000, H = lay(box, t, W, amud), best = null;
    for (let i = 0; i < 9; i++) {
      if (H <= R * W && !P.clash && (!best || W < best.W)) best = { W, H };
      let n = Math.sqrt(W * H / R); if (Math.abs(n - W) < 3) n = H > R * W ? W + 8 : W - 8; n = Math.round(Math.max(minW, Math.min(maxW, n)));
      if (best && best.H > 0.985 * R * best.W || n === W) break; W = n; H = lay(box, t, W, amud);
    }
    while (!best && W < maxW) { W = Math.min(maxW, Math.round(W * 1.03) + 1); H = lay(box, t, W, amud); if (H <= R * W && !P.clash) best = { W, H }; }
    if (!best) return null; if (W !== best.W) lay(box, t, best.W, amud); return best;
  }
  function sheet(o, head, right, who) {
    const [pw, ph] = SIZES[o.size], s = el('psheet'); s.style.width = pw + 'mm'; s.style.height = (ph - 0.5) + 'mm';
    s.innerHTML = `<div class="phead" style="left:${o.m}mm;right:${o.m}mm;top:${o.m - 2}mm"><b>${esc(right)}</b><span>${esc(head)}</span><i>${esc(who)} · עולם התורה</i></div>`;
    const b = el('pbody'); b.style.cssText = `left:${o.m}mm;top:${o.m + 6}mm;width:${pw - 2 * o.m}mm;height:${ph - 2 * o.m - 6}mm`; s.append(b); return [s, b, (pw - 2 * o.m) * MM, (ph - 2 * o.m - 6) * MM];
  }
  const place = (b, w, f) => { const h = b.firstChild; h.style.transform = `scale(${w / f.W})`; h.style.transformOrigin = '100% 0'; const pt = 13 * w / f.W * 0.75; P.minFont = Math.min(P.minFont, pt); return pt; };
  // one section of a book -> sheets appended to root
  P.section = async function (root, work, sec, o) {
    const W = WORKS[work], data = await api(`/section?work=${work}&sec=${encodeURIComponent(sec)}`), old = S; P.rashi = o.rashi;
    S = { work, sec, W, data, sel: null, notes: [], links: { links: [], incoming: [] } };
    try {
      const isDaf = W.type === 'daf', cfg = o.cfg || tzCfg(), amud = isDaf && sec.endsWith('b') ? 'b' : 'a', idx = data.segments.map(x => x.idx), name = W.he.replace(/^גמרא /, 'מסכת ');
      const right = isDaf ? W.label(sec).replace('דף ', '') : W.label(sec);
      const who = [...cfg.inner, ...cfg.outer].map(w => HEWHO[w] || w).join(' · '), add = () => { const [s, b, w, h] = sheet(o, name, right, who); root.append(s); return [s, b, w, h]; };
      if (!idx.length) return 0;
      if (isDaf || o.one) {
        const [s, b, w, h] = add(), t = texts(data, cfg, o, idx[0], idx[idx.length - 1], true), f = fit(b, t, amud, w, h, 640, isDaf ? 2400 : 1500);
        if (f) { place(b, w, f); P.log.push([work, sec, f.W, P.clash, +(f.H / f.W * w / h).toFixed(3), +P.used.toFixed(2)]); return 1; } s.remove(); if (o.one) return 0;
      }
      if (!cfg.inner.length && !cfg.outer.length) { flow(root, texts(data, cfg, o, idx[0], idx[idx.length - 1], true).main, o, name, right); return 1; }
      let i = 0, n = 0; const D = 1000;   // other books: as many verses/segments as fit on each sheet
      while (i < idx.length) {
        bail(); const [s, b, w, h] = add(), R = h / w, ok = j => lay(b, texts(data, cfg, o, idx[i], idx[j], i === 0), D, amud) <= R * D;
        let lo = i - 1, hi = i, step = 1; while (hi < idx.length && ok(hi)) { lo = hi; hi += step; step *= 2; } hi = Math.min(hi, idx.length);
        while (hi - lo > 1) { const m = (lo + hi) >> 1; if (ok(m)) lo = m; else hi = m; }
        const j = Math.max(lo, i), t = texts(data, cfg, o, idx[i], idx[j], i === 0), f = fit(b, t, amud, w, h, 900, 1500);
        if (f) place(b, w, f); else { s.remove(); flow(root, `<div class="fm">${t.main}</div>${t.inner}<br>${t.outer}`, o, name, right); }
        i = j + 1; n++; await new Promise(r => setTimeout(r));
      }
      return n;
    } finally { S = old; }
  };
  function flow(root, html, o, name, right) { const d = el('pflow' + (o.rashi ? ' rs' : ''), `<h3>${esc(name)} · ${esc(right)}</h3><div>${html}</div>`); d.style.padding = o.m + 'mm'; root.append(d); }
  P.root = function (o) {
    let r = document.getElementById('twp'); if (r) r.remove(); r = el('he'); r.id = 'twp';   // .he = the page translator leaves it alone
     document.body.append(r);
    let st = document.getElementById('twpst'); if (!st) { st = document.createElement('style'); st.id = 'twpst'; document.head.append(st); }
    const [w, h] = SIZES[o.size];
    st.textContent = `#twp{position:absolute;left:-20000px;top:0;direction:rtl;color:#000;background:#fff;text-align:justify;font-family:${FF}}
#twp .psheet{contain:size;position:relative;overflow:hidden;background:#fff;break-after:page;break-inside:avoid}#twp .psheet:last-child{break-after:auto}
#twp .phead{position:absolute;display:grid;grid-template-columns:1fr auto 1fr;font:15px ${FF};border-bottom:.6px solid #000;height:6mm;line-height:5.4mm}#twp .phead b{font-size:18px}#twp .phead span{font-weight:700}#twp .phead i{font-style:normal;font-size:10px;text-align:left}
#twp .pbody{position:absolute;overflow:visible}#twp .pdaf{color:#000}#twp .pdaf.plain{font:19px/27px ${FF}}#twp .pn{font-size:.72em}#twp .cn{font-size:.9em;font-weight:700;background:none;color:#000;padding:0;border:0}#twp .dh{text-decoration:none;border:0;color:#000}#twp *{color:#000!important}
#twp .rs .cs,#twp .rs .cs *:not(.cn){font-family:"Noto Rashi Hebrew",${FF}}
#twp .pflow{width:${w}mm;box-sizing:border-box;break-after:page;font:15px/1.5 ${FF}}#twp .fm{font-size:19px;margin-bottom:8px}
@media print{@page{size:${w}mm ${h}mm;margin:0}html,body{background:#fff!important;margin:0!important;padding:0!important}body.twprint>*:not(#twp){display:none!important}body.twprint #twp{position:static;left:0}}`;
    return r;
  };
  P.fonts = () => Promise.all([`19px ${FF}`, `700 19px ${FF}`, '13px "Noto Rashi Hebrew"'].map(f => document.fonts.load(f, 'אבג'))).then(() => document.fonts.ready);
  P.make = async function (work, secs, o, tick) {
    P.stop = false; P.minFont = 99; await P.fonts(); const r = P.root(o); for (let i = 0; i < secs.length; i++) { bail(); if (tick) tick(i, secs.length); await P.section(r, work, secs[i], o); await new Promise(q => setTimeout(q)); } return r;
  };
  P.clear = () => { document.body.classList.remove('twprint'); const r = document.getElementById('twp'); if (r) r.remove(); };
  P.dialog = function () {
    if (!S || !S.W) return; const { work, sec, W } = S, he = lang === 'he', T = (e, h) => he ? h : e, i0 = W.secs.indexOf(sec), opts = k => W.secs.map((x, i) => `<option value="${i}" ${i === k ? 'selected' : ''}>${esc(W.label(x))}</option>`).join(''), isDaf = W.type === 'daf', f = flags();
    const d = modal(`<h3>${T('Print / save as PDF', 'הדפסה / שמירה כ-PDF')} · ${esc(W.he)}</h3><p class="mut">${isDaf ? T('Vilna-style page: each amud fills one sheet.', 'צורת הדף: כל עמוד ממלא דף נייר אחד.') : T('Vilna-style pages with the mefarshim you chose for this kind of book.', 'צורת הדף עם המפרשים שבחרתם לסוג ספר זה.')}</p>
    <div class="row"><label>${T('From', 'מ')}</label><select id="pf">${opts(i0)}</select><label>${T('To', 'עד')}</label><select id="pt">${opts(i0)}</select></div>
    <div class="row"><label>${T('Paper', 'נייר')}</label><select id="ps"><option>A4</option><option>A3</option><option>Letter</option></select><label>${T('Margins', 'שוליים')}</label><select id="pm"><option value="8">8 mm</option><option value="12">12 mm</option><option value="18">18 mm</option></select></div>
    <div class="row"><label class="chk"><input type="checkbox" id="pn" ${f.nikud ? 'checked' : ''}> ${T('Nikud', 'ניקוד')}</label>${isDaf ? '' : `<label class="chk"><input type="checkbox" id="pta" ${f.taamim ? 'checked' : ''}> ${T('Cantillation', 'טעמים')}</label>`}<label class="chk"><input type="checkbox" id="pr" ${pref.get('rs', true) ? 'checked' : ''}> ${T('Rashi script', 'כתב רש״י')}</label></div>
    <p class="mut" style="font-size:12px">${T('In the print window choose “Save as PDF” to get a file. Tosafot-heavy pages get small type on A4; A3 is larger.', 'בחלון ההדפסה אפשר לבחור ״שמירה כ-PDF״ כדי לקבל קובץ. בדפים עם הרבה תוספות האותיות קטנות ב-A4; ב-A3 הן גדולות יותר.')}</p>
    <div class="row"><button id="pgo">${T('Prepare and print', 'הכנה והדפסה')}</button><button class="ghost" id="pstop">${T('Cancel', 'ביטול')}</button><span id="pp" class="mut"></span></div>`, () => { P.stop = true; });
    const q = s => d.querySelector(s); q('#pstop').onclick = () => { P.stop = true; closeModal(); };
    q('#pf').onchange = () => { if (+q('#pt').value < +q('#pf').value) q('#pt').value = q('#pf').value; };
    q('#pgo').onclick = async () => {
      const a = +q('#pf').value, b = Math.max(a, +q('#pt').value), o = { size: q('#ps').value, m: +q('#pm').value, nikud: q('#pn').checked, taamim: !!(q('#pta') && q('#pta').checked), rashi: q('#pr').checked };
      q('#pgo').disabled = true;
      try { await P.make(work, W.secs.slice(a, b + 1), o, (i, n) => { q('#pp').textContent = `${i + 1} / ${n}`; }); closeModal(); document.body.classList.add('twprint'); addEventListener('afterprint', () => setTimeout(P.clear, 500), { once: true }); setTimeout(() => print(), 60); }
      catch (e) { P.clear(); if (e.message !== 'stopped') { q('#pp').textContent = e.message; q('#pgo').disabled = false; } }
    };
  };
})();
