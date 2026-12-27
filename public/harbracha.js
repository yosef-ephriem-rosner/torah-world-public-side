// Hebrew shiurim of Yeshivat Har Bracha (yhb.org.il) beside the daf, perek or sefer. License of the yeshiva's site: CC BY 4.0, read 27.12.2026. Links only, files unchanged.
(function () {
  const B = 'https://cdn1.yhb.org.il/uploads/', he = () => document.documentElement.lang === 'he', T = (e, h) => he() ? h : e, esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  let IDX = null; const ONE = {};
  const idx = () => IDX || (IDX = fetch('/hb/index.json').then(r => r.json()).catch(() => { IDX = null; return {}; }));
  const one = w => ONE[w] || (ONE[w] = fetch(`/hb/${w}.json`).then(r => r.json()).catch(() => { delete ONE[w]; return null; }));
  const out = () => typeof PROFILE !== 'undefined' && (PROFILE.pageOut('shiurim') || PROFILE.bookOut('halakhah-peninei-halakhah-berakhot'));   // the same versions that leave out the yeshiva's seforim
  const credit = () => `${T('Yeshivat Har Bracha', 'ישיבת הר ברכה')}, <a href="https://yhb.org.il/" target="_blank" rel="noopener">yhb.org.il</a> · <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="license noopener">CC BY 4.0</a>`;
  const line = (i, rav) => `${esc(i[0])} <span class="mut">· ${esc(rav[i[3]])}${i[4] ? ` · ${i[4]} ${T('min', 'דק׳')}` : ''}</span>`;
  const row = (i, rav) => `<div style="margin-top:8px" dir="auto"><div style="font-size:13px">${line(i, rav)} · <a href="${B + esc(i[1])}" target="_blank" rel="noopener noreferrer">${T('open', 'פתיחה')}</a></div><audio controls preload="none" src="${B + esc(i[1])}" style="width:100%"></audio></div>`;
  const list = (el, L, rav) => { el.innerHTML = L.map((i, n) => `<div dir="auto" style="padding:4px 0"><a href="#" data-n="${n}">▶ ${line(i, rav)}</a></div>`).join('');
    el.onclick = e => { const a = e.target.closest('[data-n]'); if (!a) return; e.preventDefault(); const h = document.createElement('div'); h.innerHTML = row(L[+a.dataset.n], rav); a.replaceWith(h); h.querySelector('audio').play().catch(() => { }); }; };
  window.harbrachaShiur = async function (work, sec) {
    if (out()) return; const d = await idx(); if (!d[work]) return; const x = await one(work), box = document.getElementById('rmain');
    if (!x || !box || !location.hash.includes(work + '/' + sec) || document.getElementById('hbsh')) return;
    const n = parseInt(sec), here = x.filter(i => Array.isArray(i[2]) ? i[2][0] <= n && n <= i[2][1] : i[2] && i[2] === n), many = here.length > 3;
    const what = /^bavli-/.test(work) ? T('Shiur on this daf (Hebrew)', 'שיעור על הדף (בעברית)') : T('Shiur on this perek (Hebrew)', 'שיעור על הפרק (בעברית)');
    box.insertAdjacentHTML('afterbegin', `<details class="card" id="hbsh" style="font-size:14px;padding:8px 14px;margin-bottom:10px"><summary>🎧 ${here.length ? what : T('Shiurim on this sefer (Hebrew)', 'שיעורים על הספר (בעברית)')}: ${here.length === 1 ? esc(d._rav[here[0][3]]) : T('Yeshivat Har Bracha', 'ישיבת הר ברכה')}</summary>${many ? '<div id="hbhere" style="max-height:300px;overflow:auto"></div>' : here.map(i => row(i, d._rav)).join('')}
      <details style="margin-top:8px"${here.length ? '' : ' open'}><summary>${T('All recordings on this sefer', 'כל השיעורים על הספר')} (${x.length})</summary><div id="hblist" style="max-height:380px;overflow:auto"></div></details><div class="mut" style="font-size:12px;margin-top:6px">${credit()}</div></details>`);
    if (many) list(document.getElementById('hbhere'), here, d._rav);
    document.getElementById('hbsh').addEventListener('toggle', () => { const l = document.getElementById('hblist'); if (l && !l.innerHTML) list(l, x, d._rav); }, { once: true });
  };
  const page = window.shiurimPage;
  window.shiurimPage = async function (q) {
    await page(q); if (out()) return; const d = await idx(), at = document.getElementById('shser'); if (!at || document.getElementById('shhb')) return;
    const ks = Object.keys(d).filter(k => k !== '_rav'), n = ks.reduce((a, k) => a + d[k][1], 0); if (!ks.length) return;
    const G = [['mishnah-', 'Mishnah', 'משנה'], ['bavli-', 'Gemara', 'גמרא'], ['yerushalmi-', 'Yerushalmi', 'ירושלמי'], ['tanakh-', 'Tanakh', 'תנ״ך'], ['halakhah-', 'Halacha', 'הלכה'], ['musar-', 'Mussar', 'מוסר'], ['jewishthought-', 'Machshavah', 'מחשבה']];
    at.insertAdjacentHTML('beforebegin', `<div class="card" id="shhb"><h3 style="margin:0 0 4px">🎧 ${T('Mishnah, Tanakh and most of Gemara (Hebrew): Yeshivat Har Bracha', 'משנה, תנ״ך ורוב הגמרא: ישיבת הר ברכה')}</h3><p class="mut" style="margin:0 0 8px">${T(`${n} short recordings, on ${ks.length} seforim. Choose a sefer: the shiur stands above the perek or daf.`, `${n} שיעורים קצרים, על ${ks.length} ספרים. בחרו ספר: השיעור נמצא מעל הפרק או הדף.`)} ${credit()}</p>
      ${G.map(g => { const w = ks.filter(k => k.startsWith(g[0])); return w.length ? `<details style="margin-top:6px"><summary><b>${T(g[1], g[2])}</b> (${w.reduce((a, k) => a + d[k][1], 0)})</summary><div class="row" style="flex-wrap:wrap;margin-top:6px">${w.map(k => `<a class="btnlink ghost" style="padding:4px 10px" href="#/read/${k}/${d[k][2]}">${esc(d[k][0].replace('משנה ', ''))}</a>`).join('')}</div></details>` : ''; }).join('')}</div>`);
  };
})();
