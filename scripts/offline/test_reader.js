// node scripts/offline/test_reader.js <library folder> <screenshot folder>   Opens the folder from file:// with the network off, in Chromium, computer and phone width.
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
(async () => {
  const dir = path.resolve(process.argv[2]), shots = process.argv[3], U = 'file://' + dir + '/index.html'; fs.mkdirSync(shots, { recursive: true });
  const b = await chromium.launch(); let bad = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) bad++; };
  for (const [name, vp] of [['computer', { width: 1366, height: 850 }], ['phone', { width: 390, height: 844 }]]) {
    const cx = await b.newContext({ viewport: vp, offline: true, colorScheme: 'light' }), p = (cx.setDefaultTimeout(8000), await cx.newPage()), out = [], errs = [];
    p.on('request', r => { if (!/^(file|data|blob):/.test(r.url())) out.push(r.url()); }); p.on('pageerror', e => { errs.push(e.message); console.log('error:', e.message); }); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
    const go = async h => { await p.goto('about:blank'); const t = Date.now(); await p.goto(U + h); await p.waitForSelector('h1,#q'); await p.waitForFunction(() => document.fonts.status === 'loaded'); return Date.now() - t; };
    const shot = n => p.screenshot({ path: path.join(shots, name + '-' + n + '.png') });
    let t = await go('#/'); ok(true, `${name}: shelf opens in ${t} ms`); await p.click('#cats summary'); await shot('1-shelf');
    const id = await p.evaluate(() => (WORKS['bavli-berakhot'] || WORKS['tanakh-genesis']).id), sec = id.startsWith('bavli') ? '14b' : '3';
    await p.fill('#q', id.startsWith('bavli') ? 'ברכות יד ב' : 'בראשית ג'); ok((await p.locator('#res a').first().getAttribute('href')) === `#/read/${id}/${sec}`, `${name}: finds "sefer + chapter"`); await shot('2-find');
    await p.press('#q', 'Enter'); await p.waitForSelector('#txt .sg'); await shot('3-read'); const w = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth); ok(w <= 1, `${name}: nothing sticks out sideways (${w})`);
    await p.click('#txt .sg >> nth=1'); ok(await p.locator('.sg.on').count() === 1, `${name}: line is marked`); if (name === 'computer') ok(await p.locator('#panel .cm').count() > 0, 'mefarshim beside the text');
    await p.selectOption('#mode', 'under'); ok(await p.locator('#txt .in .cm').count() > 0, `${name}: mefarshim under the line`); await shot('4-under');
    const f0 = await p.evaluate(() => getComputedStyle(document.querySelector('#txt')).fontSize); await p.click('[data-fs="2"]'); ok(f0 !== await p.evaluate(() => getComputedStyle(document.querySelector('#txt')).fontSize), `${name}: bigger letters`);
    await p.click('#th'); ok(await p.evaluate(() => document.documentElement.dataset.theme) === 'dark', `${name}: dark`); await shot('5-dark'); await p.click('#th');
    await p.click('#lg'); ok(await p.evaluate(() => document.documentElement.dir) === 'ltr', `${name}: English`); await p.waitForSelector('#txt .sg'); await shot('6-english'); await p.click('#lg');
    await go('#/'); ok(await p.locator('.last a').count() >= 1, `${name}: last place is remembered`);
    await go('#/find/' + id); await p.fill('#fq', 'אמר'); await p.click('#ff .go'); await p.waitForFunction(() => /שניות/.test(document.querySelector('#fs').textContent)); ok(await p.locator('#fr a').count() > 0, `${name}: search in one sefer: ${await p.textContent('#fs')}`); await shot('7-search');
    await p.click('#fr a >> nth=0'); await p.waitForSelector('.sg.on'); ok(true, `${name}: a found place opens and is marked`);
    if (name === 'computer') { await p.evaluate(() => { window.TW_PLAIN = 1; CH.clear(); }); await p.click('text=הבא'); await p.waitForFunction(() => document.querySelectorAll('#txt .sg').length > 1); ok(true, 'older browsers: own unpacking works'); }
    for (const k of ['sources', 'copy', 'about']) { await go('#/' + k); ok((await p.textContent('#main')).length > 200, `${name}: page ${k}`); if (k !== 'about') await shot('8-' + k); }
    if (await p.evaluate(() => !!WORKS['halakhah-shulchan-arukh-orach-chayim'])) { await go('#/read/halakhah-shulchan-arukh-orach-chayim/242'); ok(await p.evaluate(() => S.data.comments.some(c => c.who === 'Mishnah Berurah')), `${name}: Mishnah Berurah stands beside the Shulchan Arukh`); await shot('9-halakhah'); }
    ok(!out.length, `${name}: no request to any outside address ${out.slice(0, 3)}`); ok(!errs.length, `${name}: no errors ${errs.slice(0, 4).join(' | ')}`); await cx.close();
  }
  await b.close(); console.log(bad ? bad + ' FAILED' : 'ALL OK'); process.exit(bad ? 1 : 0);
})();
