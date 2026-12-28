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
    return (d[sec] || []).map(v => v.same ? all[v.same] && { ...all[v.same], here: v.at, label: v.label } : v).filter(v => v && (v.checked === true || drafts)).map(v => ({ ...v, work, seg: seg(v.here || v.at) }));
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
  const row = (v, i) => `<button type="button" class="vzrow" data-vz="${i}"><span class="vzic">${ICON}</span><span><b>${esc(L(v.title))}</b><small>${esc(where(v))}${v.views.length > 1 ? ' · ' + T(`${v.views.length} views`, `${v.views.length} תצוגות`) : ''}${v.status ? ' · ' + esc(L(v.status)) : ''}${v.checked === true ? '' : ' · <span class="vzdraft">' + T('NOT CHECKED', 'לא נבדק') + '</span>'}</small></span></button>`;
  const pick = e => { const b = e.target.closest('[data-vz]'); if (!b) return; e.stopPropagation(); e.preventDefault(); open(cur.items[+b.dataset.vz]); };
  const GEM = n => typeof gem === 'function' ? gem(n) : n;
  function place(at) { const m = /^(\w+):(\d+)(?:-(\d+))?$/.exec(at || ''); if (!m) return at || ''; const daf = /^(\d+)([ab])$/.exec(m[1]); if (!he()) return daf ? m[1] : at; return daf ? GEM(+daf[1]) + (daf[2] === 'a' ? ' ע״א' : ' ע״ב') : `${GEM(+m[1])}, ${GEM(+m[2])}${m[3] ? '–' + GEM(+m[3]) : ''}`; }
  // "label": { he, en } stands in place of "at" where the key of the section is not the number of the siman (Mishnah Berurah)
  const where = v => L(v.label) || place(v.here || v.at);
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
  // sources written only in English get their Hebrew names in the Hebrew interface; the names of researchers' books stay as they are
  const HS = { Rashi: 'רש״י', Tosafot: 'תוספות', Bartenura: 'ברטנורא', Rambam: 'רמב״ם', Aruch: 'ערוך', Yachin: 'תפארת ישראל, יכין', 'Melechet Shlomo': 'מלאכת שלמה', 'Korban HaEidah': 'קרבן העדה', 'Pnei Moshe': 'פני משה', 'Yerushalmi Shabbat': 'ירושלמי שבת', 'Hilchot Shabbat': 'הלכות שבת', 'commentary on Mishnah Shabbat': 'פירוש המשנה, שבת', 'Orach Chayim': 'אורח חיים', Shabbat: 'שבת', 's.v.': 'ערך', addition: 'תוספת', introduction: 'מבוא' }, HK = Object.keys(HS).sort((a, b) => b.length - a.length);
  const S1 = x => { if (typeof x !== 'string') return L(x); if (!he() || !HK.some(k => x.startsWith(k)) || /Dictionary|Archäologie|Elbaum/.test(x)) return x; for (const k of HK) x = x.split(k).join(HS[k]); return x.replace(/(\d+)([ab])\b/g, (_, n, a) => GEM(+n) + (a === 'a' ? ' ע״א' : ' ע״ב')).replace(/(\d+):(\d+)/g, (_, a, b) => `${GEM(+a)}, ${GEM(+b)}`); };
  // ---- drawing one view
  const src = s => s ? `<div class="vzsrc">${esc(S1(s))}</div>` : '';
  const chip = s => s ? `<span class="vzst${/^(certain)$/.test(s.en) ? ' ok' : /^(disputed)$/.test(s.en) ? ' no' : ''}">${T('Identification', 'הזיהוי')}: ${esc(L(s))}</span>` : '';
  const LIC = { 'CC BY-SA 2.0': 'by-sa/2.0', 'CC BY-SA 3.0': 'by-sa/3.0', 'CC BY-SA 4.0': 'by-sa/4.0', 'CC BY 2.0': 'by/2.0', 'CC BY 3.0': 'by/3.0', 'CC BY 4.0': 'by/4.0' };
  const MADE = m => m === 'photo' ? T('Photo', 'צילום') : m === 'old-drawing' ? T('Old drawing', 'ציור ישן') : m === 'ai-drawing' ? T('Drawing made with AI', 'ציור שנעשה בעזרת בינה מלאכותית') : '';
  const cred = (c, m) => { c = c || {}; const lic = LIC[c.license] ? `<a href="https://creativecommons.org/licenses/${LIC[c.license]}/" target="_blank" rel="license noopener">${esc(c.license)}</a>` : c.license === 'CC0' ? 'CC0' : c.license === 'Public domain' ? T('public domain', 'נחלת הכלל') : esc(c.license); return [`${MADE(m)}${c.author ? (MADE(m) ? ': ' : '') + `<bdi>${esc(c.author)}</bdi>` : ''}`, okUrl(c.url) && `<a href="${esc(c.url)}" target="_blank" rel="noopener">${T('source', 'מקור')}</a>`, lic, c.url && m !== 'ai-drawing' && T('reduced in size', 'הוקטן')].filter(Boolean).join(' · '); };
  // photos lie in the store of pictures (R2, scripts/visuals/upload_photos.py); a drawing comes with the site itself; file may be { he, en }
  const pic = (x, alt, f = L(x.file)) => !okFile(f) ? '' : `<figure class="vzf">${/\.svg$/.test(f) ? `<div class="vzp" data-svg="${esc(f)}" role="img" aria-label="${esc(alt)}"></div>` : `<div class="vzp"><img src="${esc(f)}" alt="${esc(L(x.caption) || alt)}" loading="lazy"></div>`}${L(x.caption) || x.credit ? `<figcaption>${L(x.caption) ? `<b>${esc(L(x.caption))}</b> ` : ''}${x.credit ? `<small>${cred(x.credit, x.made)}</small>` : ''}</figcaption>` : ''}</figure>`;
  const bq = (q, s, who) => (who && s && S1(s).startsWith(who.replace('"', '״')) && (who = ''), q) ? `<blockquote dir="${dir(q)}" lang="${HEB.test(q) ? 'he' : 'en'}">${esc(q)}${who || s ? `<cite dir="${dir([who, s && S1(s)].join(' '))}">${esc([who, s && S1(s)].filter(Boolean).join(' · '))}</cite>` : ''}</blockquote>` : '';
  // an item-level table: { he: { title, sub, head, rows }, en: … }; a row that is only a string is a heading
  function itable(t) { t = t && (he() ? t.he || t.en : t.en || t.he); if (!t) return ''; return `<section class="vzv"><h3>${esc(t.title)}</h3>${t.sub ? `<div class="vzsrc">${esc(t.sub)}</div>` : ''}<div class="vztw"><table class="vzt"><thead><tr>${t.head.map(c => `<th scope="col">${esc(c)}</th>`).join('')}</tr></thead><tbody>${t.rows.map(r => typeof r === 'string' ? `<tr><th colspan="${t.head.length}" class="vzhd" scope="colgroup">${esc(r)}</th></tr>` : `<tr>${r.map((c, i) => i ? `<td data-l="${esc(t.head[i])}">${esc(c)}</td>` : `<th scope="row">${esc(c)}</th>`).join('')}</tr>`).join('')}</tbody></table></div></section>`; }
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
      const th = !!d.querySelector('style'); d.querySelectorAll('script,foreignObject,style').forEach(x => x.remove()); if (th) d.classList.add('th'); el.replaceChildren(document.importNode(d, true));   // our own files; those with a style of their own (vlib.py) take the colours of the page, the others keep theirs
    } catch { delete SVGS[f]; el.innerHTML = `<p class="mut">${T('The picture could not be loaded.', 'התמונה לא נטענה.')}</p>`; }
  }
  const view = (w, v) => `<section class="vzv">${L(w.who) ? `<h3>${esc(L(w.who))}</h3>` : ''}${src(w.source)}${chip(w.status)}${v.table ? '' : pic(w, L(w.alt) || L(v.title))}${w.bars ? bars(w.bars) : ''}${w.table ? table(w.table) : ''}${L(w.text) && !v.table ? `<p class="vzx" dir="${dir(L(w.text))}">${esc(L(w.text))}</p>` : ''}${(w.quotes || (w.quote ? [{ q: w.quote }] : [])).map(q => bq(q.q, q.src)).join('')}${v.table ? '' : (w.more || []).map(m => pic(m, L(v.title))).join('')}${(w.also || []).length ? `<details class="vzalso"${w.also.length < 3 ? ' open' : ''}><summary>${T('More sources', 'מקורות נוספים')} (${w.also.length})</summary>${w.also.map(a => bq(a.quote, a.source, L(a.who)) || `<p><b>${esc(L(a.who))}</b> ${src(a.source)}</p>`).join('')}</details>` : ''}</section>`;
  const watch = el => el.querySelectorAll('.vzp img').forEach(i => { i.onerror = () => i.replaceWith(Object.assign(document.createElement('p'), { className: 'mut', textContent: T('The picture could not be loaded.', 'התמונה לא נטענה.') })); });
  const credit = v => { if (v.views.some(w => w.credit)) return T('The credit stands under each picture.', 'הקרדיט רשום מתחת לכל תמונה.'); const c = v.credit || {}, a = [c.author && esc(c.author), okUrl(c.url) && `<a href="${esc(c.url)}" target="_blank" rel="noopener">${T('source', 'מקור')}</a>`, c.license && esc(c.license)].filter(Boolean).join(' · ');
    return `${v.made === 'ai-drawing' ? T('Drawing made with AI, from the sources named here.', 'ציור שנעשה בעזרת בינה מלאכותית, לפי המקורות הרשומים כאן.') : v.made === 'photo' ? T('Photo', 'צילום') : v.made === 'old-drawing' ? T('Old drawing', 'ציור ישן') : T('Chart made with AI, from the sources named here.', 'טבלה שנעשתה בעזרת בינה מלאכותית, לפי המקורות הרשומים כאן.')}${a ? ' ' + a : ''}`; };
  const ls = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch { return null; } };
  const VOTES = {}, votes = w => VOTES[w] || (VOTES[w] = getJ('/api/visual-votes?work=' + w).then(j => { if (!j || !j.counts) { delete VOTES[w]; return null; } return j.counts; }));
  async function vote(v, on) {   // a random number of this browser; the server keeps only a hash of it with the visual
    let me = ls('vzme'); if (!me) { me = [...crypto.getRandomValues(new Uint8Array(16))].map(x => x.toString(16).padStart(2, '0')).join(''); ls('vzme', me); }
    const r = await fetch('/api/visual-vote', { method: 'POST', headers: { 'content-type': 'application/json' }, credentials: 'same-origin', body: JSON.stringify({ work: v.work, visual: v.id, voter: me, on }) }), j = await r.json().catch(() => ({})); if (!r.ok) throw new Error(j.error || r.statusText);
    const c = await votes(v.work); if (c) c[v.id] = j.count; return j.count;
  }
  function dlg() { let d = document.getElementById('vzdlg'); if (d) return d; d = document.createElement('dialog'); d.id = 'vzdlg'; d.setAttribute('aria-labelledby', 'vztitle'); d.tabIndex = -1; document.body.append(d); d.addEventListener('click', e => { if (e.target === d) d.close(); }); d.addEventListener('close', () => { d.innerHTML = ''; }); return d; }
  function show(d) { if (d.open) return; if (d.showModal) d.showModal(); else d.setAttribute('open', ''); }
  function choose(a) { const d = dlg(); d.innerHTML = `<div class="vzhead"><h2 id="vztitle">${T('Visuals', 'המחשות')}</h2><button type="button" class="ghost icon sm" data-a="close" aria-label="${T('Close', 'סגירה')}">✕</button></div><div class="vzbody">${a.map(i => row(cur.items[i], i)).join('')}</div>`; d.onclick = e => { if (e.target.closest('[data-a=close]')) d.close(); else pick(e); }; show(d); }
  function open(v) {
    if (!v) return; const d = dlg(), n = v.views.length; let mode = ls('vzmode') || (innerWidth >= 900 && n === 2 ? 'all' : 'one'), k = 0, z = 1;
    d.innerHTML = `<div class="vzhead"><h2 id="vztitle">${esc(L(v.title))}</h2><span class="vztools"><button type="button" class="ghost icon sm" data-a="out" aria-label="${T('Smaller', 'הקטנה')}">−</button><button type="button" class="ghost icon sm" data-a="in" aria-label="${T('Larger', 'הגדלה')}">+</button><button type="button" class="ghost sm" data-a="print">${T('Print', 'הדפסה')}</button><button type="button" class="ghost icon sm" data-a="close" aria-label="${T('Close', 'סגירה')}">✕</button></span></div>
      <div class="vzbody"><p class="mut vzplace">${esc(L(v.label) || place(v.at))}${v.checked === true ? '' : ` · <b class="vzdraft">${T('NOT CHECKED', 'לא נבדק')}</b>`} ${chip(v.status)}</p>${L(v.text) ? `<p dir="${dir(L(v.text))}">${esc(L(v.text))}</p>` : ''}
      ${n > 1 ? `<div class="vztabs" role="group" aria-label="${T('Views', 'דעות')}">${v.views.map((w, i) => `<button type="button" class="ghost sm" data-k="${i}">${esc(L(w.tab) || L(w.who))}</button>`).join('')}<button type="button" class="ghost sm" data-k="all">${T('All, side by side', 'הכול זה לצד זה')}</button></div>` : ''}
      <div class="vzviews"></div><p class="mut vzcr">${credit(v)}</p>
      <div class="vzfb"><button type="button" class="ghost sm" data-a="good" hidden>👍 ${T('Helped me', 'עזר לי')}<span class="vzn"></span></button><button type="button" class="ghost sm" data-a="bad">✎ ${T('Found a mistake', 'מצאתי טעות')}</button><span role="status" class="mut"></span><form hidden><textarea rows="3" maxlength="3000" required minlength="5" aria-label="${T('What is wrong?', 'מה הטעות?')}" placeholder="${T('What is wrong? If you can, name the source.', 'מה הטעות? אם אפשר, כתבו את המקור.')}"></textarea><button class="sm">${T('Send', 'שליחה')}</button></form></div></div>`;
    const V = d.querySelector('.vzviews'), st = d.querySelector('[role=status]'), form = d.querySelector('form');
    const draw = () => { const all = mode === 'all' && n > 1; V.className = 'vzviews' + (all ? ' all' : ''); V.innerHTML = itable(v.table) + (all ? v.views : [v.views[k]]).map(w => view(w, v)).join(''); watch(V); V.querySelectorAll('[data-svg]').forEach(e => svg(e, e.dataset.svg)); d.querySelectorAll('[data-k]').forEach(b => { const on = all ? b.dataset.k === 'all' : +b.dataset.k === k && b.dataset.k !== 'all'; b.setAttribute('aria-pressed', on); b.classList.toggle('on', on); }); zoom(); };
    const zoom = () => { V.style.setProperty('--vz', z); };
    const send = async (kind, message) => { const r = await fetch('/api/feedback', { method: 'POST', headers: { 'content-type': 'application/json' }, credentials: 'same-origin', body: JSON.stringify({ kind, message, page: location.href }) }); if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || r.statusText); };
    const thanks = () => { st.textContent = T('Thank you!', 'תודה!'); };
    const good = d.querySelector('[data-a=good]'), tally = n => { good.querySelector('.vzn').textContent = n ? ` ${n}` : ''; good.setAttribute('aria-pressed', ls('vzok:' + v.id) === '1'); };
    votes(v.work).then(c => { if (c && good.isConnected) { good.hidden = false; tally(c[v.id] || 0); } });   // no votes on the server yet: no button
    form.onsubmit = async e => { e.preventDefault(); const t = form.querySelector('textarea'), b = form.querySelector('button'); b.disabled = true; try { await send('bug', `[visual ${v.id}] ${t.value.trim()}`); form.hidden = true; t.value = ''; thanks(); } catch (x) { st.textContent = x.message; } b.disabled = false; };
    d.onclick = async e => {
      const b = e.target.closest('[data-a],[data-k]'); if (!b) return; const a = b.dataset.a;
      if (b.dataset.k) { if (b.dataset.k === 'all') mode = 'all'; else { mode = 'one'; k = +b.dataset.k; } ls('vzmode', mode); draw(); }
      else if (a === 'close') d.close();
      else if (a === 'in' || a === 'out') { z = Math.max(1, Math.min(4, +(a === 'in' ? z * 1.3 : z / 1.3).toFixed(2))); zoom(); }
      else if (a === 'print') print(v);
      else if (a === 'bad') { form.hidden = !form.hidden; if (!form.hidden) form.querySelector('textarea').focus(); }
      else if (a === 'good') { b.disabled = true; const on = ls('vzok:' + v.id) !== '1'; try { const n = await vote(v, on); ls('vzok:' + v.id, on ? '1' : '0'); tally(n); st.textContent = on ? T('Thank you!', 'תודה!') : ''; } catch (x) { st.textContent = x.message; } b.disabled = false; }
    };
    draw(); show(d); d.focus(); d.querySelector('.vzbody').scrollTop = 0;
  }
  async function print(v) {   // one visual with all its views on paper, always in the light colours
    const p = document.createElement('div'); p.id = 'vzprint'; p.innerHTML = `<h1>${esc(L(v.title))}</h1><p>${esc(L(v.label) || place(v.at))}</p>${L(v.text) ? `<p>${esc(L(v.text))}</p>` : ''}<div class="vzviews">${itable(v.table)}${v.views.map(w => view(w, v)).join('')}</div><p class="vzcr">${credit(v)} · ${T('Torah World', 'עולם התורה')}</p>`;
    document.body.append(p); watch(p); p.querySelectorAll('details').forEach(x => { x.open = true; }); await Promise.all([...[...p.querySelectorAll('[data-svg]')].map(e => svg(e, e.dataset.svg)), ...[...p.querySelectorAll('img')].map(i => { i.loading = 'eager'; return i.decode().catch(() => { }); })]);
    const E = document.documentElement, th = E.dataset.theme; E.dataset.theme = 'light'; E.classList.add('vzprinting');
    const back = () => { E.classList.remove('vzprinting'); if (th) E.dataset.theme = th; else delete E.dataset.theme; p.remove(); };
    addEventListener('afterprint', back, { once: true }); window.print();
  }
  return { load, mark, side, open, list };
})();
