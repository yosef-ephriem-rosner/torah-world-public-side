// "Daf Digest" (The Chicago Center) beside every daf, in English. Permission in writing, 27.12.2026: "You can do both"; they want visitors on their own site, so every address opens there.
(function () {
  const he = () => document.documentElement.lang === 'he', T = (e, h) => he() ? h : e, esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const B = 'https://dafdigest.org/masechtos/'; let D = null;
  const data = () => D || (D = fetch('/daf-digest.json').then(r => r.ok ? r.json() : Promise.reject()).catch(() => { D = null; return {}; }));
  const out = () => typeof PROFILE !== 'undefined' && PROFILE.pageOut('shiurim');
  const a = (u, t) => `<a class="btnlink ghost" style="padding:4px 10px" href="${esc(u)}" target="_blank" rel="noopener">${esc(t)}</a>`;
  const credit = () => `${T('From', 'מאת')} <a href="https://dafdigest.org/" target="_blank" rel="noopener">Daf Digest</a>, The Chicago Center${T(', by their permission. Subscribe or sponsor there.', ', ברשותם. הרשמה ותמיכה באתר שלהם.')}`;
  window.dafDigest = async function (work, sec) {
    if (!/^(bavli|yerushalmi-shekalim|mishnah-(kinnim|middot))/.test(work) || out()) return;
    const v = (await data())[work], box = document.getElementById('rmain'); if (!v || !box || !location.hash.includes(work + '/' + sec) || document.getElementById('ddig')) return;
    const n = parseInt(sec), one = /^bavli-/.test(work) && v[2][n];
    if (/^bavli-/.test(work) && !one) return;
    box.insertAdjacentHTML('afterbegin', `<details class="card" id="ddig" style="font-size:14px;padding:8px 14px;margin-bottom:10px"><summary>📄 ${one ? T('Summary, insight, halacha and review of this daf (English)', 'סיכום, עיון, הלכה וחזרה על הדף (באנגלית)') : T('A summary of every daf (English)', 'סיכום של כל דף (באנגלית)')}: Daf Digest</summary>
      <div class="row" style="flex-wrap:wrap;margin-top:8px">${one ? a(B + one, `${v[0]} ${n} (PDF)`) + a(v[1], T('All dapim of this masechta', 'כל דפי המסכת')) : Object.entries(v[2]).map(([d, f]) => a(B + f, d)).join('')}</div><div class="mut" style="font-size:12px;margin-top:6px">${credit()}</div></details>`);
  };
  const page = window.shiurimPage;
  window.shiurimPage = async q => { await page(q); if (out()) return; const d = await data(), at = document.getElementById('shser'), K = Object.values(d); if (!at || !K.length || document.getElementById('shdd')) return;
    at.insertAdjacentHTML('beforebegin', `<div class="card" id="shdd"><h3 style="margin:0 0 4px">📄 ${T('A page on every daf: Daf Digest (English)', 'דף סיכום לכל דף בש״ס: Daf Digest (באנגלית)')}</h3><p class="mut" style="margin:0 0 8px">${credit()}</p><details><summary>${T('Choose a masechta', 'בחירת מסכת')} (${K.length})</summary><div class="row" style="flex-wrap:wrap;margin-top:6px">${K.map(v => a(v[1], v[0])).join('')}</div></details></div>`); };
})();
