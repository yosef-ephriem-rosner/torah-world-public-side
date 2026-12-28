// Shiurim of Rabbi Yitzhak Grossman in English, other than Halachos of the Daf (that one: harbracha.js). Links to archive.org, files and titles unchanged (ND).
// public/yg/, made by scripts/shiurim/build_yitzhak.py. A row: [title, item, file, date, seconds, license, kb, from, to, amud]; in all.json the last two: kind, sefer.
(function () {
  const he = () => document.documentElement.lang === 'he', T = (e, h) => he() ? h : e, esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const out = () => typeof PROFILE !== 'undefined' && PROFILE.pageOut('shiurim');
  const CACHE = {}, get = f => CACHE[f] || (CACHE[f] = fetch(`/yg/${f}.json`).then(r => r.ok ? r.json() : Promise.reject()).catch(() => { delete CACHE[f]; return null; }));
  const WHO = () => T('Rabbi Yitzhak Grossman', 'הרב יצחק גרוסמן');
  const url = r => `https://archive.org/download/${r[1]}/${encodeURIComponent(r[2])}`;
  const lic = l => { const [k, v] = l.split(' '); return `<a href="https://creativecommons.org/licenses/${k.toLowerCase()}/${v}/" target="_blank" rel="license noopener">CC ${l}</a>`; };
  const time = s => { const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60); return (h ? h + ':' : '') + String(m).padStart(h ? 2 : 1, '0') + ':' + String(s % 60).padStart(2, '0'); };
  const row = (r, n) => `<div style="padding:5px 0;overflow-wrap:anywhere"><a href="#" data-n="${n}" dir="auto" style="display:block">▶ ${esc(r[0])}</a><div class="mut" style="font-size:12px">${[r[3] && `<bdi>${r[3]}</bdi>`, r[4] && `<bdi>${time(r[4])}</bdi>`, lic(r[5]), `<a href="https://archive.org/details/${r[1]}" target="_blank" rel="noopener noreferrer">${T('item on archive.org', 'הפריט ב־archive.org')}</a>`].filter(Boolean).join(' · ')}</div></div>`;
  function list(el, L) {
    el.innerHTML = L.map(row).join('');
    el.onclick = e => { const a = e.target.closest('[data-n]'); if (!a) return; e.preventDefault(); const p = document.createElement('audio'); p.controls = true; p.preload = 'none'; p.src = url(L[+a.dataset.n]); p.style.width = '100%'; const old = a.parentNode.querySelector('audio'); if (old) return old.play(); a.after(p); p.play().catch(() => { }); };
  }
  const credit = () => `${WHO()}. ${T('Unchanged files, free of charge, linked from archive.org. The license is written beside each recording.', 'קבצים ללא שינוי, בחינם, בקישור ל־archive.org. הרישיון כתוב ליד כל שיעור.')}`;
  window.ygShiur = async function (work, sec) {
    if (out()) return; const d = await get('index'); if (!d || !d[work]) return; const x = await get(work), box = document.getElementById('rmain');
    if (!x || !box || !location.hash.includes(work + '/' + sec) || document.getElementById('ygsh')) return;
    const n = parseInt(sec), here = x.filter(r => r[7] && r[7] <= n && n <= r[8] && (!r[9] || String(sec).endsWith(r[9])));
    const what = !here.length ? T('Shiurim on this sefer (English)', 'שיעורים על הספר (באנגלית)') : /^bavli-/.test(work) ? T('Shiur on this daf (English)', 'שיעור על הדף (באנגלית)') : /^halakhah-/.test(work) ? T('Shiur on this siman (English)', 'שיעור על הסימן (באנגלית)') : T('Shiur on this perek or parashah (English)', 'שיעור על הפרק או הפרשה (באנגלית)');
    window.abovePage(box, `<details class="card" id="ygsh" style="font-size:14px;padding:8px 14px;margin-bottom:10px"><summary>🎧 ${what}: ${WHO()}</summary>${here.length ? `<div id="yghere" style="max-height:340px;overflow:auto"></div>` : ''}
      <details id="ygall" style="margin-top:8px"${here.length ? '' : ' open'}><summary>${T('All recordings on this sefer', 'כל השיעורים על הספר')} (${x.length})</summary><div id="yglist" style="max-height:380px;overflow:auto"></div></details><div class="mut" style="font-size:12px;margin-top:6px">${credit()}</div></details>`);
    if (here.length) list(document.getElementById('yghere'), here);
    const fill = () => { const l = document.getElementById('yglist'); if (l && !l.innerHTML) list(l, x); };
    document.getElementById('ygsh').addEventListener('toggle', fill, { once: true });
  };
  const GROUPS = [['parashah', 'Parashah', 'פרשת השבוע'], ['yehoshua', 'Yehoshua', 'יהושע'], ['gemara', 'Gemara, by the daf', 'גמרא לפי הדף'], ['haburah', 'Haburah and Mini Haburah', 'חבורות'], ['responsa', 'Responsa', 'שאלות ותשובות'], ['other', 'Other subjects', 'נושאים נוספים']];
  async function card() {
    if (out()) return; const x = await get('all'), at = document.getElementById('shser'); if (!x || !at || document.getElementById('ygcard')) return;
    at.insertAdjacentHTML('beforebegin', `<div class="card" id="ygcard"><h3 style="margin:0 0 4px">🎧 ${T('Parashah, Yehoshua, haburos, responsa and more, in English', 'פרשה, יהושע, חבורות, שו״ת ועוד, באנגלית')}: ${WHO()}</h3><p class="mut" style="margin:0 0 8px">${T(`${x.length} recordings. Those that name a parashah, perek, daf or siman also stand above that page.`, `${x.length} שיעורים. שיעור שכותרתו מציינת פרשה, פרק, דף או סימן נמצא גם מעל אותו עמוד.`)} ${credit()}</p>
      <input id="ygq" placeholder="${T('Find in the titles', 'חיפוש בכותרות')}" aria-label="${T('Find in the titles', 'חיפוש בכותרות')}" style="width:100%">
      ${GROUPS.map(g => `<details data-g="${g[0]}" style="margin-top:6px"><summary><b>${T(g[1], g[2])}</b> (<span></span>)</summary><div style="max-height:380px;overflow:auto"></div></details>`).join('')}<p style="margin:10px 0 0"><a class="btnlink" href="#/shiurim-download">⬇ ${T('Download many shiurim at once', 'הורדת הרבה שיעורים בבת אחת')}</a></p></div>`);
    const el = document.getElementById('ygcard'), q = document.getElementById('ygq');
    const draw = () => { const s = q.value.trim().toLowerCase(); for (const d of el.querySelectorAll('[data-g]')) { const L = x.filter(r => r[7] === d.dataset.g && r[0].toLowerCase().includes(s)).reverse(); d.querySelector('span').textContent = L.length; const l = d.querySelector('div'); if (d.open) list(l, L); else l.innerHTML = ''; } };
    el.querySelectorAll('[data-g]').forEach(d => d.addEventListener('toggle', () => { const l = d.querySelector('div'); if (d.open && !l.innerHTML) draw(); })); q.oninput = draw; draw();
  }
  const page = window.shiurimPage; window.shiurimPage = async q => { await page(q); await card(); };
})();
