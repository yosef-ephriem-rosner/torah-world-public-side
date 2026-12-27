// Two series beside the daf, perek or halachah, with one player: Har Bracha (Hebrew) and Rabbi Bechhofer (English, whole Yerushalmi; his permission by mail, 27.12.2026).
// Hebrew shiurim of Yeshivat Har Bracha (yhb.org.il) beside the daf, perek or sefer. License of the yeshiva's site: CC BY 4.0, read 27.12.2026. Links only, files unchanged.
(function () {
  const he = () => document.documentElement.lang === 'he', T = (e, h) => he() ? h : e, esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  function series(C) {   // C: key, dir, base, out(), credit(), who(), lang, title(n, m), gname
  const B = C.base; let IDX = null; const ONE = {};
  const idx = () => C.idx ? C.idx() : IDX || (IDX = fetch(`/${C.dir}/index.json`).then(r => r.json()).catch(() => { IDX = null; return {}; }));
  const one = w => C.one ? C.one(w) : ONE[w] || (ONE[w] = fetch(`/${C.dir}/${w}.json`).then(r => r.json()).catch(() => { delete ONE[w]; return null; }));
  const { out, credit } = C;
  const line = (i, rav) => `${esc(i[0])} <span class="mut">${C.name ? '' : '· ' + esc(rav[i[3]])}${i[4] ? ` · ${i[4]} ${T('min', 'דק׳')}` : ''}</span>`;
  const row = (i, rav) => `<div style="margin-top:8px" dir="auto"><div style="font-size:13px">${line(i, rav)} · <a href="${B + esc(i[1])}" target="_blank" rel="noopener noreferrer">${T('open', 'פתיחה')}</a></div><audio controls preload="none" src="${B + esc(i[1])}" style="width:100%"></audio></div>`;
  const list = (el, L, rav) => { el.innerHTML = L.map((i, n) => `<div dir="auto" style="padding:4px 0"><a href="#" data-n="${n}">▶ ${line(i, rav)}</a></div>`).join('');
    el.onclick = e => { const a = e.target.closest('[data-n]'); if (!a) return; e.preventDefault(); const h = document.createElement('div'); h.innerHTML = row(L[+a.dataset.n], rav); a.replaceWith(h); h.querySelector('audio').play().catch(() => { }); }; };
  const shiur = async function (work, sec) {
    if (out()) return; const d = await idx(); if (!d[work]) return; const x = await one(work), box = document.getElementById('rmain');
    if (!x || !box || !location.hash.includes(work + '/' + sec) || document.getElementById(C.key + 'hbsh')) return;
    const n = parseInt(sec), here = x.filter(i => Array.isArray(i[2]) && typeof i[2][0] === 'string' ? i[2].includes(sec) || i[2].includes(String(sec).split('-')[0]) : Array.isArray(i[2]) ? i[2][0] <= n && n <= i[2][1] : i[2] && i[2] === n), many = here.length > 3;
    const what = /^bavli-/.test(work) ? T(`Shiur on this daf (${C.lang[0]})`, `שיעור על הדף (${C.lang[1]})`) : /^yerushalmi-/.test(work) ? T(`Shiur on this halachah (${C.lang[0]})`, `שיעור על ההלכה (${C.lang[1]})`) : T(`Shiur on this perek (${C.lang[0]})`, `שיעור על הפרק (${C.lang[1]})`);
    box.insertAdjacentHTML('afterbegin', `<details class="card" id="${C.key}hbsh" style="font-size:14px;padding:8px 14px;margin-bottom:10px"><summary>🎧 ${here.length ? what : T(`Shiurim on this sefer (${C.lang[0]})`, `שיעורים על הספר (${C.lang[1]})`)}: ${here.length === 1 && !C.name ? esc(d._rav[here[0][3]]) : C.who()}</summary>${many ? `<div id="${C.key}hbhere" style="max-height:300px;overflow:auto"></div>` : here.map(i => row(i, d._rav)).join('')}
      <details style="margin-top:8px"${here.length ? '' : ' open'}><summary>${T('All recordings on this sefer', 'כל השיעורים על הספר')} (${x.length})</summary><div id="${C.key}hblist" style="max-height:380px;overflow:auto"></div></details><div class="mut" style="font-size:12px;margin-top:6px">${credit()}</div></details>`);
    if (many) list(document.getElementById(C.key + 'hbhere'), here, d._rav);
    document.getElementById(C.key + 'hbsh').addEventListener('toggle', () => { const l = document.getElementById(C.key + 'hblist'); if (l && !l.innerHTML) list(l, x, d._rav); }, { once: true });
  };
  const card = async function () {
    if (out()) return; const d = await idx(), at = document.getElementById('shser'); if (!at || document.getElementById(C.key + 'shhb')) return;
    const ks = Object.keys(d).filter(k => k !== '_rav'), n = ks.reduce((a, k) => a + d[k][1], 0); if (!ks.length) return;
    const G = [['mishnah-', 'Mishnah', 'משנה'], ['bavli-', 'Gemara', 'גמרא'], ['yerushalmi-', 'Yerushalmi', 'ירושלמי'], ['tosefta-', 'Tosefta', 'תוספתא'], ['tanakh-', 'Tanakh', 'תנ״ך'], ['halakhah-', 'Halacha', 'הלכה'], ['musar-', 'Mussar', 'מוסר'], ['jewishthought-', 'Machshavah', 'מחשבה']];
    at.insertAdjacentHTML('beforebegin', `<div class="card" id="${C.key}shhb"><h3 style="margin:0 0 4px">🎧 ${C.title()}</h3><p class="mut" style="margin:0 0 8px">${C.text(n, ks.length)} ${credit()}</p>
      ${G.map(g => { const w = ks.filter(k => k.startsWith(g[0])); return w.length ? `<details style="margin-top:6px"><summary><b>${T(g[1], g[2])}</b> (${w.reduce((a, k) => a + d[k][1], 0)})</summary><div class="row" style="flex-wrap:wrap;margin-top:6px">${w.map(k => `<a class="btnlink ghost" style="padding:4px 10px" href="#/read/${k}/${d[k][2]}">${esc(d[k][0].replace('משנה ', ''))}</a>`).join('')}</div></details>` : ''; }).join('')}</div>`);
  };
  return { shiur, card };
  }
  const noShiurim = () => typeof PROFILE !== 'undefined' && PROFILE.pageOut('shiurim');
  const YGB = series({ key: 'y', dir: 'ygb', base: 'https://archive.org/download/', out: noShiurim, lang: ['English', 'באנגלית'], name: 1, who: () => T('Rabbi Yosef Gavriel Bechhofer', 'הרב יוסף גבריאל בכהופר'),
    credit: () => `${T('With the permission of Rabbi Bechhofer.', 'ברשות הרב בכהופר.')} <a href="https://archive.org/details/ygb_yerushalmi" target="_blank" rel="noopener">${T('Source: archive.org', 'מקור: archive.org')}</a>`,
    title: () => T('The whole Yerushalmi, in English: Rabbi Yosef Gavriel Bechhofer', 'כל הירושלמי, באנגלית: הרב יוסף גבריאל בכהופר'),
    text: n => T(`${n} recordings, also on Tosefta Bava Kamma. Choose a masechta: the shiur stands above every halachah.`, `${n} שיעורים, גם על תוספתא בבא קמא. בחרו מסכת: השיעור נמצא מעל כל הלכה.`) });
  const HB = series({ key: '', dir: 'hb', base: 'https://cdn1.yhb.org.il/uploads/', lang: ['Hebrew', 'בעברית'], who: () => T('Yeshivat Har Bracha', 'ישיבת הר ברכה'),
    out: () => noShiurim() || typeof PROFILE !== 'undefined' && PROFILE.bookOut('halakhah-peninei-halakhah-berakhot'),   // the same versions that leave out the yeshiva's seforim
    credit: () => `${T('Yeshivat Har Bracha', 'ישיבת הר ברכה')}, <a href="https://yhb.org.il/" target="_blank" rel="noopener">yhb.org.il</a> · <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="license noopener">CC BY 4.0</a>`,
    title: () => T('Mishnah, Tanakh and most of Gemara (Hebrew): Yeshivat Har Bracha', 'משנה, תנ״ך ורוב הגמרא: ישיבת הר ברכה'),
    text: (n, m) => T(`${n} short recordings, on ${m} seforim. Choose a sefer: the shiur stands above the perek or daf.`, `${n} שיעורים קצרים, על ${m} ספרים. בחרו ספר: השיעור נמצא מעל הפרק או הדף.`) });
  // Rabbi Yitzhak Grossman, "Halachos of the Daf": one file, public/halachos-daf.json {work: [[name, address, from daf, to daf, kb, license], ...]}
  const HE = { berakhot: 'ברכות', shabbat: 'שבת', eruvin: 'עירובין', pesachim: 'פסחים', shekalim: 'שקלים', yoma: 'יומא', sukkah: 'סוכה' }; let HDL = null;
  const SHEK = 'bavli-shekalim', site = k => k === SHEK ? 'yerushalmi-shekalim' : k;   // Shekalim stands on the site as Yerushalmi, by halachah: there the list of the whole sefer is shown
  const hd = () => HDL || (HDL = fetch('/halachos-daf.json').then(r => r.ok ? r.json() : Promise.reject()).catch(() => { HDL = null; return {}; }));
  const HD = series({ key: 'g', base: '', out: noShiurim, lang: ['English, halachah', 'באנגלית, הלכה'], name: 1, who: () => T('Halachos of the Daf, Rabbi Yitzhak Grossman', 'הלכות הדף, הרב יצחק גרוסמן'),
    idx: async () => { const d = await hd(), o = {}; for (const [k, l] of Object.entries(d)) o[site(k)] = [HE[k.slice(6)] || k, l.length, k === SHEK ? '1.1' : l[0][2] + 'a']; return o; },
    one: async w => ((await hd())[w === site(SHEK) ? SHEK : w] || []).map(x => [`${x[0]} · CC ${x[5]} 4.0`, x[1], w === site(SHEK) ? 0 : [x[2], x[3]], 0, 0, x[4]]),
    credit: () => `${T('Greater Washington Community Kollel, through archive.org. Unchanged files, free of charge.', 'כולל וושינגטון רבתי, דרך archive.org. קבצים ללא שינוי, בחינם.')} <a href="https://creativecommons.org/licenses/by-nc-nd/4.0/" target="_blank" rel="license noopener">CC BY-NC-ND 4.0</a> · <a href="https://creativecommons.org/licenses/by-nd/4.0/" target="_blank" rel="license noopener">CC BY-ND 4.0</a>`,
    title: () => T('Halachos of the Daf, in English: Rabbi Yitzhak Grossman', 'הלכות הדף, באנגלית: הרב יצחק גרוסמן'),
    text: (n, m) => T(`The halachos that come out of about seven dapim in each shiur, on ${m} masechtos. The shiur stands above the daf.`, `ההלכות היוצאות מכשבעה דפים בכל שיעור, על ${m} מסכתות. השיעור נמצא מעל הדף.`) });
  window.harbrachaShiur = async (w, s) => { await HB.shiur(w, s); await YGB.shiur(w, s); await HD.shiur(w, s); };
  const page = window.shiurimPage; window.shiurimPage = async q => { await page(q); await YGB.card(); await HD.card(); await HB.card(); };
})();
