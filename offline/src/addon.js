/* Offline edition: small additions around the site's own page (loaded after app.js). */
(function () {
  const T = (e, h) => lang === 'he' ? h : e, INFO = window.TWBUILD || {};
  // ---- places written the way they are said: "ברכות ב ע"א", "שבת קכה:", "ברכות דף ב" (the site's own lookup handles the rest)
  const base = refLookup;
  refLookup = function (q) {
    const p = q.trim().replace(/[\u0591-\u05c7]/g, '').replace(/\s+/g, ' ').replace(/^(מסכת|גמרא) /, '');
    const m = p.match(/^(.+?) (?:דף )?([א-ת]["״']?[א-ת]?["״']?[א-ת]?['׳]?|\d{1,3})(?:\s*(ע["״']?[אב]|עמוד [אב]|[.:]))?$/);
    if (m) {
      const n = /^\d/.test(m[2]) ? +m[2] : ungem(m[2].replace(/["״'׳]/g, '')), side = m[3] && /ב$|:/.test(m[3]) ? 'b' : 'a', nrm = x => x.replace(/^(גמרא|משנה|מסכת) /, '').replace(/["״'׳]/g, '');
      const hit = n && Object.entries(WORKS).find(([, W]) => W.type === 'daf' && nrm(W.he) === nrm(m[1]) && W.secs.includes(n + side));
      if (hit && (m[3] || / דף /.test(p) || !base(q))) return { id: hit[0], sec: n + side, idx: '' };
    }
    return base(q);
  };
  // Targum Onkelos is listed under its edition's name in some books: use it for the default Chumash page there too
  TZ_DEFAULT.chumash.inner = ['Onkelos', 'Onkelos (Targum Onkelos, vocalized according to t)'];
  // The mefarshim of the Vilna page where they are not Rashi and Tosafot: Rashbam in Bava Batra (from 29a), Ran in Nedarim, the Mefaresh and Rosh in Tamid
  for (const [k, v] of Object.entries({ Ran: 'ר״ן', Mefaresh: 'המפרש', 'Commentary of the Rosh': 'פירוש הרא״ש' })) if (!HEWHO[k]) HEWHO[k] = v;
  HEWHO['Onkelos (Targum Onkelos, vocalized according to t)'] = 'אונקלוס';
  const VILNA = { 'bavli-bava-batra': [['Rashi', 'Rashbam'], ['Tosafot']], 'bavli-nedarim': [['Rashi'], ['Ran', 'Tosafot']], 'bavli-tamid': [['Mefaresh'], ['Commentary of the Rosh']] }, cfg0 = tzCfg;
  tzCfg = function () {
    const c = cfg0(), v = S && VILNA[S.work]; if (!v || c.custom) return c; const av = new Set(S.data.comments.map(x => x.who)), [inner, outer] = v.map(l => l.filter(w => av.has(w)));
    return inner.join() === c.inner.join() && outer.join() === c.outer.join() || !inner.length ? c : { inner, outer, custom: true };   // custom = the stored Rashi/Tosafot page sizes do not apply
  };
  // ---- daf yomi (cycle 14 began 5 January 2020; 2,711 days)
  const DY = 'berakhot 64,shabbat 157,eruvin 105,pesachim 121,shekalim 22,yoma 88,sukkah 56,beitzah 40,rosh-hashanah 35,taanit 31,megillah 32,moed-katan 29,chagigah 27,yevamot 122,ketubot 112,nedarim 91,nazir 66,sotah 49,gittin 90,kiddushin 82,bava-kamma 119,bava-metzia 119,bava-batra 176,sanhedrin 113,makkot 24,shevuot 49,avodah-zarah 76,horayot 14,zevachim 120,menachot 110,chullin 142,bekhorot 61,arakhin 34,temurah 34,keritot 28,meilah 37,niddah 73'.split(',').map(x => x.split(' '));
  function dafYomi(d = new Date()) {
    let n = Math.round((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - Date.UTC(2020, 0, 5)) / 864e5) % 2711; if (n < 0) n += 2711;
    for (const [m, last] of DY) { if (n < last - 1) { const daf = n + 2; if (m === 'meilah' && daf > 22) { const [w, he] = daf < 26 ? ['mishnah-kinnim', 'קינים'] : daf < 34 ? ['bavli-tamid', 'תמיד'] : ['mishnah-middot', 'מידות']; return { id: w, daf, he, href: WORKS[w] ? `#/read/${w}/${w === 'bavli-tamid' ? daf + 'a' : WORKS[w].secs[0]}` : null }; } const id = 'bavli-' + m; return { id, daf, he: WORKS[id] ? WORKS[id].he.replace(/^גמרא /, '') : m === 'shekalim' ? 'שקלים' : m, href: WORKS[id] && WORKS[id].secs.includes(daf + 'a') ? `#/read/${id}/${daf}a` : null }; } n -= last - 1; }
  }
  window.TWOFF.dafYomi = dafYomi; window.TWOFF.DY = DY;
  const hdate = () => { try { const p = Object.fromEntries(new Intl.DateTimeFormat('he-u-ca-hebrew', { day: 'numeric', month: 'long', year: 'numeric' }).formatToParts(new Date()).map(x => [x.type, x.value])); return `${gem(+p.day)} ${p.month} ${gem(+p.year % 1000)}`; } catch { return ''; } };
  // ---- the page: remove what needs the internet, add print / daf yomi / backup
  const GONE = 'a[href="#/chavrusa"],a[href="#/handwriting"],a[href="#/requests"],a[href="#/links"],[data-fb-btn]';
  function tidy() {
    document.querySelectorAll(GONE).forEach(e => { if (e.dataset.off) return; e.dataset.off = 1; const g = e.closest('.grid'); if (g && g.previousElementSibling && g.previousElementSibling.tagName === 'H2') { g.previousElementSibling.hidden = true; g.hidden = true; } e.style.display = 'none'; });
    const lo = document.getElementById('lo'); if (lo) lo.remove();
    const v = document.getElementById('viewmenu'); if (v && !document.getElementById('twprintb')) { const b = document.createElement('button'); b.id = 'twprintb'; b.className = 'ghost'; b.textContent = T('🖨 Print A4', '🖨 הדפסת דף'); b.title = T('Vilna-style page for paper or PDF', 'צורת הדף לנייר או ל-PDF'); b.onclick = () => TWP.dialog(); v.before(b); }
    const st = document.querySelector('.starts'); if (st && !document.getElementById('twday')) {
      const y = dafYomi(), c = document.createElement('div'); c.id = 'twday'; c.className = 'card'; c.style.cssText = 'display:flex;gap:14px;align-items:center;flex-wrap:wrap;justify-content:center';
      c.innerHTML = `<span class="he">${esc(hdate())}</span><span><b>${T('Daf Yomi', 'הדף היומי')}:</b> ${y.href ? `<a class="he" href="${y.href}">${esc(y.he)} ${gem(y.daf)}</a>` : esc(y.he + ' ' + gem(y.daf))}</span><span class="mut" style="font-size:12px">${T('by this computer’s clock', 'לפי השעון במחשב')}</span><button class="ghost sm" id="twhelp">${T('Offline edition · help and backup', 'המהדורה ללא אינטרנט · עזרה וגיבוי')}</button>`; st.before(c); document.getElementById('twhelp').onclick = help; }
  }
  let q = 0; new MutationObserver(() => { if (!q) q = requestAnimationFrame(() => { q = 0; tidy(); }); }).observe(document.body, { childList: true, subtree: true }); tidy();
  document.addEventListener('click', e => { const a = e.target.closest && e.target.closest('a[href^="http"]'); if (a) { e.preventDefault(); toast(T('This link needs the internet: ', 'קישור זה דורש אינטרנט: ') + a.href); } }, true);
  // ---- help + backup of notes, bookmarks and settings to a file
  const b64 = u => { let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); };
  function help() {
    const d = modal(`<h3>${T('Offline edition', 'המהדורה ללא אינטרנט')}</h3><p>${INFO.books || ''} ${T('books · version', 'ספרים · גרסה')} ${esc(INFO.built || '')}</p>
    <ul style="line-height:1.7"><li>${T('Everything is read from this folder. Nothing is sent anywhere.', 'הכול נקרא מן התיקייה הזאת. שום מידע אינו נשלח.')}</li><li>${T('Type a place in the search box to jump there', 'כתבו מקום בתיבת החיפוש כדי לקפוץ אליו')}: <span class="he">ברכות ב ע״א · בראשית א א</span></li><li>${T('Search: words = all of them, "words in quotes" = exact phrase, -word = without it', 'חיפוש: מילים = כולן יחד, "מילים במרכאות" = ביטוי מדויק, ‎-מילה = בלעדיה')}</li><li>${T('Print a daf: the “Print A4” button above the text. Ready-made PDF files may be in the folder “דפים להדפסה A4”.', 'הדפסת דף: הכפתור ״הדפסת דף״ מעל הטקסט. קובצי PDF מוכנים נמצאים (אם הועתקו) בתיקייה ״דפים להדפסה A4״.')}</li><li>${T('Notes, bookmarks and settings are kept in this browser on this computer. Save a backup before moving to another computer.', 'הערות, סימניות והגדרות נשמרות בדפדפן שבמחשב זה. לפני מעבר למחשב אחר שמרו גיבוי.')}</li></ul>
    <div class="row"><button id="bx">${T('Save backup file', 'שמירת גיבוי לקובץ')}</button><label class="ghost" style="cursor:pointer;border:1px solid var(--line);border-radius:8px;padding:6px 12px">${T('Load backup', 'טעינת גיבוי')}<input id="bi" type="file" accept=".json" hidden></label><span id="bm2" class="mut"></span></div>`);
    d.querySelector('#bx').onclick = async () => { const o = { torahWorldOffline: 1, at: new Date().toISOString(), settings: { ...localStorage }, db: b64(await TWOFF.exportFile()) }; const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(o)], { type: 'application/json' })); a.download = 'torah-world-backup-' + o.at.slice(0, 10) + '.json'; a.click(); };
    d.querySelector('#bi').onchange = async e => {
      const m = d.querySelector('#bm2'); try { const o = JSON.parse(await e.target.files[0].text()); if (!o.torahWorldOffline) throw 0; if (!confirm(T('Replace the notes, bookmarks and settings on this computer with the backup?', 'להחליף את ההערות, הסימניות וההגדרות במחשב זה בגיבוי?'))) return; await TWOFF.importFile(Uint8Array.from(atob(o.db), c => c.charCodeAt(0))); for (const k in o.settings) localStorage[k] = o.settings[k]; location.reload(); } catch (x) { m.textContent = T('This is not a valid backup file.', 'הקובץ אינו קובץ גיבוי תקין.'); }
    };
  }
  window.TWOFF.help = help;
})();
