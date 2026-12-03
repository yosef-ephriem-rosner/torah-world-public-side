#!/usr/bin/env node
/* Topics UI check (Playwright, desktop + phone, en + he): no page errors, axe violations, horizontal overflow, key content present.
   node tests/topics_e2e.js [--base http://localhost:8799] [--out shots]   Needs AXE=/path/to/axe.min.js (npm i axe-core). */
const { chromium, devices } = require('playwright'); const fs = require('fs');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };
const BASE = arg('base', 'http://localhost:8799'), OUT = arg('out', ''), AXE = process.env.AXE ? fs.readFileSync(process.env.AXE, 'utf8') : '';
const PAGES = [
  ['home', '#/', null], ['topics', '#/topics', 'a[href^="#/topics/"]'], ['topic kibud', '#/topics/kibbud-av-vaem', 'text=/Where to learn|היכן ללמוד/'],
  ['search en honoring parents', '#/search?q=honoring%20parents', '#topiccards .tp-card'], ['search he כיבוד אב ואם', '#/search?q=' + encodeURIComponent('כיבוד אב ואם'), '#topiccards .tp-card'],
  ['search free will', '#/search?q=free%20will', '#topiccards .tp-card'], ['search lost objects', '#/search?q=lost%20objects', '#topiccards .tp-card'],
  ['search he ביאת המשיח', '#/search?q=' + encodeURIComponent('ביאת המשיח'), '#topiccards .tp-card'], ['search kiddush hashem', '#/search?q=kiddush%20hashem', '#topiccards .tp-card'],
];
(async () => {
  const b = await chromium.launch(); const rows = []; let bad = 0;
  for (const [mode, lang] of [['desktop', 'en'], ['desktop', 'he'], ['phone', 'en'], ['phone', 'he']]) {
    const ctx = await b.newContext(mode === 'phone' ? { ...devices['iPhone 13'] } : { viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
    await ctx.addInitScript(l => { try { localStorage.lang = l; } catch (e) { } }, lang);
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push('pageerror: ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/favicon|Failed to load resource/.test(m.text())) errs.push('console: ' + m.text().slice(0, 140)); });
    for (const [name, hash, wait] of PAGES) {
      if (arg('only', '') && !new RegExp(arg('only', '')).test(name)) continue;
      errs.length = 0; await p.goto(BASE + '/' + hash, { waitUntil: 'domcontentloaded' }); if (hash !== '#/') await p.reload({ waitUntil: 'domcontentloaded' });
      let ok = true; if (wait) { try { await p.waitForSelector(wait, { timeout: 45000 }); } catch (e) { ok = false; } } else await p.waitForTimeout(1500);
      await p.waitForTimeout(1800);
      let ax = '-', over = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 2);
      if (AXE) { await p.addScriptTag({ content: AXE }); const r = await p.evaluate(async () => (await axe.run({ exclude: [['#bookq']] }, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] }, resultTypes: ['violations'] })).violations.map(v => v.id + ':' + v.nodes.length)); ax = r.length ? r.join(',') : '0'; }
      const homeTile = name === 'home' ? await p.locator('[data-tp]').count() : '';
      const fail = !ok || errs.length || over || (ax !== '0' && ax !== '-'); if (fail) bad++;
      console.log(`${fail ? 'FAIL' : 'ok  '} ${mode}/${lang} ${name}  content=${ok} errors=${errs.length} overflow=${over} axe=${ax}${homeTile !== '' ? ' tile=' + homeTile : ''}${errs.length ? ' ' + errs[0] : ''}`); rows.push('');
      if (OUT && /topic kibud|honoring|free will/.test(name)) { fs.mkdirSync(OUT, { recursive: true }); await p.screenshot({ path: `${OUT}/${mode}-${lang}-${name.replace(/\W+/g, '_')}.png` }); }
    }
    await ctx.close();
  }
  console.log(bad ? `${bad} FAILED` : 'ALL OK'); await b.close(); process.exit(bad ? 1 : 0);
})();
