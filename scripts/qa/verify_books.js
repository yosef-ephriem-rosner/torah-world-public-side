// Live check: open books in a real browser, expect Hebrew text rendered and no page errors. usage: node scripts/qa/verify_books.js id[:sec] ...
const { chromium } = require('playwright');
const BASE = process.env.BASE || 'https://torah-world.yosefrosner39.workers.dev';
(async () => {
  const cat = await (await fetch(BASE + '/api/catalog')).json(); const by = Object.fromEntries(cat.books.map(b => [b.id, b]));
  const br = await chromium.launch(); let bad = 0;
  for (const arg of process.argv.slice(2)) {
    const [id, s] = arg.split(':'); const b = by[id]; if (!b) { console.log('MISSING in catalog', id); bad++; continue; }
    const sec = s || b.secs[0]; const ctx = await br.newContext(); const p = await ctx.newPage(); const errs = [];
    p.on('pageerror', e => errs.push(String(e).slice(0, 150)));
    await p.goto(`${BASE}/#/read/${id}/${encodeURIComponent(sec)}`); await p.waitForTimeout(6000);
    const t = await p.evaluate(() => { const e = document.querySelector('#text') || document.body; return (e.innerText || '').replace(/\s+/g, ' ').trim(); });
    const heb = (t.match(/[א-ת]/g) || []).length; const lic = await p.evaluate(() => (document.querySelector('.src') || {}).innerText || '');
    const ok = heb > 100 && !errs.length; if (!ok) bad++;
    console.log(ok ? 'OK  ' : 'FAIL', id, sec, '| hebrew letters', heb, '| errors', errs.length, errs[0] || '', '| sources panel:', lic.replace(/\s+/g, ' ').slice(0, 110));
    await ctx.close();
  }
  await br.close(); process.exit(bad ? 1 : 0);
})();
