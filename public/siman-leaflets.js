// Leaflets "Omek HaPshat" of Machon Hilchata that cite this siman of Shulchan Aruch. Data: public/siman-leaflets.json, made by scripts/gilyonos/siman_leaflets.py; loaded only on these pages.
(function () {
  const B = 'halakhah-omek-hapshat', T = (e, h) => document.documentElement.lang === 'he' ? h : e, esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); let D = null;
  const data = () => D || (D = fetch('/siman-leaflets.json').then(r => r.ok ? r.json() : Promise.reject()).catch(() => { D = null; return {}; }));
  window.simanLeaflets = async (work, sec) => {
    const m = /^halakhah-shulchan-arukh-(orach-chayim|yoreh-de-ah|even-haezer|choshen-mishpat)$/.exec(work); if (!m || typeof PROFILE !== 'undefined' && PROFILE.bookOut(B)) return;
    const d = await data(), L = d[m[1]] && d[m[1]][sec], box = document.getElementById('rmain'); if (!L || !box || !location.hash.includes(work + '/' + sec) || document.getElementById('simleaf')) return;
    window.abovePage(box, `<details class="card" id="simleaf" style="font-size:14px;padding:8px 14px;margin-bottom:10px"><summary>📄 ${T('Leaflets that cite this siman', 'גיליונות המביאים סימן זה')} (${L.length})</summary>
      ${L.map(n => `<div dir="auto"><a href="#/read/${B}/${n}" style="display:block;padding:8px 0">${n} · ${esc(d.titles[n])}</a></div>`).join('')}
      <div class="mut" style="font-size:12px;margin-top:6px">${T('Omek HaPshat, with the permission of Machon Hilchata. Found by a script; only leaflets that name this part of Shulchan Aruch.', 'עומק הפשט, ברשות מכון הילכתא. נמצא בידי תוכנה; רק גיליונות שמזכירים את החלק בשולחן ערוך.')}</div></details>`);
  };
})();
