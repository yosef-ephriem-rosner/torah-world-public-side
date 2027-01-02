/* Find a sefer: by name, author, the sefer it explains, century, kind of text, with a shiur. Data: /finder.json (scripts/authors/build_finder.py) and the catalog.
   Also: the authors list, a page for each author, and a box "author" above the results of the ordinary search. */
(function () {
  const H = () => document.documentElement.lang === 'he', T = (en, he) => H() ? he : en;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const nrm = s => String(s || '').toLowerCase().replace(/[\u0591-\u05c7'"׳״”“’`]/g, '').replace(/[ךםןףץ]/g, c => 'כמנפצ'['ךםןףץ'.indexOf(c)]).replace(/[^a-z\u05d0-\u05ea0-9]+/g, ' ').trim();
  const STOP = new Set(['רבי', 'רב', 'הרב', 'ר', 'rabbi', 'rav', 'r', 'reb', 'rabbeinu', 'רבינו', 'רבנו', 'ben', 'בנ', 'ב', 'of', 'the']);
  const toks = s => nrm(s).split(' ').filter(w => w && !STOP.has(w));
  let D = null, DP = null, shiur = {};
  const load = () => DP || (DP = Promise.all([fetch('/finder.json').then(r => r.json()), window.dafShiurim ? window.dafShiurim() : {}, window.seriesShiurim ? window.seriesShiurim() : {}]).then(([d, s, s2]) => {
    shiur = { ...s, ...s2 }; d.a = d.authors.map((a, i) => ({ i, he: a[0], en: a[1], born: a[2], died: a[3], land: a[4], key: ' ' + nrm(a.slice(0, 2).join(' ') + ' ' + a[5]) + ' ', books: [] }));
    for (const [id, b] of Object.entries(d.books)) for (const i of b[0] || []) d.a[i].books.push(id); return D = d;
  }).catch(e => { DP = null; throw e; }));
  const lib = () => window.TWLIB();                                     // [[id, book], ...] of the version the reader chose
  const aName = a => T(a.en || a.he, a.he || a.en), years = a => a.died || a.born ? ` (${a.born || '?'}–${a.died || '?'})` : '';
  const cent = c => c < 0 ? T(`${-c}. century before the common era`, `המאה ה־${-c} לפני הספירה`) : `${(c - 1) * 100 + 1}–${c * 100}`;
  const kindOf = (id, w) => w.photo ? 'photo' : w.orig ? 'orig' : /-dicta-/.test(id) ? 'ocr' : 'typed';
  const KIND = () => ({ typed: T('Typed text', 'טקסט מוקלד'), ocr: T('Computer-read text', 'טקסט שנקרא במחשב'), orig: T('Original pages with text', 'דפים מקוריים עם טקסט'), photo: T('Photos only', 'צילומים בלבד') });
  const hitAuthor = (a, q) => { const k = a.key; return q.length && q.every(w => k.includes(' ' + w + ' ') || (w.length > 3 && k.includes(' ' + w)) || (w.length > 3 && w[0] === 'ה' && k.includes(' ' + w.slice(1)))); };
  const st = { q: '', a: '', cat: '', ex: '', c: '', k: '', sh: false, sort: 'name', n: 60 };
  const bookCard = ([id, w]) => { const b = D.books[id] || [], au = (b[0] || []).map(i => D.a[i]); return `<div class="card" style="padding:10px 14px"><a class="he" href="#/read/${id}/${encodeURIComponent(w.secs[0])}"><b>${esc(w.he)}</b></a> <span class="mut" dir="ltr">${esc(w.en || '')}</span><div class="mut" style="font-size:13px">${au.map(a => `<a href="#/author/${a.i}">${esc(aName(a))}</a>${years(a)}`).join(', ')}${b[1] ? ` · ${cent(b[1])}` : ''} · ${esc(KIND()[kindOf(id, w)])}${shiur[id] ? ' · 🎧' : ''}</div></div>`; };
  function results() {
    const q = toks(st.q), L = lib().filter(([id, w]) => {
      const b = D.books[id] || []; if (st.cat && w.cat !== st.cat) return false; if (st.a !== '' && !(b[0] || []).includes(+st.a)) return false; if (st.ex && !(b[2] || []).includes(st.ex)) return false;
      if (st.c && b[1] !== +st.c) return false; if (st.k && kindOf(id, w) !== st.k) return false; if (st.sh && !shiur[id]) return false;
      if (!q.length) return true; const t = ' ' + nrm(w.he + ' ' + (w.en || '')) + ' ' + (b[0] || []).map(i => D.a[i].key).join(' '); return q.every(x => t.includes(' ' + x) || (x.length > 3 && x[0] === 'ה' && t.includes(' ' + x.slice(1))));
    });
    const y = id => { const b = D.books[id] || [], a = b[0] && D.a[b[0][0]]; return (a && a.died) || (b[1] ? b[1] * 100 - 50 : 9999); };
    return L.sort((x, z) => st.sort === 'year' ? y(x[0]) - y(z[0]) : x[1].he.localeCompare(z[1].he, 'he'));
  }
  window.finderPage = async function (qs) {
    const app = document.getElementById('app'); app.innerHTML = '…'; try { await load(); } catch { app.innerHTML = `<div class="card">${T('The list could not be loaded. Please try again.', 'הרשימה לא נטענה. נסו שוב.')}</div>`; return; }
    if (!/^#\/find/.test(location.hash)) return;
    const p = new URLSearchParams(qs || ''); for (const k of ['q', 'a', 'cat', 'ex', 'c', 'k', 'sort']) st[k] = p.get(k) || (k === 'sort' ? 'name' : ''); st.sh = p.get('sh') === '1'; st.n = 60;
    const B = lib(), W = Object.fromEntries(B), cats = [...new Set(B.map(x => x[1].cat))], exN = {}, cN = {}; for (const [id] of B) { const b = D.books[id] || []; for (const e of b[2] || []) if (W[e]) exN[e] = (exN[e] || 0) + 1; if (b[1]) cN[b[1]] = (cN[b[1]] || 0) + 1; }
    const sel = (id, label, opts, v) => `<label style="display:flex;flex-direction:column;font-size:13px;min-width:150px;flex:1">${label}<select id="${id}"><option value="">${T('All', 'הכול')}</option>${opts.map(([k, t]) => `<option value="${esc(k)}" ${String(k) === String(v) ? 'selected' : ''}>${esc(t)}</option>`).join('')}</select></label>`;
    const au = D.a.map(a => ({ ...a, n: a.books.filter(b => W[b]).length })).filter(a => a.n).sort((x, y) => aName(x).replace(/^(ר׳|רבי|הרב) /, '').localeCompare(aName(y).replace(/^(ר׳|רבי|הרב) /, ''), H() ? 'he' : 'en'));
    app.innerHTML = `<div class="card"><h1 style="margin:0 0 6px;font-size:26px">${T('Find a sefer', 'חיפוש ספר')}</h1>
      <input id="fq" type="search" style="width:100%" value="${esc(st.q)}" placeholder="${T('Name of the sefer or of the author, e.g. Rambam, Chida, Kli Yakar', 'שם הספר או המחבר, למשל רמב״ם, חיד״א, כלי יקר')}" aria-label="${T('Name of the sefer or author', 'שם הספר או המחבר')}">
      <div style="display:flex;flex-wrap:wrap;gap:8px 12px;margin-top:10px">${sel('fa', T('Author', 'מחבר'), au.map(a => [a.i, `${aName(a)} (${a.n})`]), st.a)}${sel('fcat', T('Subject', 'תחום'), cats.map(c => [c, T(c, (window.TWCAT(c) || c))]), st.cat)}${sel('fex', T('Explains the sefer', 'מפרש את'), Object.keys(exN).sort((a, b) => W[a].he.localeCompare(W[b].he, 'he')).map(e => [e, `${W[e].he} (${exN[e]})`]), st.ex)}${sel('fc', T('Years', 'שנים'), Object.keys(cN).map(Number).sort((a, b) => a - b).map(c => [c, `${cent(c)} (${cN[c]})`]), st.c)}${sel('fk', T('Kind of text', 'סוג הטקסט'), Object.entries(KIND()), st.k)}</div>
      <div class="row" style="margin-top:8px;flex-wrap:wrap"><label class="chk"><input type="checkbox" id="fsh" ${st.sh ? 'checked' : ''}> 🎧 ${T('Has shiurim', 'יש שיעורים')}</label><label>${T('Order', 'סדר')} <select id="fs"><option value="name">${T('By name', 'לפי שם')}</option><option value="year" ${st.sort === 'year' ? 'selected' : ''}>${T('By time', 'לפי זמן')}</option></select></label><button class="ghost sm" id="fclr">${T('Clear all', 'ניקוי הכול')}</button><a href="#/authors">${T('All authors', 'כל המחברים')}</a></div>
      <p class="mut" style="font-size:13px;margin:8px 0 0">${T('To search inside the text of all seforim, use the search box at the top.', 'לחיפוש בתוך הטקסט של כל הספרים השתמשו בתיבת החיפוש למעלה.')}</p></div><div id="fr"></div>`;
    const $ = s => app.querySelector(s);
    const draw = () => {
      const r = results(), q = toks(st.q), A = q.length && st.a === '' ? D.a.filter(a => hitAuthor(a, q) && a.books.some(b => W[b])).slice(0, 8) : [];
      const M = q.length ? Object.entries(D.who).filter(([w]) => { const k = ' ' + nrm(w + ' ' + (window.TWWHO(w) || '')) + ' '; return q.every(x => k.includes(' ' + x)); }).map(([w, l]) => [w, l.filter(b => W[b] && !(window.HIDDEN && (HIDDEN.who[b] || []).includes(w)))]).filter(x => x[1].length).slice(0, 6) : [];
      $('#fr').innerHTML = `${A.length ? `<div class="card"><b>${T('Authors', 'מחברים')}</b><div>${A.map(a => `<a class="chip" href="#/author/${a.i}">${esc(aName(a))}${years(a)} · ${a.books.filter(b => W[b]).length}</a>`).join(' ')}</div></div>` : ''}
        ${M.length ? `<div class="card"><b>${T('Mefarshim shown on the page of other seforim', 'מפרשים שמופיעים על הדף של ספרים אחרים')}</b>${M.map(([w, l]) => `<details><summary>${esc(T(w, window.TWWHO(w) || w))} · ${l.length}</summary>${l.slice(0, 120).map(b => `<a class="chip he" href="#/shelf/${b}/${encodeURIComponent(W[b].secs[0])}/${encodeURIComponent(w)}">${esc(W[b].he)}</a>`).join(' ')}</details>`).join('')}</div>` : ''}
        <p role="status" style="font-weight:600;margin:10px 4px">${r.length.toLocaleString()} ${T('seforim', 'ספרים')}</p>${r.slice(0, st.n).map(bookCard).join('')}${r.length > st.n ? `<button class="ghost" id="fmore">${T('Show more', 'הצגת עוד')}</button>` : ''}${r.length ? '' : `<p class="mut">${T('Nothing found. Try fewer filters or another spelling.', 'לא נמצא דבר. נסו פחות סינונים או כתיב אחר.')}</p>`}`;
      if ($('#fmore')) $('#fmore').onclick = () => { st.n += 120; draw(); };
      const o = new URLSearchParams(); for (const k of ['q', 'a', 'cat', 'ex', 'c', 'k']) if (st[k] !== '') o.set(k, st[k]); if (st.sh) o.set('sh', '1'); if (st.sort !== 'name') o.set('sort', st.sort); history.replaceState(null, '', '#/find' + (String(o) ? '?' + o : ''));
    };
    let tm; $('#fq').oninput = e => { clearTimeout(tm); tm = setTimeout(() => { st.q = e.target.value; st.n = 60; draw(); }, 180); };
    for (const [id, k] of [['fa', 'a'], ['fcat', 'cat'], ['fex', 'ex'], ['fc', 'c'], ['fk', 'k'], ['fs', 'sort']]) $('#' + id).onchange = e => { st[k] = e.target.value; st.n = 60; draw(); };
    $('#fsh').onchange = e => { st.sh = e.target.checked; draw(); }; $('#fclr').onclick = () => { history.replaceState(null, '', '#/find'); window.finderPage(''); }; draw();
  };
  window.authorsPage = async function () {
    const app = document.getElementById('app'); app.innerHTML = '…'; await load(); if (!/^#\/authors/.test(location.hash)) return; const W = Object.fromEntries(lib()), sortN = a => aName(a).replace(/^(ר׳|רבי|הרב|ר') /, ''), L = D.a.map(a => ({ ...a, n: a.books.filter(b => W[b]).length })).filter(a => a.n).sort((x, y) => sortN(x).localeCompare(sortN(y), H() ? 'he' : 'en')), G = {}; for (const a of L) (G[(sortN(a)[0] || '?').toUpperCase()] ||= []).push(a);
    app.innerHTML = `<h1 style="font-size:26px">${T('Authors', 'מחברים')} <span class="mut">${L.length}</span></h1><p><a href="#/find">← ${T('Find a sefer', 'חיפוש ספר')}</a></p>${Object.entries(G).map(([k, l]) => `<div class="card"><b>${esc(k)}</b><div>${l.map(a => `<a class="chip" href="#/author/${a.i}">${esc(aName(a))} · ${a.n}</a>`).join(' ')}</div></div>`).join('')}`;
  };
  window.authorPage = async function (i) {
    const app = document.getElementById('app'); app.innerHTML = '…'; await load(); const a = D.a[+i], W = Object.fromEntries(lib()); if (!a) { location.hash = '#/authors'; return; } if (!/^#\/author\//.test(location.hash)) return;
    const L = a.books.filter(b => W[b]).map(b => [b, W[b]]).sort((x, y) => x[1].he.localeCompare(y[1].he, 'he')), G = {}; for (const x of L) (G[x[1].cat] ||= []).push(x);
    app.innerHTML = `<p><a href="#/authors">← ${T('All authors', 'כל המחברים')}</a></p><h1 style="font-size:28px">${esc(aName(a))}</h1><p class="mut">${esc([T(a.he, a.en), years(a).trim(), a.land].filter(Boolean).join(' · '))}</p><p>${L.length} ${T('seforim', 'ספרים')}</p>${Object.entries(G).map(([c, l]) => `<h2 style="font-size:19px">${esc(T(c, window.TWCAT(c) || c))} · ${l.length}</h2>${l.map(bookCard).join('')}`).join('')}<p class="mut" style="font-size:12px">${T('Years and places from Sefaria’s index of authors; years can be estimates.', 'השנים והמקומות מתוך רשימת המחברים של ספריא; ייתכן שהשנים משוערות.')}</p>`;
    document.title = `${aName(a)} — Torah World`;
  };
  window.authorInSearch = async function (q, app) {
    const t = toks(q); if (!t.length || t.length > 5) return; try { await load(); } catch { return; } if (!location.hash.startsWith('#/search')) return;
    const W = Object.fromEntries(lib()), A = D.a.filter(a => hitAuthor(a, t)).map(a => [a, a.books.filter(b => W[b]).length]).filter(x => x[1]).sort((x, y) => y[1] - x[1]).slice(0, 5); if (!A.length || document.getElementById('so-author')) return;
    const h = app.querySelector('h2'); if (h) h.insertAdjacentHTML('beforebegin', `<div class="card" id="so-author"><b>${T('Authors with this name', 'מחברים בשם הזה')}</b><div>${A.map(([a, n]) => `<a class="chip" href="#/author/${a.i}">${esc(aName(a))}${years(a)} · ${n} ${T('seforim', 'ספרים')}</a>`).join(' ')}</div></div>`);
  };
})();
