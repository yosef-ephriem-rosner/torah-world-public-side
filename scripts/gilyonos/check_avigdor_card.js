#!/usr/bin/env node
// Opens a parsha page of Torah World in a real browser and checks the Toras Avigdor card: it is there, and it links the Hebrew booklet given.
// Usage: node check_avigdor_card.js SITE WORK/SEC PDF_ADDRESS OUT_DIR [--local]   (--local: the page gets this checkout's public/avigdor.js and
// public/toras-avigdor.json instead of the live ones, so a branch is seen as visitors will see it, without deploying). Exit 0 = card fine, 1 = not.
const fs = require('fs'), path = require('path');
(async () => {
  const [site, ws, pdf, out] = process.argv.slice(2), local = process.argv.includes('--local');
  if (!out) { console.log('usage: node check_avigdor_card.js SITE WORK/SEC PDF_ADDRESS OUT_DIR [--local]'); process.exit(2); }
  fs.mkdirSync(out, { recursive: true });
  const { chromium } = require('playwright'), br = await chromium.launch(), b = await br.newContext({ serviceWorkers: 'block' }), ok = [];   // the site's service worker would hide the swapped files
  for (const lang of ['he', 'en']) {
    const p = await b.newPage({ viewport: { width: 1280, height: 900 } }), errs = [];
    p.on('pageerror', e => errs.push(e.message)); p.on('requestfailed', r => /avigdor/.test(r.url()) && errs.push('failed ' + r.url()));
    await p.addInitScript(l => { localStorage.lang = l; }, lang);
    if (local) for (const f of ['avigdor.js', 'toras-avigdor.json'])
      await p.route(new RegExp('/' + f.replace('.', '\\.') + '(\\?|$)'), r => r.fulfill({ body: fs.readFileSync(path.join(__dirname, '..', '..', 'public', f)), contentType: f.endsWith('.js') ? 'text/javascript' : 'application/json' }));
    await p.goto(site.replace(/\/$/, '') + '/#/read/' + ws, { waitUntil: 'domcontentloaded' });
    const card = await p.waitForSelector('#avig', { state: 'attached', timeout: 45000 }).catch(() => null);
    if (!card) { const why = await p.evaluate(() => ({ hash: location.hash, rmain: !!document.getElementById('rmain'), fn: typeof window.avigdorShiur, above: typeof window.abovePage, cards: [...document.querySelectorAll('details.card summary, .card h3')].map(e => e.textContent.slice(0, 50)).slice(0, 8), text: document.body.innerText.slice(0, 300) })).catch(e => e.message);
      console.log(`${lang}: NO CARD`, JSON.stringify(why), errs.slice(0, 5).join(' | ')); await p.screenshot({ path: `${out}/card-${lang}.png` }); ok.push(false); continue; }
    await p.evaluate(() => { const d = document.getElementById('avig'); for (let e = d; e; e = e.parentElement) if (e.tagName === 'DETAILS') e.open = true; d.scrollIntoView(); });
    const hrefs = await p.$$eval('#avig a', a => a.map(x => [decodeURI(x.href), x.textContent.trim()]));
    const norm = u => { try { return decodeURIComponent(u).normalize('NFC'); } catch { return u; } }, hit = hrefs.find(([h]) => norm(h) === norm(pdf));
    if (!hit) console.log('  links on the card:', JSON.stringify(hrefs), 'wanted:', pdf);
    console.log(`${lang}: card with ${hrefs.length} links; Hebrew booklet ${hit ? 'linked as "' + hit[1] + '"' : 'MISSING'}`);
    await card.screenshot({ path: `${out}/card-${lang}.png` }); ok.push(!!hit); await p.close();
  }
  await br.close(); process.exit(ok.every(Boolean) ? 0 : 1);
})().catch(e => { console.log('ERROR', e.message); process.exit(1); });
