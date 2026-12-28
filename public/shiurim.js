/* Shiurim section: shiurim added by users who attest they have the right to share them (own / permission / open license).
   Audio is only linked (never copied). Transcripts are pasted by the author or made with AI (Whisper) on request, and are searchable. */
// One place for everything that stands above the page: a single item stands alone; from the second on they share one closed box. Visuals first, then recordings, then booklets.
window.abovePage = function (box, html) {
  const he = document.documentElement.lang === 'he', t = document.createElement('template'); t.innerHTML = html.trim(); const el = t.content.firstElementChild;
  let g = box.querySelector('#abovep'); const first = box.querySelector(':scope > details.abv');
  if (!g && !first) { el.classList.add('abv'); box.prepend(el); return; }
  if (!g) { g = document.createElement('details'); g.id = 'abovep'; g.className = 'card'; g.style.cssText = 'font-size:14px;padding:8px 14px;margin-bottom:10px'; g.innerHTML = '<summary></summary>'; g.open = first.open; box.prepend(g); g.append(first); }
  el.classList.add('abv'); const rank = e => { const s = e.querySelector('summary').textContent; return s.startsWith('🖼') ? 0 : s.startsWith('📄') ? 2 : 1; }, items = () => [...g.children].filter(e => e.classList.contains('abv'));
  const at = items().find(e => rank(e) > rank(el)); if (at) at.before(el); else g.append(el);
  const L = items(), n = k => L.filter(e => rank(e) === k), a = n(1).length, b = n(2).length, v = n(0).map(e => e.querySelectorAll('.vzrow').length)[0] || 0; L.forEach((e, i) => { e.style.margin = i ? '8px 0 0' : '10px 0 0'; });
  g.querySelector('summary').textContent = [v ? `🖼 ${he ? 'המחשות' : 'Visuals'} (${v})` : '', a ? `🎧 ${he ? 'שיעורים' : 'Shiurim'} (${a})` : '', b ? `📄 ${he ? 'עלונים' : 'Booklets'} (${b})` : ''].filter(Boolean).join(' · ');
};
(function () {
  const H = () => document.documentElement.lang === 'he';
  const T = (en, he) => H() ? he : en;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const LICL = { own: ['My own shiur', 'השיעור שלי'], permission: ['I have the speaker/publisher\'s permission', 'יש לי רשות מהמרצה/המו״ל'], 'cc-by': ['CC-BY', 'CC-BY'], 'cc-by-sa': ['CC-BY-SA', 'CC-BY-SA'], 'cc-by-nc': ['CC-BY-NC', 'CC-BY-NC'], 'public-domain': ['Public domain', 'נחלת הכלל'] };
  const lic = k => (LICL[k] || [k, k])[H() ? 1 : 0];
  const card = x => `<a class="card shcard" href="#/shiur/${x.id}"><b>${esc(x.title)}</b>${x.speaker ? ` <span class="mut">· ${esc(x.speaker)}</span>` : ''}<div class="mut" style="font-size:12px">${esc(lic(x.license))}${x.has_tr ? ' · ' + T('transcript', 'תמלול') : ''}${x.audio_url ? ' · 🎧' : ''}</div>${x.snip ? `<div class="snip">…${esc(x.snip)}…</div>` : ''}</a>`;
  // Daf shiurim by Rav Dovid Grossman zt"l (dafyomi.org): the recordings stay on archive.org, we only link to them, unchanged
  let DAFS = null;
  const dafs = () => DAFS || (DAFS = fetch('/daf-shiurim.json').then(r => r.json()).catch(() => { DAFS = null; return {}; }));
  const credit = () => `${T('From', 'מתוך')} <a href="https://dafyomi.org" target="_blank" rel="noopener">Dafyomi.org</a> · <a href="https://creativecommons.org/licenses/by-nc-nd/3.0/" target="_blank" rel="noopener">CC BY-NC-ND 3.0</a>`;
  window.dafShiurim = dafs;
  window.dafShiur = async function (work, sec) {
    if (typeof PROFILE !== 'undefined' && PROFILE.pageOut('shiurim')) return;   // versions without shiurim
    if (!/^bavli-/.test(work)) return; const x = (await dafs())[work], box = document.getElementById('rmain');
    if (!x || !box || (x.miss || []).includes(sec) || !location.hash.includes(work + '/' + sec) || document.getElementById('dafsh')) return;
    const m = /^(\d+)([ab])$/.exec(sec); if (!m) return;
    const url = `https://archive.org/download/${x.item}/${x.pre}_${m[1].padStart(3, '0')}${m[2]}.MP3`;
    window.abovePage(box, `<details class="card" id="dafsh" style="font-size:14px;padding:8px 14px;margin-bottom:10px"><summary>🎧 ${T('Shiur on this page (English)', 'שיעור על העמוד (באנגלית)')}: ${T('Rav Dovid Grossman zt"l', 'הרב דוד גרוסמן זצ״ל')}</summary><audio controls preload="none" src="${url}" style="width:100%;margin-top:8px"></audio><div class="mut" style="font-size:12px">${credit()} · <a href="#/shiurim-download/${work}">${T('Download many at once', 'הורדת הרבה בבת אחת')}</a></div></details>`);
  };
  // Hebrew shiurim of Rav Boaz Shalom (taamu.co.il), tied to the perek or daf. Free spreading is permitted: unchanged, no payment, source named, direct link (https://taamu.co.il/?p=146923)
  let SER = null; const ONE = {};
  const series = () => SER || (SER = fetch('/series-index.json').then(r => r.json()).catch(() => { SER = null; return {}; }));
  const oneSer = k => ONE[k] || (ONE[k] = fetch(`/series/${k}.json`).then(r => r.json()).then(x => { if (x.dirs) for (const i of x.all) i[1] = x.dirs[i[3] || 0] + '/' + i[1]; return x; }).catch(() => { delete ONE[k]; return null; }));
  window.seriesShiurim = series; const SB = 'https://upload.taamu.co.il/';
  const serCredit = () => `${T('From the site', 'מתוך האתר')} <a href="https://taamu.co.il/" target="_blank" rel="noopener">${T('Taamu Uru', 'טעמו וראו')}</a>${T(', free of charge, unchanged', ', בחינם וללא שינוי')}`;
  const serRow = (i, base = SB) => `<div style="margin-top:8px" dir="auto"><div style="font-size:13px">${esc(i[0])} · <a href="${base + esc(encodeURI(i[1]))}" target="_blank" rel="noopener noreferrer">${T('open', 'פתיחה')}</a></div><audio controls preload="none" src="${base + esc(encodeURI(i[1]))}" style="width:100%"></audio></div>`;
  const KL = 'https://archive.org/details/pirkei-drabbi-eliezer';
  const klCredit = () => `${T('Rabbi Reuven Chaim Klein', 'הרב ראובן חיים קליין')}. <a href="${KL}" target="_blank" rel="noopener">${T('Source: archive.org', 'מקור: archive.org')}</a> · <a href="https://creativecommons.org/licenses/by-nc-nd/4.0/" target="_blank" rel="license noopener">CC BY-NC-ND 4.0</a>`;
  const pick = L => L.map((i, n) => `<div dir="auto" style="padding:4px 0"><a href="#" data-n="${n}">▶ ${esc(i[0])}</a></div>`).join('');
  const play = (l, L, base) => { l.onclick = e => { const a = e.target.closest('[data-n]'); if (!a) return; e.preventDefault(); const h = document.createElement('div'); h.innerHTML = serRow(L[+a.dataset.n], base); a.replaceWith(h); h.querySelector('audio').play().catch(() => { }); }; };
  window.seriesShiur = async function (work, sec) {
    if (typeof PROFILE !== 'undefined' && PROFILE.pageOut('shiurim')) return;   // versions without shiurim
    if (!(await series())[work]) return; const x = await oneSer(work), box = document.getElementById('rmain');
    if (!x || !box || !location.hash.includes(work + '/' + sec) || document.getElementById('sersh')) return;
    const kl = (await series())[work][3] === 'klein', base = x.base || SB, lang = kl ? T('English', 'באנגלית') : T('Hebrew', 'בעברית'), nsec = parseInt(sec), here = x.all.filter(i => Array.isArray(i[2]) ? i[2][0] <= nsec && nsec <= i[2][1] : i[2] && i[2] === nsec), byPlace = x.all.some(i => i[2]);
    window.abovePage(box, `<details class="card" id="sersh" style="font-size:14px;padding:8px 14px;margin-bottom:10px"><summary>🎧 ${here.length ? (/^bavli-/.test(work) ? T(`Shiur on this daf (${lang})`, `שיעור על הדף (${lang})`) : /^halakhah-/.test(work) ? T(`Shiur on this siman (${lang})`, `שיעור על הסימן (${lang})`) : T(`Shiur on this perek (${lang})`, `שיעור על הפרק (${lang})`)) : T(`Shiurim on this sefer (${lang})`, `שיעורים על הספר (${lang})`)}: ${kl ? T('Rabbi Reuven Chaim Klein', 'הרב ראובן חיים קליין') : T('Rav Boaz Shalom', 'הרב בועז שלום')}</summary>${here.length > 4 ? `<div id="serhere" style="max-height:300px;overflow:auto">${pick(here)}</div>` : here.map(i => serRow(i, base)).join('')}
      <details id="serall" style="margin-top:8px"${byPlace ? '' : ' open'}><summary>${T('All recordings on this sefer', 'כל השיעורים על הספר')} (${x.all.length})</summary><div id="serlist" style="max-height:380px;overflow:auto"></div></details><div class="mut" style="font-size:12px;margin-top:6px">${kl ? klCredit() : serCredit()}</div></details>`);
    const fill = () => { const l = document.getElementById('serlist'); if (!l || l.dataset.ok) return; l.dataset.ok = 1; l.innerHTML = pick(x.all); play(l, x.all, base); };
    const hl = document.getElementById('serhere'); if (hl) play(hl, here, base);
    document.getElementById('sersh').addEventListener('toggle', fill, { once: true });
  };
  async function serList() {
    const d = await series(), el = document.getElementById('shser'); if (!el) return; const ks = Object.keys(d).filter(k => !d[k][3]); if (!ks.length) return;
    const G = [['bavli-', 'גמרא', 'Gemara'], ['tanakh-', 'תנ״ך', 'Tanakh'], ['mishnah-', 'משנה', 'Mishnah'], ['halakhah-', 'הלכה', 'Halacha'], ['musar-', 'מוסר', 'Mussar'], ['jewishthought-', 'מחשבה', 'Machshavah']];
    const n = ks.reduce((a, k) => a + d[k][1], 0), m = ks.filter(k => !k.startsWith('other-')).length, oth = ks.filter(k => k.startsWith('other-'));
    el.innerHTML = `<div class="card"><h3 style="margin:0 0 4px">🎧 ${T('Hebrew shiurim beside the sefer: Rav Boaz Shalom', 'שיעורים בעברית לצד הספר: הרב בועז שלום')}</h3><p class="mut" style="margin:0 0 8px">${T(`${n} recordings, on ${m} seforim. Choose a sefer: the shiur stands above the perek, daf or siman.`, `${n} שיעורים, על ${m} ספרים. בחרו ספר: השיעור נמצא מעל הפרק, הדף או הסימן.`)} ${serCredit()}</p>
      ${G.map(g => { const w = ks.filter(k => k.startsWith(g[0])); return w.length ? `<div style="margin-top:6px"><b>${T(g[2], g[1])}</b><div class="row" style="flex-wrap:wrap">${w.map(k => `<a class="btnlink ghost" style="padding:4px 10px" href="#/read/${k}/${d[k][2]}">${esc(d[k][0].replace('משנה ', ''))}</a>`).join('')}</div></div>` : ''; }).join('')}
      ${oth.length ? `<div style="margin-top:8px"><b>${T('Yamim tovim and other subjects', 'מועדים ונושאים נוספים')}</b>${oth.map(k => `<details data-k="${k}"><summary>${esc(d[k][0])} (${d[k][1]})</summary><div style="max-height:320px;overflow:auto"></div></details>`).join('')}</div>` : ''}</div>${Object.keys(d).filter(k => d[k][3] === 'klein').map(k => `<div class="card"><h3 style="margin:0 0 4px">🎧 ${T('Pirkei DeRabbi Eliezer, all 54 perakim (English)', 'פרקי דרבי אליעזר, כל נ״ד הפרקים (באנגלית)')}</h3><p class="mut" style="margin:0 0 8px">${T(`${d[k][1]} recordings. The shiur stands above every perek.`, `${d[k][1]} שיעורים. השיעור נמצא מעל כל פרק.`)} ${klCredit()}</p><a class="btnlink ghost" style="padding:4px 10px" href="#/read/${k}/1">${T('Open the sefer', 'לספר')}</a></div>`).join('')}`;
    el.querySelectorAll('details[data-k]').forEach(x => x.addEventListener('toggle', async () => { const l = x.querySelector('div'), s = await oneSer(x.dataset.k); if (s && !l.innerHTML) { l.innerHTML = pick(s.all); play(l, s.all); } }));
  }
  async function dafList() {
    const d = await dafs(), el = document.getElementById('shdaf'); if (!el) return; const ks = Object.keys(d); if (!ks.length) return;
    el.innerHTML = `<div class="card"><h3 style="margin:0 0 4px">🎧 ${T('Gemara shiurim, page by page: Rav Dovid Grossman zt"l', 'שיעורי גמרא על כל עמוד: הרב דוד גרוסמן זצ״ל')}</h3>
      <p class="mut" style="margin:0 0 8px">${T(`In English, on ${ks.length} masechtos. Choose a masechta: the shiur stands above every page.`, `באנגלית, על ${ks.length} מסכתות. בחרו מסכת: השיעור נמצא מעל כל עמוד.`)} ${credit()}</p>
      <div class="row" style="flex-wrap:wrap">${ks.map(k => { const w = d[k]; return `<a class="btnlink ghost" style="padding:4px 10px" href="#/read/${k}/${w.first}">${esc(w.he)}</a>`; }).join('')}</div>
      <p style="margin:10px 0 0"><a class="btnlink" href="#/shiurim-download">⬇ ${T('Download many shiurim at once', 'הורדת הרבה שיעורים בבת אחת')}</a></p></div>`;
  }
  window.shiurimPage = async function (q) {
    const app = document.getElementById('app'); q = q || '';
    app.innerHTML = `<div class="card"><h2 style="margin:0 0 4px">${T('Shiurim', 'שיעורים')}</h2>
      <p class="mut" style="margin:0 0 10px">${T('Shiurim shared by people who have the right to share them. We link to the audio and never copy it. Transcripts are searchable. Looking for big sites like YUTorah, OU or AllDaf? See', 'שיעורים ששותפו על ידי מי שיש לו רשות לשתף אותם. אנחנו מקשרים לשמע ולא מעתיקים אותו. התמלולים ניתנים לחיפוש. מחפשים אתרים גדולים כמו יוטורה, OU או אול דף? ראו')} <a href="#/links/shiurim">${T('Torah sites & links', 'קישורים לאתרי תורה')}</a>.</p>
      <div class="row"><input id="shq" placeholder="${T('Search shiurim and transcripts…', 'חיפוש בשיעורים ובתמלולים…')}" value="${esc(q)}" aria-label="${T('Search shiurim', 'חיפוש שיעורים')}"><button id="shs">${T('Search', 'חיפוש')}</button><button class="ghost" id="shadd">+ ${T('Add a shiur', 'הוספת שיעור')}</button></div></div><div id="shser"></div><div id="shdaf"></div><div id="shl">…</div>`; serList(); dafList();
    const run = async () => { const v = document.getElementById('shq').value.trim(); try { const r = await (await fetch('/api/shiurim' + (v ? '?q=' + encodeURIComponent(v) : ''))).json(); if (!document.getElementById('shl')) return; document.getElementById('shl').innerHTML = (r.items || []).map(card).join('') || `<p class="mut">${v ? T('Nothing found among the shiurim added by learners.', 'לא נמצא דבר בשיעורים שהוסיפו לומדים.') : T('No shiurim added by learners yet. Be the first!', 'עוד אין שיעורים שהוסיפו לומדים. היו הראשונים!')}</p>`; } catch (e) { const l = document.getElementById('shl'); if (l) l.textContent = e.message; } };
    document.getElementById('shs').onclick = run; document.getElementById('shq').onkeydown = e => { if (e.key === 'Enter') run(); };
    document.getElementById('shadd').onclick = () => window.shiurAddModal(); run();
  };
  window.shiurAddModal = async function () {
    if (!(await window.needLogin())) return;
    const d = window.modal(`<h3>${T('Add a shiur', 'הוספת שיעור')}</h3>
      <input id="sh-t" placeholder="${T('Title', 'כותרת')}" maxlength="200" style="width:100%" aria-label="${T('Title', 'כותרת')}">
      <input id="sh-s" placeholder="${T('Speaker', 'מרצה')}" maxlength="120" style="width:100%;margin-top:6px" aria-label="${T('Speaker', 'מרצה')}">
      <input id="sh-o" placeholder="${T('Topic (e.g. Berakhot 2a, Parshat Noach)', 'נושא (למשל ברכות ב, פרשת נח)')}" maxlength="120" style="width:100%;margin-top:6px" aria-label="${T('Topic', 'נושא')}">
      <input id="sh-a" placeholder="${T('Link to the audio file (https://… .mp3)', 'קישור לקובץ השמע (https://… .mp3)')}" style="width:100%;margin-top:6px;direction:ltr" aria-label="${T('Audio link', 'קישור לשמע')}">
      <textarea id="sh-x" rows="4" placeholder="${T('Transcript (optional - you can also make an AI transcript later)', 'תמלול (לא חובה - אפשר גם ליצור תמלול בבינה מלאכותית אחר כך)')}" style="width:100%;margin-top:6px" aria-label="${T('Transcript', 'תמלול')}"></textarea>
      <label style="display:block;margin-top:6px">${T('License / right to share', 'רישיון / זכות לשתף')} <select id="sh-l">${Object.keys(LICL).map(k => `<option value="${k}">${esc(lic(k))}</option>`).join('')}</select></label>
      <label style="display:block;margin-top:6px"><input type="checkbox" id="sh-r"> ${T('I confirm I have the right to share this shiur (it is mine, I have permission, or it is openly licensed). I understand it may be removed if reported.', 'אני מאשר/ת שיש לי זכות לשתף את השיעור (הוא שלי, יש לי רשות, או שהוא ברישיון פתוח). אני מבין/ה שהוא עלול להימחק אם ידווחו עליו.')}</label>
      <div class="row" style="margin-top:10px"><button class="ghost" id="sh-c">${T('Cancel', 'ביטול')}</button><button id="sh-g">${T('Add', 'הוספה')}</button></div>`);
    d.querySelector('#sh-c').onclick = window.closeModal;
    d.querySelector('#sh-g').onclick = async () => { const g = d.querySelector('#sh-g'); g.disabled = true; const v = i => d.querySelector(i).value;
      try { const r = await window.api('/shiurim', { body: { title: v('#sh-t'), speaker: v('#sh-s'), topic: v('#sh-o'), audio_url: v('#sh-a'), transcript: v('#sh-x'), license: v('#sh-l'), rights: d.querySelector('#sh-r').checked } }); window.closeModal(); location.hash = '#/shiur/' + r.id; }
      catch (e) { window.toast(e.message); g.disabled = false; } };
  };
  const fmt = s => { s = Math.floor(s); const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60); return (h ? h + ':' : '') + String(m).padStart(h ? 2 : 1, '0') + ':' + String(s % 60).padStart(2, '0'); };
  window.shiurPage = async function (id) {
    const app = document.getElementById('app'); app.innerHTML = '…';
    try {
      const r = await window.api('/shiurim/' + id), mine = window.ME && window.ME.name === r.by;
      app.innerHTML = `<div class="card"><p><a href="#/shiurim">← ${T('All shiurim', 'כל השיעורים')}</a></p><h2 style="margin:0">${esc(r.title)}</h2>
        <p class="mut">${esc(r.speaker || '')}${r.topic ? ' · ' + esc(r.topic) : ''} · ${esc(lic(r.license))} · ${T('added by', 'נוסף על ידי')} ${esc(r.by)}</p>
        ${r.audio_url ? `<audio controls preload="none" src="${esc(r.audio_url)}" style="width:100%"></audio>` : ''}
        <div class="row" style="margin-top:8px">${mine && r.audio_url && !r.transcript ? `<button id="shtr">${T('Make an AI transcript (beta)', 'יצירת תמלול בבינה מלאכותית (בטא)')}</button>` : ''}<button class="ghost" id="shrep">${T('Report', 'דיווח')}</button></div>
        ${r.tags ? `<p class="mut">${T('Topics', 'נושאים')}: ${r.tags.split(',').map(x => `<a href="#/shiurim/${encodeURIComponent(x)}">${esc(x)}</a>`).join(' · ')}</p>` : ''}
        ${r.segs ? `<div class="row"><input id="shf" placeholder="${T('Find where in the shiur…', 'חיפוש מיקום בשיעור…')}" style="flex:1"><button id="shfb">${T('Find', 'חיפוש')}</button></div><div id="shfr"></div>` : ''}
        <h3>${T('Transcript', 'תמלול')}</h3>${r.segs ? `<div class="he" id="shseg" style="line-height:1.9">${JSON.parse(r.segs).map(x => `<div><a href="#" data-t="${x[0]}" class="mut" style="font-size:12px">${fmt(x[0])}</a> ${esc(x[1])}</div>`).join('')}</div>` : r.transcript ? `${r.tr_by && /AI/.test(r.tr_by) ? `<p class="mut">${T('AI-generated, may contain errors.', 'נוצר בבינה מלאכותית, ייתכנו טעויות.')}</p>` : ''}<div class="he" style="white-space:pre-wrap;line-height:1.8">${esc(r.transcript)}</div>` : `<p class="mut">${T('No transcript yet.', 'אין עדיין תמלול.')}</p>`}</div>`;
      const seek = s => { const a = app.querySelector('audio'); if (a) { a.currentTime = s; a.play().catch(() => { }); } };
      app.querySelectorAll('[data-t]').forEach(l => l.onclick = e => { e.preventDefault(); seek(+l.dataset.t); });
      const fb = document.getElementById('shfb');
      if (fb) { const go = async () => { const q = document.getElementById('shf').value.trim(); const h = (await window.api('/shiurim/' + id + '/find?q=' + encodeURIComponent(q))).hits; document.getElementById('shfr').innerHTML = h.map(x => `<div><a href="#" data-t="${x.t}">▶ ${fmt(x.t)}</a> ${esc(x.text)}</div>`).join('') || `<p class="mut">${T('Not found', 'לא נמצא')}</p>`; document.querySelectorAll('#shfr [data-t]').forEach(l => l.onclick = e => { e.preventDefault(); seek(+l.dataset.t); }); }; fb.onclick = go; document.getElementById('shf').onkeydown = e => { if (e.key === 'Enter') go(); }; }
      const t = document.getElementById('shtr');
      if (t) t.onclick = async () => { t.disabled = true; t.textContent = T('Transcribing… this can take a minute', 'מתמלל… זה עלול לקחת דקה'); try { await window.api('/shiurim/' + id + '/transcribe', { body: {} }); window.shiurPage(id); } catch (e) { window.toast(e.message); t.disabled = false; t.textContent = T('Make an AI transcript (beta)', 'יצירת תמלול בבינה מלאכותית (בטא)'); } };
      document.getElementById('shrep').onclick = async () => { if (!(await window.needLogin())) return; try { await window.api('/shiurim/' + id + '/report', { body: {} }); window.toast(T('Thanks - reported', 'תודה - דווח')); } catch (e) { window.toast(e.message); } };
    } catch (e) { app.innerHTML = `<p class="err">${esc(e.message)}</p>`; }
  };
  window.shiurimInSearch = async function (q, app) {
    try { const r = await (await fetch('/api/shiurim?q=' + encodeURIComponent(q))).json(); if (!(r.items || []).length) return;
      app.insertAdjacentHTML('beforeend', `<h2 style="font-size:20px">${T('Shiurim', 'שיעורים')} (${r.items.length})</h2>` + r.items.map(card).join('')); } catch (e) { }
  };
})();
