/* Visuals: a "mefaresh" of charts, trees, timelines, plans and photos (docs/VISUALS.md is the contract).
   Data: /visuals/index.json (which works have some) and /visuals/<work>.json. Only entries with "checked": true are shown.
   On localhost ?drafts=1 also shows the unchecked ones, with a red mark, for the checker. */
window.VISUALS = (() => {
  const he = () => document.documentElement.lang === 'he', T = (en, h) => he() ? h : en;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const L = x => x == null ? '' : typeof x === 'object' ? (he() ? x.he || x.en : x.en || x.he) || '' : String(x);
  const drafts = /^(localhost|127\.0\.0\.1)$/.test(location.hostname) && /[?&]drafts=1/.test(location.search);
  const okFile = f => /^(\/visuals\/img\/[\w.-]+\.(svg|webp|png)|\/img\/visuals-photos\/[\w.-]+\.webp)$/.test(f || ''), okUrl = u => /^https:\/\//.test(u || '');
  const HEB = /[\u05d0-\u05ea]/, dir = s => HEB.test(String(s).replace(/<[^>]*>/g, '')) ? 'rtl' : 'ltr';
  const ICON = '<svg viewBox="0 0 24 24" width="1em" height="1em" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 16v-4M12 16V8M17 16v-6"/></svg>';
  let index = null, cur = { work: '', sec: '', items: [] }; const DOC = {}, SVGS = {};
  const getJ = u => fetch(u).then(r => r.ok ? r.json() : null).catch(() => null);
  const works = () => index || (index = getJ('/visuals/index.json').then(j => { if (!j) index = null; return j || []; }));
  const doc = w => DOC[w] || (DOC[w] = getJ(`/visuals/${w}.json`).then(j => { if (!j) delete DOC[w]; return j || {}; }));
  const seg = at => +String(at).split(':').pop().split('-')[0] || 0;   // "7:9" -> 9, "14a:3" -> 3, "6:14-25" -> 14
  // { "same": id, "at": "8:12" } puts the sign of a visual of another chapter here
  async function list(work, sec) {
    if (!(await works()).includes(work)) return [];
    const d = await doc(work), all = {}; Object.values(d).forEach(a => a.forEach(v => { if (v.id) all[v.id] = v; }));
    return (d[sec] || []).map(v => v.same ? all[v.same] && { ...all[v.same], here: v.at } : v).filter(v => v && (v.checked === true || drafts)).map(v => ({ ...v, seg: seg(v.here || v.at) }));
  }
  async function load(work, sec) {
    cur = { work, sec, items: [] };
    if (typeof PROFILE !== 'undefined' && PROFILE.lean) return;
    const items = await list(work, sec), box = document.getElementById('rmain');
    if (cur.work !== work || cur.sec !== sec || !items.length || !box || !location.hash.includes(work + '/' + sec) || document.getElementById('vzbox')) return;
    cur.items = items; mark();
    window.abovePage(box, `<details class="card" id="vzbox" style="font-size:14px;padding:8px 14px;margin-bottom:10px"><summary>🖼 ${T('Visuals', 'המחשות')} (${items.length})</summary><div class="vzlist">${items.map((v, i) => row(v, i)).join('')}</div></details>`);
    const b = document.getElementById('vzbox'); if (b) b.onclick = pick;
    const sel = typeof S !== 'undefined' && S && S.sel; if (sel && document.getElementById('tb')) side(document.getElementById('tb'), sel);
  }
  const row = (v, i) => `<button type="button" class="vzrow" data-vz="${i}"><span class="vzic">${ICON}</span><span><b>${esc(L(v.title))}</b><small>${esc(place(v.here || v.at))}${v.views.length > 1 ? ' · ' + T(`${v.views.length} views`, `${v.views.length} דעות`) : ''}${v.checked === true ? '' : ' · <span class="vzdraft">' + T('NOT CHECKED', 'לא נבדק') + '</span>'}</small></span></button>`;
  const pick = e => { const b = e.target.closest('[data-vz]'); if (!b) return; e.stopPropagation(); e.preventDefault(); open(cur.items[+b.dataset.vz]); };
  const GEM = n => typeof gem === 'function' ? gem(n) : n;
  function place(at) { const m = /^(\w+):(\d+)(?:-(\d+))?$/.exec(at || ''); if (!m) return at || ''; const daf = /^(\d+)([ab])$/.exec(m[1]); if (!he()) return at; return daf ? GEM(+daf[1]) + (daf[2] === 'a' ? ' ע״א' : ' ע״ב') : `${GEM(+m[1])}, ${GEM(+m[2])}${m[3] ? '–' + GEM(+m[3]) : ''}`; }
  // the small sign in the text; called again after every redraw of the text
  function mark() {
    document.querySelectorAll('#text .vzs').forEach(x => x.remove()); if (!cur.items.length) return;
    const by = {}; cur.items.forEach((v, i) => (by[v.seg] = by[v.seg] || []).push(i));
    for (const [k, a] of Object.entries(by)) {
      const s = document.querySelector(`#text .sg[data-idx="${k}"]`); if (!s) continue;
      const b = document.createElement('button'); b.type = 'button'; b.className = 'vzs'; b.innerHTML = ICON; b.title = `${T('Visuals', 'המחשות')}: ${a.map(i => L(cur.items[i].title)).join(' · ')}`; b.setAttribute('aria-label', b.title);
      b.onclick = e => { e.stopPropagation(); e.preventDefault(); a.length === 1 ? open(cur.items[a[0]]) : choose(a); };
      s.append(b);
    }
  }
  // in the side panel: the visuals of the chosen verse stand first, like a mefaresh
  function side(tb, sel) {
    tb.querySelectorAll('.vzside').forEach(x => x.remove()); const a = cur.items.map((v, i) => [v, i]).filter(([v]) => v.seg === sel); if (!a.length || (typeof S !== 'undefined' && S.tab !== 'commentary')) return;
    const d = document.createElement('details'); d.className = 'cm vzside'; d.open = true; d.innerHTML = `<summary>${T('Visuals', 'המחשות')} <span class="mut">${a.length}</span></summary>${a.map(([v, i]) => row(v, i)).join('')}`; d.addEventListener('click', pick); tb.prepend(d);
  }
  // ---- drawing one view
  const src = s => s ? `<div class="vzsrc">${esc(L(s))}</div>` : '';
  const cell = c => { const o = c && typeof c === 'object' ? c : null; return `${o && o.c ? `<span class="vzc vzc-${esc(o.c)}">` : ''}${esc(L(c))}${o && o.c ? '</span>' : ''}${o && o.src ? `<small class="vzat">${esc(L(o.src))}</small>` : ''}`; };
  const table = t => `<div class="vztw"><table class="vzt${t.cols.length > 3 ? ' c4' : ''}"><thead><tr>${t.cols.map(c => `<th scope="col">${esc(L(c))}</th>`).join('')}</tr></thead><tbody>${t.rows.map(r => `<tr>${r.map((c, i) => i ? `<td data-l="${esc(L(t.cols[i]))}">${cell(c)}</td>` : `<th scope="row">${cell(c)}</th>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  // bars on one scale; the line of time runs from right to left in Hebrew
  function bars(b) {
    const p = x => ((x - b.min) / (b.max - b.min) * 100).toFixed(2);
    return `<div class="vzb">${b.rows.map(r => `<div class="vzbr"><div class="vzbn"><b>${esc(L(r.name))}</b>${r.note ? ` <span>${esc(L(r.note))}</span>` : ''}${r.src ? `<small class="vzat">${esc(L(r.src))}</small>` : ''}</div><div class="vzbt">${(r.parts || [r]).map(q => q.to > q.from ? `<i class="vzc-${esc(q.c || 'a')}${q.maybe ? ' maybe' : ''}" style="inset-inline-start:${p(q.from)}%;width:${p(q.to - q.from + b.min)}%">${q.label ? `<span>${esc(L(q.label))}</span>` : ''}</i>` : `<i class="pt vzc-${esc(q.c || 'a')}" style="inset-inline-start:${p(q.from)}%"></i>`).join('')}</div></div>`).join('')}<div class="vzbx">${(b.ticks || []).map(k => `<span class="${p(k.at) > 94 ? 'z' : p(k.at) < 6 ? 'y' : ''}" style="inset-inline-start:${p(k.at)}%"><i></i>${esc(L(k.label))}</span>`).join('')}</div>${b.key ? `<div class="vzkey">${b.key.map(k => `<span><i class="vzc-${esc(k.c)}${k.maybe ? ' maybe' : ''}"></i>${esc(L(k.label))}</span>`).join('')}</div>` : ''}</div>`;
  }
  async function svg(el, f) {
    try {
      const t = await (SVGS[f] || (SVGS[f] = fetch(f).then(r => { if (!r.ok) throw 0; return r.text(); }))), d = new DOMParser().parseFromString(t, 'image/svg+xml').documentElement; if (d.nodeName !== 'svg') throw 0;
      d.querySelectorAll('script,foreignObject,style').forEach(x => x.remove()); el.replaceChildren(document.importNode(d, true));   // our own files; the colours come from the page
    } catch { delete SVGS[f]; el.innerHTML = `<p class="mut">${T('The picture could not be loaded.', 'התמונה לא נטענה.')}</p>`; }
  }
  const pic = (f, alt) => !okFile(f) ? '' : /\.svg$/.test(f) ? `<div class="vzp" data-svg="${esc(f)}" role="img" aria-label="${esc(alt)}"></div>` : `<div class="vzp"><img src="${esc(f)}" alt="${esc(alt)}" loading="lazy"></div>`;
  const cap = m => { const c = L(m.caption), k = m.credit ? credit(m) : ''; return c || k ? `<p class="mut vzcap">${esc(c)}${c && k ? ' · ' : ''}${k}</p>` : ''; };
  const quote = q => `<blockquote dir="${dir(q.q)}" lang="${HEB.test(q.q) ? 'he' : 'en'}">${esc(q.q)}${q.src ? `<cite dir="${dir(L(q.src))}">${esc(L(q.src))}</cite>` : ''}</blockquote>`;
  // the credit stands under each picture; "also" = further mefarshim on the same view; a source without a quotation is only named
  const also = a => a && a.length ? `<details class="vzalso"><summary>${T('More mefarshim', 'מפרשים נוספים')} (${a.length})</summary>${a.map(x => x.quote ? quote({ q: x.quote, src: L(x.who) && !L(x.source).startsWith(L(x.who)) ? `${L(x.who)}: ${L(x.source)}` : x.source }) : `<p class="vzsrc">${esc(L(x.who))}: ${esc(L(x.source))}</p>`).join('')}</details>` : '';
  const view = (w, v) => `<section class="vzv">${L(w.who) ? `<h3>${esc(L(w.who))}${w.status ? ` <small class="mut">· ${T('identification: ', 'הזיהוי: ')}${esc(L(w.status))}</small>` : ''}</h3>` : ''}${src(w.source)}${pic(L(w.file), L(w.alt) || L(v.title))}${w.file ? cap(w) : ''}${w.bars ? bars(w.bars) : ''}${w.table ? table(w.table) : ''}${L(w.text) ? `<p class="vzx" dir="${dir(L(w.text))}">${esc(L(w.text))}</p>` : ''}${(w.quotes || (w.quote ? [{ q: w.quote }] : [])).map(quote).join('')}${(w.more || []).map(m => pic(L(m.file), L(m.caption) || L(v.title)) + cap(m)).join('')}${also(w.also)}</section>`;
  const credit = v => { const c = v.credit || {}, a = [c.author && esc(c.author), okUrl(c.url) && `<a href="${esc(c.url)}" target="_blank" rel="noopener">${T('source', 'מקור')}</a>`, c.license && esc(c.license)].filter(Boolean).join(' · ');
    return `${v.made === 'ai-drawing' ? T('Drawing made with AI, from the sources named here.', 'ציור שנעשה בעזרת בינה מלאכותית, לפי המקורות הרשומים כאן.') : v.made === 'photo' ? T('Photo', 'צילום') : v.made === 'old-drawing' ? T('Old drawing', 'ציור ישן') : T('Chart made with AI, from the sources named here.', 'טבלה שנעשתה בעזרת בינה מלאכותית, לפי המקורות הרשומים כאן.')}${a ? ' ' + a : ''}`; };
  const ls = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch { return null; } };
  function dlg() { let d = document.getElementById('vzdlg'); if (d) return d; d = document.createElement('dialog'); d.id = 'vzdlg'; d.setAttribute('aria-labelledby', 'vztitle'); d.tabIndex = -1; document.body.append(d); d.addEventListener('click', e => { if (e.target === d) d.close(); }); d.addEventListener('close', () => { d.innerHTML = ''; }); return d; }
  function show(d) { if (d.open) return; if (d.showModal) d.showModal(); else d.setAttribute('open', ''); }
  function choose(a) { const d = dlg(); d.innerHTML = `<div class="vzhead"><h2 id="vztitle">${T('Visuals', 'המחשות')}</h2><button type="button" class="ghost icon sm" data-a="close" aria-label="${T('Close', 'סגירה')}">✕</button></div><div class="vzbody">${a.map(i => row(cur.items[i], i)).join('')}</div>`; d.onclick = e => { if (e.target.closest('[data-a=close]')) d.close(); else pick(e); }; show(d); }
  function open(v) {
    if (!v) return; const d = dlg(), n = v.views.length; let mode = ls('vzmode') || (innerWidth >= 900 && n === 2 ? 'all' : 'one'), k = 0, z = 1;
    d.innerHTML = `<div class="vzhead"><h2 id="vztitle">${esc(L(v.title))}</h2><span class="vztools"><button type="button" class="ghost icon sm" data-a="out" aria-label="${T('Smaller', 'הקטנה')}">−</button><button type="button" class="ghost icon sm" data-a="in" aria-label="${T('Larger', 'הגדלה')}">+</button><button type="button" class="ghost sm" data-a="print">${T('Print', 'הדפסה')}</button><button type="button" class="ghost icon sm" data-a="close" aria-label="${T('Close', 'סגירה')}">✕</button></span></div>
      <div class="vzbody"><p class="mut vzplace">${esc(place(v.at))}${v.checked === true ? '' : ` · <b class="vzdraft">${T('NOT CHECKED', 'לא נבדק')}</b>`}</p>${L(v.text) ? `<p dir="${dir(L(v.text))}">${esc(L(v.text))}</p>` : ''}
      ${n > 1 ? `<div class="vztabs" role="group" aria-label="${T('Views', 'דעות')}">${v.views.map((w, i) => `<button type="button" class="ghost sm" data-k="${i}">${esc(L(w.tab) || L(w.who))}</button>`).join('')}<button type="button" class="ghost sm" data-k="all">${T('All, side by side', 'הכול זה לצד זה')}</button></div>` : ''}
      <div class="vzviews"></div><p class="mut vzcr">${v.views.some(w => w.credit) ? '' : credit(v)}</p>
      <div class="vzfb"><button type="button" class="ghost sm" data-a="bad">✎ ${T('Found a mistake', 'מצאתי טעות')}</button><span role="status" class="mut"></span><form hidden><textarea rows="3" maxlength="3000" required minlength="5" aria-label="${T('What is wrong?', 'מה הטעות?')}" placeholder="${T('What is wrong? If you can, name the source.', 'מה הטעות? אם אפשר, כתבו את המקור.')}"></textarea><button class="sm">${T('Send', 'שליחה')}</button></form></div></div>`;
    const V = d.querySelector('.vzviews'), st = d.querySelector('[role=status]'), form = d.querySelector('form');
    const draw = () => { const all = mode === 'all' && n > 1; V.className = 'vzviews' + (all ? ' all' : ''); V.innerHTML = (all ? v.views : [v.views[k]]).map(w => view(w, v)).join(''); V.querySelectorAll('[data-svg]').forEach(e => svg(e, e.dataset.svg)); d.querySelectorAll('[data-k]').forEach(b => { const on = all ? b.dataset.k === 'all' : +b.dataset.k === k && b.dataset.k !== 'all'; b.setAttribute('aria-pressed', on); b.classList.toggle('on', on); }); zoom(); };
    const zoom = () => { V.style.setProperty('--vz', z); };
    const send = async (kind, message) => { const r = await fetch('/api/feedback', { method: 'POST', headers: { 'content-type': 'application/json' }, credentials: 'same-origin', body: JSON.stringify({ kind, message, page: location.href }) }); if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || r.statusText); };
    const thanks = () => { st.textContent = T('Thank you!', 'תודה!'); };
    form.onsubmit = async e => { e.preventDefault(); const t = form.querySelector('textarea'), b = form.querySelector('button'); b.disabled = true; try { await send('bug', `[visual ${v.id}] ${t.value.trim()}`); form.hidden = true; t.value = ''; thanks(); } catch (x) { st.textContent = x.message; } b.disabled = false; };
    d.onclick = async e => {
      const b = e.target.closest('[data-a],[data-k]'); if (!b) return; const a = b.dataset.a;
      if (b.dataset.k) { if (b.dataset.k === 'all') mode = 'all'; else { mode = 'one'; k = +b.dataset.k; } ls('vzmode', mode); draw(); }
      else if (a === 'close') d.close();
      else if (a === 'in' || a === 'out') { z = Math.max(1, Math.min(4, +(a === 'in' ? z * 1.3 : z / 1.3).toFixed(2))); zoom(); }
      else if (a === 'print') print(v);
      else if (a === 'bad') { form.hidden = !form.hidden; if (!form.hidden) form.querySelector('textarea').focus(); }
    };
    draw(); show(d); d.focus(); d.querySelector('.vzbody').scrollTop = 0;
  }
  async function print(v) {   // one visual with all its views on paper, always in the light colours
    const p = document.createElement('div'); p.id = 'vzprint'; p.innerHTML = `<h1>${esc(L(v.title))}</h1><p>${esc(place(v.at))}</p>${L(v.text) ? `<p>${esc(L(v.text))}</p>` : ''}<div class="vzviews">${v.views.map(w => view(w, v)).join('')}</div><p class="vzcr">${credit(v)} · ${T('Torah World', 'עולם התורה')}</p>`;
    document.body.append(p); await Promise.all([...p.querySelectorAll('[data-svg]')].map(e => svg(e, e.dataset.svg)));
    const E = document.documentElement, th = E.dataset.theme; E.dataset.theme = 'light'; E.classList.add('vzprinting');
    const back = () => { E.classList.remove('vzprinting'); if (th) E.dataset.theme = th; else delete E.dataset.theme; p.remove(); };
    addEventListener('afterprint', back, { once: true }); window.print();
  }
  return { load, mark, side, open, list };
})();
