// Temporary branch check (30 Dec 2026): static files from the local branch build, /api from the live site. Removed before merge.
const { chromium } = require('playwright'); const fs = require('fs');
const LIVE = 'https://torah-world.yosefrosner39.workers.dev', LIVES = 'https://olam-hatorah.yosefrosner39.workers.dev';
const out = { counts: {}, checks: {} }; fs.mkdirSync('shots', { recursive: true });
const workerPath = p => /^\/(api|img|offline)\//.test(p);
async function view(browser, base, hash, opts = {}) {
  const ctx = await browser.newContext({ viewport: opts.vp || { width: 390, height: 844 }, serviceWorkers: 'block', isMobile: !!opts.mobile, hasTouch: !!opts.mobile });
  const page = await ctx.newPage(); const reqs = [];
  if (opts.proxy) await page.route(u => workerPath(new URL(u).pathname) && new URL(u).origin === base, async route => {
    const u = new URL(route.request().url()); const r = await route.fetch({ url: opts.proxy + u.pathname + u.search }); await route.fulfill({ response: r }); });
  page.on('request', r => { const u = new URL(r.url()); if (u.origin === base) reqs.push(u.pathname); });
  await page.goto(base + '/' + (hash || ''), { waitUntil: 'networkidle', timeout: 90000 }).catch(e => console.log('goto', e.message));
  await page.waitForTimeout(2500);
  return { ctx, page, reqs };
}
const tally = (reqs, isNew) => ({ total: reqs.length, worker: isNew ? reqs.filter(workerPath).length : reqs.length, static: isNew ? reqs.filter(p => !workerPath(p)).length : 0, api: reqs.filter(workerPath) });
(async () => {
  const b = await chromium.launch(); const LOC = 'http://127.0.0.1:8787', LOCS = 'http://127.0.0.1:8788';
  for (const [name, hash] of [['home', ''], ['gemara', '#/read/bavli-berakhot/2a'], ['chumash', '#/read/tanakh-genesis/1'], ['search', '#/search?q=' + encodeURIComponent('ואהבת לרעך כמוך')]]) {
    const before = await view(b, LIVE, hash); out.counts[name] = { before: tally(before.reqs, false) }; await before.ctx.close();
    const after = await view(b, LOC, hash, { proxy: LIVE }); out.counts[name].after = tally(after.reqs, true);
    await after.page.screenshot({ path: `shots/${name}-390.png` }); await after.ctx.close();
  }
  // phone Gemara: tap a line, the panel must be on screen
  { const v = await view(b, LOC, '#/read/bavli-berakhot/2a', { proxy: LIVE, mobile: true });
    const sg = await v.page.$('.sg[data-idx="3"]') || await v.page.$('.sg'); if (sg) { await sg.scrollIntoViewIfNeeded(); await sg.tap().catch(() => sg.click()); }
    await v.page.waitForTimeout(1500);
    const r = await v.page.evaluate(() => { const s = document.querySelector('#side'); if (!s) return null; const b = s.getBoundingClientRect(); return { top: b.top, bottom: b.bottom, h: innerHeight, open: s.classList.contains('open'), vis: getComputedStyle(s).visibility, text: s.innerText.slice(0, 120) }; });
    out.checks.phonePanel = { ...r, inView: !!r && r.open && r.top < r.h && r.bottom > 0 && r.top >= 0 }; await v.page.screenshot({ path: 'shots/gemara-tap-390.png' }); await v.ctx.close(); }
  { const v = await view(b, LIVE, '#/read/bavli-berakhot/2a', { mobile: true });
    const sg = await v.page.$('.sg[data-idx="3"]') || await v.page.$('.sg'); if (sg) { await sg.scrollIntoViewIfNeeded(); await sg.tap().catch(() => sg.click()); }
    await v.page.waitForTimeout(1500);
    out.checks.phonePanelLive = await v.page.evaluate(() => { const s = document.querySelector('#side'); const b = s.getBoundingClientRect(); return { top: b.top, bottom: b.bottom, h: innerHeight, inView: s.classList.contains('open') && b.top < innerHeight && b.top >= 0 }; }); await v.ctx.close(); }
  // search: book filter box and topic labels
  { const v = await view(b, LOC, '#/search?q=' + encodeURIComponent('ואהבת לרעך כמוך'), { proxy: LIVE });
    const info = await v.page.evaluate(() => ({ box: !!document.querySelector('input#so-b[list=so-bl]'), opts: document.querySelectorAll('#so-bl option').length, select: !!document.querySelector('select#so-b'),
      conf: /confidence|Seed location|ודאות|מיקום יסוד/.test(document.body.innerHTML), badges: [...document.querySelectorAll('.tp-badge')].map(x => x.textContent).slice(0, 6) }));
    const apiq = []; v.page.on('request', r => { if (r.url().includes('/api/search')) apiq.push(decodeURIComponent(r.url().split('?')[1] || '')); });
    await v.page.fill('#so-b', 'ויקרא').catch(() => {}); const sel = await v.page.$('#so-g'); if (sel) await sel.click(); await v.page.waitForTimeout(3000);
    info.searchCalls = apiq; info.filtered = await v.page.evaluate(() => { const links = [...document.querySelectorAll('#so-r a[href^="#/read/"]')].map(a => a.getAttribute('href')); return { n: links.length, sample: links.slice(0, 3), boxValue: document.querySelector('#so-b') && document.querySelector('#so-b').value }; });
    out.checks.search = info; await v.page.screenshot({ path: 'shots/search-filter-390.png', fullPage: false }); await v.ctx.close(); }
  // strict address: Hebrew, title, English leftovers on the library list
  { const v = await view(b, LOCS, '', { proxy: LIVES, vp: { width: 1366, height: 900 } });
    await v.page.waitForTimeout(2000);
    const t = await v.page.evaluate(() => ({ title: document.title, lang: document.documentElement.lang, left: ['Acharonim on Tanakh', 'Netziv (Wikisource)', 'Mikra Mevoar', 'Kaufmann manuscript', 'Megillat Taanit'].filter(x => document.body.innerText.includes(x)) }));
    out.counts.strictHome = { after: tally(v.reqs, true) }; await v.page.screenshot({ path: 'shots/strict-home.png' });
    // open every library group so the group names render
    await v.page.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true)); await v.page.waitForTimeout(800);
    t.leftAfterOpen = await v.page.evaluate(() => ['Acharonim on Tanakh', 'Netziv (Wikisource)', 'Mikra Mevoar', 'Kaufmann manuscript', 'Megillat Taanit'].filter(x => document.body.innerText.includes(x)));
    out.checks.strict = t; await v.ctx.close();
    const bs = await view(b, LIVES, '', { vp: { width: 1366, height: 900 } }); out.counts.strictHome.before = tally(bs.reqs, false);
    await bs.page.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true)); await bs.page.waitForTimeout(800);
    out.checks.strictLiveLeft = await bs.page.evaluate(() => ['Acharonim on Tanakh', 'Netziv (Wikisource)', 'Mikra Mevoar', 'Kaufmann manuscript', 'Megillat Taanit'].filter(x => document.body.innerText.includes(x))); await bs.ctx.close(); }
  await b.close(); fs.writeFileSync('shots/result.json', JSON.stringify(out, null, 1)); console.log(JSON.stringify(out, null, 1));
})();
// run 4
