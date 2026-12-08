/* Topics: browse page (#/topics, #/topics/<id>) and topic cards above the normal search results. Data: /api/topics (worker/topics.js).
   Self-contained: injects its own CSS, uses the globals of app.js (api, esc, $, WORKS, secLabel, lang, ME, toast) only when present. */
(function () {
  const he = () => typeof lang !== 'undefined' && lang === 'he';
  const D = {
    'Topics': 'נושאים', 'Browse by topic': 'עיון לפי נושא', 'Topic': 'נושא', 'All topics': 'כל הנושאים', 'Filter topics': 'סינון נושאים', 'Search by idea or topic': 'חיפוש לפי רעיון או נושא',
    'Part of': 'חלק מ', 'Sub-topics': 'תתי-נושאים', 'Also called': 'נקרא גם', 'Where to learn about this': 'היכן ללמוד על כך', 'Show more': 'עוד', 'Show less': 'פחות',
    'Matching topics': 'נושאים תואמים', 'Open topic': 'פתיחת הנושא', 'passages': 'קטעים', 'Suggest a passage for this topic': 'הצעת קטע לנושא זה', 'Book': 'ספר', 'Section (e.g. 21a, 4, 259)': 'פרק / דף / סימן (למשל 21א, 4, 259)',
    'Line / verse number (optional)': 'מספר שורה / פסוק (לא חובה)', 'Why does it belong here? (optional)': 'למה זה שייך לכאן? (לא חובה)', 'Send suggestion': 'שליחת הצעה', 'Thanks! Your suggestion is saved as a community suggestion and is not published until reviewed.': 'תודה! ההצעה נשמרה כהצעת הקהילה ולא תפורסם לפני בדיקה.',
    'Please log in to suggest a topic tag': 'יש להתחבר כדי להציע תיוג', 'Community suggestions (not reviewed)': 'הצעות הקהילה (טרם נבדקו)', 'community suggestion': 'הצעת קהילה', 'No passages are tagged for this topic yet.': 'עדיין אין קטעים מתויגים לנושא זה.',
    'Topics are not available right now.': 'הנושאים אינם זמינים כרגע.', 'Loading…': 'טוען…', 'Seed location': 'מיקום יסוד', 'Heading match': 'התאמת כותרת', 'Linked': 'קישור', 'AI suggestion': 'הצעת בינה מלאכותית', 'Community': 'קהילה',
    'Tanakh': 'תנ״ך', 'Mishnah': 'משנה', 'Talmud': 'תלמוד', 'Rishonim': 'ראשונים ומפרשים', 'Halacha': 'הלכה', 'Other': 'אחר', 'Seed locations are assigned by the editors; headings are matched automatically; links follow cross-references; AI suggestions are labeled and checked on a sample.': 'מיקומי יסוד נקבעים על ידי העורכים; כותרות מותאמות אוטומטית; קישורים עוקבים אחר הפניות; הצעות בינה מלאכותית מסומנות ונבדקות במדגם.',
    'Home': 'בית', 'confidence': 'ודאות', 'No topic matches.': 'אין נושא תואם.', 'More topics': 'נושאים נוספים', 'sections': 'חלקים'
  };
  if (window.HE && HE.E) Object.assign(HE.E, D);
  const t = k => (he() && D[k]) || k;
  const E = s => (typeof esc === 'function' ? esc(s) : String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])));
  const A = (p, o) => (typeof api === 'function' ? api(p, o) : fetch('/api' + p).then(r => r.json()));
  const CORP = ['Tanakh', 'Mishnah', 'Talmud', 'Rishonim', 'Halacha', 'Other'];
  const BADGE = { anchor: 'Seed location', heading: 'Heading match', link: 'Linked', ai: 'AI suggestion', lex: 'Heading match', user: 'Community' };
  const name = x => he() ? (x.he || x.en) : (x.en || x.he);
  const alt = x => he() ? x.en : x.he;
  const css = document.createElement('style');
  css.textContent = `.tp-cards{margin:10px 0 18px}.tp-card{border-inline-start:4px solid var(--acc)}.tp-card h2{font-size:20px;margin:0 0 4px}.tp-sub{font-size:14px;color:var(--mut);margin:0 0 6px}
  .tp-badge{display:inline-block;border:1px solid var(--mut);border-radius:10px;padding:0 7px;font-size:12px;color:var(--ink);margin-inline-start:6px;white-space:nowrap}.tp-badge.ai{border-style:dashed}.tp-badge.user{border-style:dotted}
  .tp-list{list-style:none;margin:6px 0;padding:0}.tp-list li{padding:6px 0;border-bottom:1px solid var(--line)}.tp-list li:last-child{border:0}.tp-ref{font-family:"Frank Ruhl Libre","Times New Roman",serif;font-size:17px}
  .tp-corp h3{font-size:15px;margin:14px 0 2px}.tp-tree ul{list-style:none;margin:0;padding-inline-start:18px}.tp-tree>ul{padding:0}.tp-tree li{padding:3px 0}.tp-tg{min-width:32px;margin-inline-end:4px}
  .tp-n{color:var(--mut);font-size:12px;margin-inline-start:6px}.tp-form label{display:block;margin:8px 0 2px;font-size:13px}.tp-form input,.tp-form select,.tp-form textarea{width:100%;max-width:420px}.tp-form textarea{min-height:60px}`;
  document.head.append(css);
  const cacheQ = new Map();
  const qfetch = (q, extra = '') => { const k = q + '|' + extra; if (!cacheQ.has(k)) cacheQ.set(k, A('/topics?q=' + encodeURIComponent(q) + extra).then(r => { if (!r) cacheQ.delete(k); return r; }, () => { cacheQ.delete(k); return null; })); return cacheQ.get(k); };
  const wlabel = (x) => {
    const lbl = typeof secLabel === 'function' && typeof WORKS !== 'undefined' && WORKS[x.w] ? secLabel(x.w, x.s) : ((he() ? x.he : x.en) || x.w) + ' ' + x.s;
    let s = lbl;
    if (x.e && x.e !== x.s) { const l2 = typeof secLabel === 'function' && typeof WORKS !== 'undefined' && WORKS[x.w] ? WORKS[x.w].label(x.e) : x.e; s += ' – ' + l2; }
    if (x.i) s += ' · ' + x.i + (x.j && x.j !== x.i ? '–' + x.j : '');
    return s;
  };
  const href = x => `#/read/${x.w}/${encodeURIComponent(x.s)}${x.i ? '/' + x.i : ''}`;
  const badge = x => `<span class="tp-badge ${E(x.p)}" title="${E(t('confidence'))} ${Math.round((x.c || 0) * 100)}%">${E(t(BADGE[x.p] || x.p))}</span>`;
  const row = x => `<li><a class="tp-ref" href="${href(x)}">${E(wlabel(x))}</a>${badge(x)}${x.p === 'heading' || x.p === 'link' ? `<div class="mut" style="font-size:12px">${E(x.r || '')}</div>` : ''}</li>`;

  /* ---------- topic cards above the search results ---------- */
  async function searchCards(q) {
    const r = await qfetch(q, '&passages=1&per=3'); const app = document.getElementById('app');
    if (!r || !r.topics || !r.topics.length || !app) return;
    const h1 = app.querySelector('h1'); if (!h1 || app.querySelector('#topiccards')) return;
    const top = r.topics.filter(x => x.score >= 0.62).slice(0, 3); if (!top.length) return;
    const tr = await A('/topics/tree').catch(() => null), kids = {}; ((tr && tr.topics) || []).forEach(x => (kids[x.p || ''] = kids[x.p || ''] || []).push(x));
    const tot = x => (x.n || 0) + (kids[x.id] || []).reduce((s, c) => s + tot(c), 0); // own + sub-topic passages, same as the topics page
    if (app.querySelector('#topiccards')) return;
    const sec = document.createElement('section'); sec.id = 'topiccards'; sec.className = 'tp-cards'; sec.setAttribute('aria-labelledby', 'tp-h');
    sec.innerHTML = `<h2 id="tp-h" class="mut" style="font-size:14px;margin:6px 0">${E(t('Matching topics'))}</h2>` + top.map((x, i) => {
      const ps = (r.passages[x.id] || {}); const list = [];
      for (const c of CORP) for (const p of (ps[c] || []).slice(0, 2)) list.push({ c, p });
      return `<div class="card tp-card"><h3 style="font-size:20px;margin:0"><a href="#/topics/${E(x.id)}" class="he">${E(name(x))}</a> <span class="mut" style="font-size:14px">${E(alt(x) || '')}</span></h3>
        <p class="tp-sub"><span lang="en" dir="ltr">${E(x.d || '')}</span> · <b>${tot(x)}</b> ${E(t('passages'))}</p>
        ${list.length ? `<ul class="tp-list">${list.slice(0, 6).map(({ c, p }) => `<li><span class="mut" style="font-size:12px">${E(t(c))}</span> <a class="tp-ref" href="${href(p)}">${E(wlabel(p))}</a>${badge(p)}</li>`).join('')}</ul>` : ''}
        <a class="btn" href="#/topics/${E(x.id)}">${E(t('Open topic'))}</a></div>`;
    }).join('');
    h1.after(sec);
  }
  /* ---------- browse page ---------- */
  async function topicsPage(id) {
    const app = document.getElementById('app'); document.title = t('Topics') + ' — ' + (he() ? 'עולם התורה' : 'Torah World');
    if (id) return topicPage(id);
    app.innerHTML = `<h1 style="font-size:30px">${E(t('Browse by topic'))}</h1><p class="mut">${E(t('Loading…'))}</p>`;
    const r = await A('/topics/tree').catch(() => null);
    if (!r || !r.topics || !r.topics.length) { app.innerHTML = `<h1 style="font-size:30px">${E(t('Topics'))}</h1><p class="mut">${E(t('Topics are not available right now.'))}</p>`; return; }
    const kids = {}; r.topics.forEach(x => (kids[x.p || ''] = kids[x.p || ''] || []).push(x));
    const tot = x => (x.n || 0) + (kids[x.id] || []).reduce((s, c) => s + tot(c), 0); // parents show their own + sub-topic passages (was 0 for every top-level topic)
    const lab = x => `<a href="#/topics/${E(x.id)}" class="he">${E(name(x))}</a><span class="tp-n">${E(alt(x) || '')} · ${tot(x)}</span>`;
    const node = x => (kids[x.id] ? `<li class="tp-par"><button type="button" class="ghost sm tp-tg" aria-expanded="false" aria-label="${E(name(x))} — ${E(t('Sub-topics'))}">▸</button> ${lab(x)}<ul hidden>${kids[x.id].map(node).join('')}</ul></li>` : `<li>${lab(x)}</li>`);
    app.innerHTML = `<h1 style="font-size:30px">${E(t('Browse by topic'))}</h1>
      <p class="mut">${E(t('Seed locations are assigned by the editors; headings are matched automatically; links follow cross-references; AI suggestions are labeled and checked on a sample.'))}</p>
      <form id="tp-f" role="search" class="row"><label for="tp-q" class="mut">${E(t('Search by idea or topic'))}</label><input id="tp-q" type="search" autocomplete="off" placeholder="${E(he() ? 'כיבוד הורים, רצון חופשי, השבת אבדה…' : 'honoring parents, כיבוד אב ואם, free will…')}"><button class="sm">⌕</button></form>
      <div id="tp-res"></div><div class="card tp-tree" id="tp-tree"><ul>${(kids[''] || []).map(node).join('')}</ul></div>`;
    app.querySelectorAll('.tp-tg').forEach(b => b.onclick = () => { const ul = b.parentElement.querySelector('ul'); const open = ul.hidden; ul.hidden = !open; b.setAttribute('aria-expanded', open); b.textContent = open ? '▾' : '▸'; });
    const f = document.getElementById('tp-f'), res = document.getElementById('tp-res');
    f.onsubmit = async e => {
      e.preventDefault(); const q = document.getElementById('tp-q').value.trim(); if (q.length < 2) { res.innerHTML = ''; return; }
      const j = await qfetch(q, '&passages=0'); const hit = (j && j.topics || []).filter(x => x.score >= 0.55);
      res.innerHTML = hit.length ? `<div class="chips" role="list">${hit.map(x => `<a class="chip" role="listitem" href="#/topics/${E(x.id)}">${E(name(x))}</a>`).join('')}</div>` : `<p class="mut">${E(t('No topic matches.'))}</p>`;
    };
  }
  async function topicPage(id) {
    const app = document.getElementById('app'); app.innerHTML = `<p class="mut">${E(t('Loading…'))}</p>`;
    const r = await A('/topics/' + encodeURIComponent(id) + '?per=40').catch(() => null);
    if (!r || !r.topic) { app.innerHTML = `<h1>${E(t('Topics'))}</h1><p class="mut">${E(t('Topics are not available right now.'))}</p><p><a href="#/topics">${E(t('All topics'))}</a></p>`; return; }
    const x = r.topic; document.title = name(x) + ' — ' + (he() ? 'עולם התורה' : 'Torah World');
    const al = [...((r.al && r.al.he) || []), ...((r.al && r.al.en) || [])].filter(a => a && a !== x.he && a !== x.en).slice(0, 14);
    const sections = CORP.map(c => { const L = r.passages[c] || []; if (!L.length) return ''; const more = L.length > 6;
      return `<section class="tp-corp" aria-labelledby="tc-${c}"><h3 id="tc-${c}">${E(t(c))} <span class="tp-n">${L.length}</span></h3><ul class="tp-list" data-corp="${c}">${L.map((p, i) => (i < 6 ? row(p) : row(p).replace('<li>', '<li hidden>'))).join('')}</ul>${more ? `<button class="ghost sm tp-more" data-c="${c}">${E(t('Show more'))}</button>` : ''}</section>`; }).join('');
    const comm = (r.community || []).length ? `<h3>${E(t('Community suggestions (not reviewed)'))}</h3><ul class="tp-list">${r.community.map(c => `<li><a class="tp-ref" href="#/read/${E(c.work)}/${E(c.sec)}${c.idx ? '/' + c.idx : ''}">${E((typeof secLabel === 'function' && typeof WORKS !== 'undefined' && WORKS[c.work]) ? secLabel(c.work, c.sec) : c.work + ' ' + c.sec)}${c.idx ? ' · ' + c.idx : ''}</a><span class="tp-badge user">${E(t('community suggestion'))}</span>${c.note ? `<div class="mut" style="font-size:12px">${E(c.note)}</div>` : ''}</li>`).join('')}</ul>` : '';
    const books = typeof WORKS !== 'undefined' ? Object.entries(WORKS).map(([k, w]) => `<option value="${E(k)}">${E(w.he || k)}${w.en ? ' · ' + E(w.en) : ''}</option>`).join('') : '';
    app.innerHTML = `<nav class="crumbs" aria-label="Breadcrumb"><a href="#/">${E(t('Home'))}</a> › <a href="#/topics">${E(t('Topics'))}</a>${r.parent && r.parent.he ? ` › <a href="#/topics/${E(r.parent.id)}">${E(name(r.parent))}</a>` : ''}</nav>
      <h1 class="he" style="font-size:30px;margin:6px 0">${E(name(x))} <span class="mut" style="font-size:18px">${E(alt(x) || '')}</span></h1>
      <p lang="en" dir="ltr" style="text-align:start">${E(x.d || '')}</p>
      ${al.length ? `<p class="mut" style="font-size:13px">${E(t('Also called'))}: ${al.map(E).join(' · ')}</p>` : ''}
      ${r.children && r.children.length ? `<h2 style="font-size:16px">${E(t('Sub-topics'))}</h2><div class="chips">${r.children.map(c => `<a class="chip" href="#/topics/${E(c.id)}">${E(name(c))}</a>`).join('')}</div>` : ''}
      <h2 style="font-size:20px;margin-top:18px">${E(t('Where to learn about this'))} <span class="tp-n">${r.total}</span></h2>
      <div class="card">${sections || `<p class="mut">${E(t('No passages are tagged for this topic yet.'))}</p>`}</div>${comm}
      <details class="card tp-form"><summary>${E(t('Suggest a passage for this topic'))}</summary><form id="tp-sug">
        <label for="tps-w">${E(t('Book'))}</label><select id="tps-w" required>${books}</select>
        <label for="tps-s">${E(t('Section (e.g. 21a, 4, 259)'))}</label><input id="tps-s" required maxlength="30">
        <label for="tps-i">${E(t('Line / verse number (optional)'))}</label><input id="tps-i" inputmode="numeric" maxlength="5">
        <label for="tps-n">${E(t('Why does it belong here? (optional)'))}</label><textarea id="tps-n" maxlength="300"></textarea>
        <p><button class="sm">${E(t('Send suggestion'))}</button></p></form></details>`;
    app.querySelectorAll('.tp-more').forEach(b => b.onclick = () => { const ul = app.querySelector(`ul[data-corp="${b.dataset.c}"]`); const hidden = ul.querySelectorAll('li[hidden]'); if (hidden.length) { hidden.forEach(l => l.hidden = false); b.textContent = t('Show less'); } else { ul.querySelectorAll('li').forEach((l, i) => l.hidden = i >= 6); b.textContent = t('Show more'); } });
    const f = document.getElementById('tp-sug'); if (f) f.onsubmit = async e => {
      e.preventDefault();
      try { await A('/topics/suggest', { method: 'POST', body: { topic: id, work: document.getElementById('tps-w').value, sec: document.getElementById('tps-s').value.trim(), idx: +document.getElementById('tps-i').value || 0, note: document.getElementById('tps-n').value } }); if (typeof toast === 'function') toast(t('Thanks! Your suggestion is saved as a community suggestion and is not published until reviewed.')); f.reset(); }
      catch (er) { if (typeof toast === 'function') toast(/log in|401/i.test(er.message) ? t('Please log in to suggest a topic tag') : er.message); }
    };
  }
  window.topicsPage = topicsPage;
  /* ---------- non-invasive hooks: topic cards on the search page, a tile on the home page ---------- */
  function scan() {
    const app = document.getElementById('app'); if (!app) return;
    const h1 = app.querySelector('h1');
    if (/^#\/search/.test(location.hash) && h1 && /^(Search|חיפוש):/.test(h1.textContent.trim()) && !app.querySelector('#topiccards')) {
      const q = decodeURIComponent((location.hash.split('q=')[1] || '').split('&')[0]).replace(/\+/g, ' '); if (q.length >= 2) searchCards(q).catch(() => { });
    }
    const feats = app.querySelector('.feats');
    if (feats && !feats.querySelector('[data-tp]')) { const a = document.createElement('a'); a.className = 'feat'; a.href = '#/topics'; a.dataset.tp = '1'; a.innerHTML = `<span class="ic">❖</span><span><b>${E(t('Topics'))}</b><span class="d">${E(he() ? 'חיפוש לפי רעיון: כיבוד הורים, בחירה חופשית…' : 'Find passages by idea: honoring parents, free will…')}</span></span>`; feats.prepend(a); }
  }
  new MutationObserver(() => { clearTimeout(scan.t); scan.t = setTimeout(scan, 120); }).observe(document.getElementById('app') || document.body, { childList: true, subtree: true });
  addEventListener('hashchange', () => setTimeout(scan, 400));
})();
