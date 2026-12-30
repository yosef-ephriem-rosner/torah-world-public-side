// The page #/download: the offline version. The list of files stands in R2 (offline/list.json); without it the page says that the files are being prepared.
window.downloadPage = async function () {
  const he = () => document.documentElement.lang === 'he', T = (e, h) => he() ? h : e, app = document.getElementById('app');
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  document.title = T('Torah World without internet', 'עולם התורה בלי אינטרנט');
  const L = await fetch('/offline/list.json').then(r => r.ok ? r.json() : []).catch(() => []);
  if (!location.hash.startsWith('#/download')) return;
  const NAME = { general: ['General', 'כללי'], haredi: ['Haredi', 'חרדי'], strict: ['Haredi, strict', 'חרדי מחמיר'] }, SIZE = { basic: ['Basic', 'בסיסי'], full: ['Full', 'מלא'] };
  const groups = {}; for (const f of L) (groups[f.v + ' ' + f.size] = groups[f.v + ' ' + f.size] || []).push(f);
  app.innerHTML = `<h1 style="font-size:28px">⬇ ${T('Download: without internet', 'להורדה: בלי אינטרנט')}</h1>` + (Object.values(groups).map(g => `<div class="card"><h2 style="font-size:18px">${T(...NAME[g[0].v])}, ${T(...SIZE[g[0].size])}</h2><p class="mut">${esc(g[0].date)}${g.length > 1 ? ' · ' + T('download all the parts and extract them into the same folder', 'להוריד את כל החלקים ולחלץ לאותה תיקייה') : ''}</p><div class="row" style="flex-wrap:wrap">${g.map(f => `<a class="btnlink" href="/offline/${esc(f.file)}" download>${esc(f.file)} (${Math.round(f.bytes / 1048576)} MB)</a>`).join('')}</div></div>`).join('') || `<div class="card"><p>${T('The files are being prepared.', 'הקבצים בהכנה.')}</p></div>`) + `<p class="mut">${T('Extract the zip and double-click index.html.', 'לחלץ את קובץ ה-zip ולפתוח את index.html בלחיצה כפולה.')}</p>`;
};
