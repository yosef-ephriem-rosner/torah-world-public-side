// Ready-made A4 PDF files of the whole Shas (Vilna-style page, one amud per sheet), made with the offline edition's own print code.
// node offline/make_pdfs.js OFFLINE_DIR OUT_DIR [bookid ...]      (needs playwright + chromium)
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const [, , DIR, OUT, ...only] = process.argv; const N = +process.env.JOBS || 3;
(async () => {
  const br = await chromium.launch(); const open = async () => { const p = await br.newPage({ viewport: { width: 1400, height: 950 } }); p.setDefaultTimeout(600000); await p.goto('file://' + path.resolve(DIR) + '/index.html'); await p.waitForSelector('.hero'); return p; };
  const first = await open(); let books = await first.evaluate(() => Object.entries(WORKS).filter(([, w]) => w.type === 'daf').map(([id, w]) => ({ id, he: w.he.replace(/^גמרא /, ''), seder: HEGROUP[w.group] || w.group, order: w.order, secs: w.secs.length }))); await first.close();
  books.sort((a, b) => a.order - b.order); books.forEach((b, i) => b.no = String(i + 1).padStart(2, '0')); if (only.length) books = books.filter(b => only.includes(b.id));
  const report = [], q = books.slice().sort((a, b) => b.secs - a.secs); let bad = 0;
  await Promise.all(Array.from({ length: N }, async () => {
    for (let b; (b = q.shift());) {
      const f = path.join(OUT, `${b.no} ${b.he}.pdf`.replace(/[\\/:*?"<>|]/g, '')); if (fs.existsSync(f)) continue; const p = await open(), t = Date.now();
      try {
        const r = await p.evaluate(async id => { TWP.log = []; await TWP.make(id, WORKS[id].secs, { size: 'A4', m: 8, nikud: false, taamim: false, rashi: true }); document.body.classList.add('twprint'); return { sheets: document.querySelectorAll('.psheet').length, flow: document.querySelectorAll('.pflow').length, min: TWP.minFont, clash: TWP.log.filter(x => x[3]).length, over: TWP.log.filter(x => x[4] > 1).length, small: TWP.log.filter(x => x[2] > 1350).map(x => x[1]), empty: TWP.log.filter(x => x[5] < 0.72).map(x => x[1] + ' ' + x[5]) }; }, b.id);
        fs.mkdirSync(OUT, { recursive: true }); await p.pdf({ path: f + '.tmp', preferCSSPageSize: true, printBackground: true, timeout: 600000 }); fs.renameSync(f + '.tmp', f);
        report.push({ id: b.id, amudim: b.secs, ...r }); console.log(b.id, b.secs, JSON.stringify(r), (fs.statSync(f).size / 1e6).toFixed(1) + 'MB', Math.round((Date.now() - t) / 1000) + 's'); if (r.clash || r.over || r.sheets + r.flow < b.secs) bad++;
      } catch (e) { bad++; console.log('FAILED', b.id, e.message.slice(0, 300)); } await p.close();
    }
  }));
  console.log('books', report.length, 'amudim', report.reduce((a, x) => a + x.amudim, 0), 'problems', bad); await br.close(); if (bad) process.exitCode = 1;
})();
