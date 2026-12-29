// phone.js SITE: opens pages at 390 px, prints a JSON list of faults that can be measured. No AI.
let pw; try { pw = require('playwright'); } catch { pw = require(require('child_process').execSync('npm root -g').toString().trim() + '/playwright'); }
const site = process.argv[2];
const pages = ['', 'read/tanakh-genesis/1', 'read/tanakh-psalms/119', 'read/tanakh-isaiah/1', 'read/mishnah-berakhot/1', 'read/mishnah-shabbat/7', 'read/bavli-berakhot/2a', 'read/bavli-shabbat/31a', 'read/bavli-bava-metzia/2a',
  'read/yerushalmi-berakhot/1', 'read/tosefta-berakhot/1', 'read/halakhah-shulchan-arukh-orach-chayim/1', 'read/halakhah-shulchan-arukh-yoreh-de-ah/87', 'read/midrash-bereshit-rabbah/1', 'read/halakhah-azamra-lishmecha/1',
  'read/chasidut-tanya/1.1', 'shiurim', 'search?q=%D7%A9%D7%91%D7%AA', 'find', 'links', 'mefarshim', 'chavrusa', 'bookmarks'];
(async () => {
  const b = await pw.chromium.launch(), faults = [];
  for (const lang of ['en-US', 'he-IL']) {
    const c = await b.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, locale: lang });
    for (const p of pages) {
      const page = await c.newPage(), at = `${lang.slice(0, 2)} #/${p}`;
      page.on('pageerror', e => faults.push(`${at}: script error: ${e.message.slice(0, 120)}`));
      page.on('response', r => { if (r.status() === 404 && r.url().startsWith(site)) faults.push(`${at}: 404 ${r.url().slice(site.length, site.length + 100)}`); });
      try {
        await page.goto(`${site}/#/${p}`, { waitUntil: 'networkidle', timeout: 30000 });
        const wide = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
        if (wide > 2) faults.push(`${at}: page is ${wide} px wider than the screen`);
        if ((await page.evaluate(() => document.body.innerText.trim().length)) < 40) faults.push(`${at}: page is empty`);
      } catch (e) { faults.push(`${at}: did not load: ${e.message.split('\n')[0].slice(0, 100)}`); }
      await page.close();
    }
    await c.close();
  }
  await b.close(); console.log(JSON.stringify([...new Set(faults)], null, 1));
})().catch(e => { console.error(e.message); process.exit(1); });
