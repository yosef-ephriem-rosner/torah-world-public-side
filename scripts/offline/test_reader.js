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
    if (name === 'computer') ok(await p.locator('#daf .cs').count() > 2 && await p.inputValue('#mode') === 'page', 'the printed page (Vilna shape) is shown first'); await p.click('#txt .sg >> nth=1'); await shot('3b-line'); ok(await p.locator('.sg.on').count() === 1, `${name}: line is marked`); if (name === 'computer') ok(await p.locator('#panel .cm').count() > 0, 'mefarshim beside the text');
    if (name === 'computer') { await p.selectOption('#mode', 'side'); ok(await p.locator('#panel .cm').count() > 0, 'mefarshim in a column beside the text'); await shot('3c-side'); } await p.selectOption('#mode', 'under'); ok(await p.locator('#txt .in .cm').count() > 0, `${name}: mefarshim under the line`); await shot('4-under');
    const f0 = await p.evaluate(() => getComputedStyle(document.querySelector('#txt')).fontSize); await p.click('[data-fs="2"]'); ok(f0 !== await p.evaluate(() => getComputedStyle(document.querySelector('#txt')).fontSize), `${name}: bigger letters`);
    await p.click('#th'); ok(await p.evaluate(() => document.documentElement.dataset.theme) === 'dark', `${name}: dark`); await shot('5-dark'); await p.click('#th');
    await p.click('#lg'); ok(await p.evaluate(() => document.documentElement.dir) === 'ltr', `${name}: English`); await p.waitForSelector('#txt .sg'); await shot('6-english'); await p.click('#lg');
    await go('#/'); ok(await p.locator('.last a').count() >= 1, `${name}: last place is remembered`);
    await go('#/find/' + id); await p.fill('#fq', 'אמר'); await p.click('#ff .go'); await p.waitForFunction(() => /שניות/.test(document.querySelector('#fs').textContent)); ok(await p.locator('#fr a').count() > 0, `${name}: search in one sefer: ${await p.textContent('#fs')}`); await shot('7-search');
    await p.click('#fr a >> nth=0'); await p.waitForSelector('.sg.on'); ok(true, `${name}: a found place opens and is marked`);
    if (name === 'computer') { await p.evaluate(() => { window.TW_PLAIN = 1; CH.clear(); }); await p.click('text=הבא'); await p.waitForFunction(() => document.querySelectorAll('#txt .sg').length > 1); ok(true, 'older browsers: own unpacking works'); }
    for (const k of ['sources', 'copy', 'about']) { await go('#/' + k); ok((await p.textContent('#main')).length > 200, `${name}: page ${k}`); if (k !== 'about') await shot('8-' + k); }
    if (await p.evaluate(() => !!WORKS['halakhah-shulchan-arukh-orach-chayim'])) { await go('#/read/halakhah-shulchan-arukh-orach-chayim/242'); ok(await p.evaluate(() => S.data.comments.some(c => c.who === 'Mishnah Berurah')), `${name}: Mishnah Berurah stands beside the Shulchan Arukh`); await shot('9-halakhah'); }
    for (const i of ['mishnah-berakhot', 'musar-mesillat-yesharim']) { if (!await p.evaluate(i => !!WORKS[i], i)) continue; await go('#/book/' + i); await p.click('.secs a >> nth=0'); await p.waitForSelector('#txt .sg'); const c = await p.evaluate(() => [document.querySelectorAll('.sg').length, S.data.comments.length, document.querySelector('#txt').textContent.length]); ok(c[0] > 0 && c[2] > 200, `${name}: ${i} opens (${c[0]} lines, ${c[1]} comments)`); await shot('10-' + i.split('-')[0]); }
    for (const [c, q] of [['*', 'ספק ברכות להקל'], ['Mishnah', 'מאימתי קורין']]) { await go('#/find'); await p.selectOption('#fc', c); await p.fill('#fq', q); await p.click('#ff .go'); await p.waitForFunction(() => /שניות|כמעט/.test(document.querySelector('#fs').textContent), null, { timeout: 60000 }); ok(await p.locator('#fr a').count() > 0, `${name}: search ${c === '*' ? 'over everything' : 'on one shelf'}: ${await p.textContent('#fs')}`); }
    await go('#/'); await p.fill('#q', await p.evaluate(() => WORKS['halakhah-mishneh-torah-sabbath']) ? 'רמב"ם' : 'חפץ חיים'); await p.waitForSelector('#res a[href^="#/author/"]'); ok(true, `${name}: author finder offers ${await p.locator('#res a[href^="#/author/"] >> nth=0').textContent()}`); await p.click('#res a[href^="#/author/"] >> nth=0'); await p.waitForSelector('h1'); ok(await p.locator('.bk a').count() > 0, `${name}: author page lists ${await p.locator('.bk a').count()} seforim`); await shot('11-author');
    await go('#/authors'); await p.fill('#aq', await p.evaluate(() => WORKS['halakhah-mishneh-torah-sabbath']) ? 'רמב"ם' : 'חפץ חיים'); ok(await p.locator('#al a').count() > 0, `${name}: list of authors, filtered`);
    if (await p.evaluate(() => !!WORKS['bavli-berakhot'])) {
      await go('#/read/bavli-berakhot/14b'); await p.waitForSelector('#txt .sg'); ok(/אינטרנט/.test(await p.textContent('.shiur.net')), `${name}: the shiur notice says that it needs internet`); await shot('12-shiur-notice');
      await p.evaluate(() => { TWSH = { 'bavli-berakhot': { item: 'x', pre: 'y', secs: ['14b'] } }; dispatchEvent(new HashChangeEvent('hashchange')); }); await p.waitForSelector('.shiur audio'); await p.evaluate(() => { const a = document.querySelector('.shiur audio'); a.load(); a.play().catch(() => { }); }); await p.waitForSelector('.shiur p'); ok(true, `${name}: a player without its recording says so and the page stays`);
      ok(await p.locator('#txt .sg').count() > 1, `${name}: text still there`); errs.splice(0, errs.length, ...errs.filter(e => !/ERR_FILE_NOT_FOUND/.test(e)));
    }
    ok(!out.length, `${name}: no request to any outside address ${out.slice(0, 3)}`); ok(!errs.length, `${name}: no errors ${errs.slice(0, 4).join(' | ')}`); await cx.close();
  }
  await b.close(); console.log(bad ? bad + ' FAILED' : 'ALL OK'); process.exit(bad ? 1 : 0);
})();
