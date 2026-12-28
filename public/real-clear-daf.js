// Real Clear Daf (Rabbi Shmuel Wise) beside every daf, in English. Permission in writing, 27.12.2026: links only, straight to his own pages; we do not host. So no player, no audio address, no download here.
(function () {
  const he = () => document.documentElement.lang === 'he', T = (e, h) => he() ? h : e, esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const B = 'https://www.realcleardaf.com/blog/'; let D = null;
  const data = () => D || (D = fetch('/real-clear-daf.json').then(r => r.ok ? r.json() : Promise.reject()).catch(() => { D = null; return {}; }));
  const out = () => typeof PROFILE !== 'undefined' && PROFILE.pageOut('shiurim');
  const a = (u, t) => `<a class="btnlink ghost" style="padding:4px 10px" href="${esc(u)}" target="_blank" rel="noopener">${esc(t)}</a>`;
  const credit = () => `${T('By', 'מאת')} Rabbi Shmuel Wise, <a href="https://www.realcleardaf.com/" target="_blank" rel="noopener">Real Clear Daf</a>${T(', by his permission.', ', ברשותו.')}`;
  // his site asks a visitor who is not signed in to log in before a daf page plays (seen 28.12.2026): say so before the click
  const note = () => T('The link opens on his site in a new tab. It may ask you to log in; registering there is free.', 'הקישור נפתח באתר שלו בלשונית חדשה. ייתכן שתתבקשו להתחבר; ההרשמה שם בחינם.');
  window.realClearDaf = async function (work, sec) {
    if (!/^(bavli|yerushalmi-shekalim|mishnah-(kinnim|middot))/.test(work) || out()) return;
    const v = (await data())[work], box = document.getElementById('rmain'); if (!v || !box || !location.hash.includes(work + '/' + sec) || document.getElementById('rcdaf')) return;
    const n = parseInt(sec), bavli = /^bavli-/.test(work), one = bavli && v[2][n];
    if (bavli && !one) return;
    window.abovePage(box, `<details class="card" id="rcdaf" style="font-size:14px;padding:8px 14px;margin-bottom:10px"><summary>🎧 ${one ? T('Shiur on this daf (English)', 'שיעור על הדף (באנגלית)') : T('Shiurim on every daf (English)', 'שיעורים על כל דף (באנגלית)')}: Rabbi Shmuel Wise, Real Clear Daf</summary>
      <div class="row" style="flex-wrap:wrap;margin-top:8px">${one ? a(B + one, `${v[0]} ${n} ↗`) + a(v[1], T('All dapim of this masechta', 'כל דפי המסכת')) : Object.entries(v[2]).map(([d, p]) => a(B + p, d)).join('')}</div><div class="mut" style="font-size:12px;margin-top:6px">${credit()} ${note()}</div></details>`);
  };
  const page = window.shiurimPage;
  window.shiurimPage = async q => { await page(q); if (out()) return; const d = await data(), at = document.getElementById('shdd') || document.getElementById('shser'), K = Object.values(d); if (!at || !K.length || document.getElementById('shrcd')) return;
    at.insertAdjacentHTML('beforebegin', `<div class="card" id="shrcd"><h3 style="margin:0 0 4px">🎧 ${T('Daf Yomi shiurim: Rabbi Shmuel Wise, Real Clear Daf (English)', 'שיעורי דף יומי: Rabbi Shmuel Wise, Real Clear Daf (באנגלית)')}</h3><p class="mut" style="margin:0 0 8px">${credit()} ${note()}</p><details><summary>${T('Choose a masechta', 'בחירת מסכת')} (${K.length})</summary><div class="row" style="flex-wrap:wrap;margin-top:6px">${K.map(v => a(v[1], v[0])).join('')}</div></details></div>`); };
})();
