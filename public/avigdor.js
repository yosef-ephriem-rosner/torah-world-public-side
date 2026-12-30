// Booklets of Toras Avigdor (Rav Avigdor Miller zt"l) beside the parsha. Permission in writing, 27.12.2026: unaltered, with the name of Toras Avigdor. Links to their own PDF files. Each week's new booklets come from scripts/gilyonos/weekly_toras_avigdor.py.
(function () {
  const he = () => document.documentElement.lang === 'he', T = (e, h) => he() ? h : e, esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  let D = null; const data = () => D || (D = fetch('/toras-avigdor.json').then(r => r.json()).catch(() => { D = null; return {}; }));
  const KIND = { he: ['Hebrew', 'עברית'], en: ['English', 'אנגלית'], enj: ['English, children', 'אנגלית, לילדים'], yi: ['Yiddish', 'יידיש'], yij: ['Yiddish, children', 'יידיש, לילדים'], hej: ['Hebrew, children', 'עברית, לילדים'] };
  const Y = y => !y ? '' : he() ? ` תש״פ${y === 5780 ? '' : ' ' + 'אבגדהוז'[y - 5781]}`.replace('תש״פ ', 'תשפ״') : ' ' + y;
  const out = () => typeof PROFILE !== 'undefined' && PROFILE.pageOut('shiurim');
  const links = v => v[4].map(t => `<a class="btnlink ghost" style="padding:4px 10px" href="${esc(encodeURI(t[2]))}" target="_blank" rel="noopener">${T(...KIND[t[0]])}${Y(t[1])} (PDF)</a>`).join(' ');
  const credit = () => `${T('Unaltered booklets of', 'עלונים ללא שינוי של')} <a href="https://torasavigdor.org/" target="_blank" rel="noopener">Toras Avigdor</a>${T(', by their permission. Subscribe or donate there.', ', ברשותם. הרשמה ותרומה באתר שלהם.')}`;
  window.avigdorShiur = async function (work, sec) {
    if (!/^tanakh-(genesis|exodus|leviticus|numbers|deuteronomy)$/.test(work) || out()) return;
    const d = await data(), n = parseInt(sec), box = document.getElementById('rmain'), L = Object.entries(d).filter(([, v]) => v[1] === work && v[2] <= n && n <= v[3]);
    if (!L.length || !box || !location.hash.includes(work + '/' + sec) || document.getElementById('avig')) return;
    window.abovePage(box, `<details class="card" id="avig" style="font-size:14px;padding:8px 14px;margin-bottom:10px"><summary>📄 ${T('Rav Avigdor Miller zt"l on the parsha', 'הרב אביגדור מילר זצ״ל על הפרשה')}: ${L.map(([k, v]) => esc(T(k, v[0]))).join(', ')}</summary>${L.map(([k, v]) => `<div style="margin-top:8px"><b>${esc(T(k, v[0]))}</b><div class="row" style="flex-wrap:wrap;margin-top:4px">${links(v)}</div></div>`).join('')}<div class="mut" style="font-size:12px;margin-top:8px">${credit()}</div></details>`);
  };
  const page = window.shiurimPage;
  window.shiurimPage = async q => { await page(q); if (out()) return; const d = await data(), at = document.getElementById('shser'), K = Object.entries(d); if (!at || !K.length || document.getElementById('shavig')) return;
    at.insertAdjacentHTML('beforebegin', `<div class="card" id="shavig"><h3 style="margin:0 0 4px">📄 ${T('Booklets on every parsha: Rav Avigdor Miller zt"l', 'עלונים על כל פרשה: הרב אביגדור מילר זצ״ל')}</h3><p class="mut" style="margin:0 0 8px">${credit()}</p><details><summary>${T('Choose a parsha', 'בחירת פרשה')} (${K.length})</summary>${K.map(([k, v]) => `<div style="margin-top:8px"><b>${esc(T(k, v[0]))}</b><div class="row" style="flex-wrap:wrap;margin-top:4px">${links(v)}</div></div>`).join('')}</details></div>`); };
})();
