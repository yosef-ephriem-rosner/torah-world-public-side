// Extras for the reader: (1) English translation beside / under the Hebrew, (2) photos of the original printed page.
// Data comes from /api/extras (R2 en/<book>/<sec>.json and scans/<book>.json). Nothing is shown for sections that have none.
// Loaded before app.js; uses its helpers (S, pref, esc, h, $, $$, selectSeg, renderText) only at call time.
const TWX = (() => {
  let X = null, zoom = 1, page = 0, ver = 0;
  const CLEAN = /^(B|I|SMALL|BIG|BR|STRONG|EM|SUP)$/;
  // translations are data from outside: keep plain formatting tags only, never attributes
  function safe(html) {
    const t = document.createElement('template'); t.innerHTML = String(html || '');
    for (const e of [...t.content.querySelectorAll('*')]) {
      if (/^(SCRIPT|STYLE|IFRAME|OBJECT|TEMPLATE)$/.test(e.tagName)) { e.remove(); continue; }
      if (!CLEAN.test(e.tagName)) { e.replaceWith(...e.childNodes); continue; }
      for (const a of [...e.attributes]) e.removeAttribute(a.name);
    }
    return t.innerHTML;
  }
  const kindKey = k => k + ':' + (S.W.type === 'daf' ? 'daf' : 'text');
  const enOn = () => !!(X && X.en.length && pref.get(kindKey('en'), false));
  // W.orig: leaflets whose original pages are the first view; the text stands behind them (search) and comes up with the button
  const origKey = () => 'origtext:' + S.work, orig = () => !!(S && S.W && S.W.orig && !pref.get(origKey(), false));
  const photoOnly = () => !!(S && S.W && (S.W.photo || (orig() && X && X.scans.length))), scOn = () => !!(X && X.scans.length && (photoOnly() || pref.get(kindKey('scan'), false)));
  const isPage = () => !!$('#text #daf');         // Vilna-style layouts have no room for a line under each segment
  const V = () => X.en[Math.min(ver, X.en.length - 1)];

  async function load(work, sec) {
    X = null; zoom = pref.get('scanzoom', 1); page = 0; ver = 0;
    const r = await fetch(`/api/extras?work=${work}&sec=${encodeURIComponent(sec)}`).catch(() => null);
    const j = r && r.ok ? await r.json().catch(() => null) : null;
    if (!S || S.work !== work || S.sec !== sec) return;
    X = { en: PROFILE.english((j && j.en) || []), scans: (j && j.scans) || [], sources: (j && j.sources) || [], clean: !!(j && j.clean) };
    const eb = $('#enbtn'), sb = $('#scbtn'); if (!eb || !sb) return;
    eb.hidden = !X.en.length; sb.hidden = !X.scans.length || !!S.W.photo;
    const name = () => { if (S.W.orig) sb.textContent = orig() ? (lang === 'he' ? 'טקסט' : 'Text') : (lang === 'he' ? 'הדפים המקוריים' : 'Original pages'); }; name(); const rd0 = $('#rd'); if (rd0) rd0.classList.toggle('photoonly', photoOnly());
    eb.onclick = () => { pref.set(kindKey('en'), !enOn()); sync(true); };
    sb.onclick = () => {
      if (S.W.orig) { pref.set(origKey(), orig()); if (!orig()) pref.set(kindKey('scan'), false); name(); if ($('#rd')) $('#rd').classList.toggle('photoonly', photoOnly()); }
      else pref.set(kindKey('scan'), !scOn());
      sync(true);
    };
    sync(enOn() || scOn());
  }
  function sync(redraw) {
    const rd = $('#rd'); if (!rd || !X) return;
    const e = enOn(), s = scOn();
    $('#enbtn').setAttribute('aria-pressed', e); $('#scbtn').setAttribute('aria-pressed', s);
    rd.classList.toggle('xscan', s); drawScan(s);
    if (redraw) renderText().then(() => { paintHighlights(); });   // the width changed; afterText() runs inside renderText
    else afterText();
  }
  // ---- English
  function afterText() {
    const box = $('#text'), pane = $('#enpane'); if (!box || !pane) return;
    $$('.enl', box).forEach(x => x.remove()); pane.hidden = true; pane.innerHTML = '';
    if (!enOn()) return;
    const v = V(), src = verLine(v);
    if (isPage()) {
      pane.hidden = false;
      pane.innerHTML = `<h2>English</h2>${src}<div class="enlist">${S.data.segments.filter(g => v.seg[g.idx]).map(g => `<p dir="ltr" lang="en" data-en="${g.idx}" tabindex="0" role="button"><b class="enn">${g.idx}</b> ${safe(v.seg[g.idx])}</p>`).join('')}</div>`;
      const pick = p => selectSeg(+p.dataset.en, 'commentary');
      pane.onclick = ev => { const p = ev.target.closest('[data-en]'); if (p && !getSelection().toString().trim()) pick(p); };
      pane.onkeydown = ev => { const p = ev.target.closest('[data-en]'); if (p && (ev.key === 'Enter' || ev.key === ' ')) { ev.preventDefault(); pick(p); } };
    } else {
      $$('.sg', box).forEach(g => { const t = v.seg[g.dataset.idx]; if (t) g.insertAdjacentHTML('afterend', `<span class="enl" dir="ltr" lang="en">${safe(t)}</span>`); });
      box.insertAdjacentHTML('beforeend', `<div class="enl ensrc">${src}</div>`);
    }
    $$('.enver').forEach(s => { s.onchange = () => { ver = +s.value; afterText(); }; });
  }
  const url = u => /^https?:\/\//i.test(u || '') ? u : '';
  function verLine(v) {
    const pickr = X.en.length > 1 ? `<select class="enver" aria-label="English version">${X.en.map((e, i) => `<option value="${i}" ${e === v ? 'selected' : ''}>${esc(e.title)}</option>`).join('')}</select>` : `<b>${esc(v.title)}</b>`;
    return `<div class="mut enmeta" dir="ltr">${pickr} · ${esc(v.license)}${url(v.source) ? ` · <a href="${esc(url(v.source))}" target="_blank" rel="noopener">source</a>` : ''} · <span>Holy names are abbreviated, footnotes removed</span>${/community/i.test(v.title) ? ' · <span>Community translation: quality varies</span>' : ''}</div>`;
  }
  function mark(idx) {   // the selected line is marked in the English list too
    $$('#enpane [data-en]').forEach(p => p.classList.toggle('sel', +p.dataset.en === idx));
    const p = idx && $(`#enpane [data-en="${idx}"]`), l = p && p.closest('.enlist'); if (p && l) l.scrollTop = p.offsetTop - l.offsetTop - 8;
  }
  // ---- original page
  const NAMES = { h: (en, he) => (lang === 'he' ? he : en), t() { return this.h('Before you open the photos', 'לפני פתיחת הצילומים'); },
    long() { return this.h('These are photos of the original print. They may show G-d\'s holy names written out in full. Some forbid using such pages, on a screen or printed, because the holy names may not be erased. If you are not sure, ask your rav.', 'אלה צילומים של הדפוס המקורי. ייתכן שמופיעים בהם שמות הקודש בכתיבם המלא. יש האוסרים להשתמש בדפים כאלה, על מסך או בהדפסה, משום איסור מחיקת השם. אם אינכם בטוחים, שאלו רב.'); },
    short() { return this.h('Photo of the original print: holy names may appear in full. Some forbid using such pages because the names may not be erased.', 'צילום הדפוס המקורי: ייתכן שמופיעים בו שמות הקודש בכתיבם המלא. יש האוסרים שימוש בדפים כאלה משום איסור מחיקת השם.'); },
    yes() { return this.h('I understand, show the photos', 'הבנתי, להציג את הצילומים'); }, no() { return this.h('Do not show', 'לא להציג'); } };
  function drawScan(on) {
    const p = $('#scanpane'); if (!p) return; p.hidden = !on; if (!on) { p.innerHTML = ''; return; }
    if (!X.clean && !pref.get('namesok:' + S.work, false)) {   // owner's rule: ask before a photo is shown, once for each sefer; a source checked to be free of written-out names carries "clean"
      p.innerHTML = `<div class="nameswarn" role="alertdialog" aria-label="${NAMES.t()}"><h2>${NAMES.t()}</h2><p>${NAMES.long()}</p><div class="row"><button type="button" data-n="1">${NAMES.yes()}</button><button type="button" class="ghost" data-n="0">${NAMES.no()}</button></div></div>`;
      p.onclick = e => { const b = e.target.closest('[data-n]'); if (!b) return; if (b.dataset.n === '1') { pref.set('namesok:' + S.work, true); drawScan(true); } else if (photoOnly()) location.hash = '#/'; else { pref.set(kindKey('scan'), false); sync(true); } }; return;
    }
    const P = X.scans, c = P[Math.min(page, P.length - 1)], s = X.sources[c.src] || {};
    const label = `${S.W.he} ${S.W.label(S.sec)}`;
    p.innerHTML = `<div class="scbar"><b>Original page</b><span class="scnav" ${P.length > 1 ? '' : 'hidden'}><button class="ghost icon sm" data-s="prev" aria-label="Previous photo" ${page ? '' : 'disabled'}>◀</button><span dir="ltr">${page + 1} / ${P.length}</span><button class="ghost icon sm" data-s="next" aria-label="Next photo" ${page < P.length - 1 ? '' : 'disabled'}>▶</button></span>
      <span class="sczoom"><button class="ghost icon sm" data-s="out" aria-label="Zoom out">−</button><button class="ghost sm" data-s="fit">Fit</button><button class="ghost icon sm" data-s="in" aria-label="Zoom in">+</button></span><button class="ghost icon sm" data-s="close" aria-label="Close original page">✕</button></div>
      <div class="scview" tabindex="0" aria-label="Original page, scroll to move"><img src="/${esc(c.img)}" width="${+c.w || 1400}" height="${+c.h || 2100}" alt="${esc('Photo of the printed page: ' + label)}" draggable="false"></div>
      <div class="mut scsrc">${esc(s.name || '')}${s.license ? ' · ' + esc(s.license) : ''}${url(c.page_url || s.url) ? ` · <a href="${esc(url(c.page_url || s.url))}" target="_blank" rel="noopener">source</a>` : ''}<br>${X.clean ? '' : `<span>${NAMES.short()}</span>`}</div>`;
    const v = $('.scview', p), img = $('img', p);
    const setZ = (z, keep) => { const cx = (v.scrollLeft + v.clientWidth / 2) / (v.scrollWidth || 1), cy = (v.scrollTop + v.clientHeight / 2) / (v.scrollHeight || 1); zoom = Math.max(1, Math.min(5, z)); pref.set('scanzoom', zoom); img.style.width = zoom * 100 + '%'; if (keep) { v.scrollLeft = cx * v.scrollWidth - v.clientWidth / 2; v.scrollTop = cy * v.scrollHeight - v.clientHeight / 2; } };
    setZ(zoom);
    img.onerror = () => { v.innerHTML = '<p class="mut" style="padding:20px">The photo could not be loaded.</p>'; };
    p.onclick = e => {
      const b = e.target.closest('[data-s]'); if (!b) return; const a = b.dataset.s;
      if (a === 'in') setZ(zoom * 1.35, true); else if (a === 'out') setZ(zoom / 1.35, true); else if (a === 'fit') setZ(1, true);
      else if (a === 'close') { pref.set(kindKey('scan'), false); sync(true); $('#scbtn').focus(); }
      else { page += a === 'next' ? 1 : -1; drawScan(true); }
    };
    let d = null;                                      // drag to move (mouse); touch uses normal scrolling
    v.onpointerdown = e => { if (e.pointerType !== 'mouse' || e.button) return; d = [e.clientX, e.clientY, v.scrollLeft, v.scrollTop]; v.setPointerCapture(e.pointerId); };
    v.onpointermove = e => { if (d) { v.scrollLeft = d[2] - (e.clientX - d[0]); v.scrollTop = d[3] - (e.clientY - d[1]); } };
    v.onpointerup = v.onpointercancel = () => { d = null; };
  }
  return { load, afterText, mark, safe, sheet: () => innerWidth <= 900 || !!(S && $('#rd') && $('#rd').classList.contains('xscan')) };
})();
