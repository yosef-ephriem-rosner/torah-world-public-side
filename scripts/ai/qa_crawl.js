#!/usr/bin/env node
/* Torah World QA crawler. Samples sections across all families and checks them in a real browser (desktop 1280 + phone 390)
   plus data checks through /api/section. Output: JSON lines in --out (default qa-out/), summary in qa-out/summary.json.
   Usage: node scripts/ai/qa_crawl.js [--base URL] [--n 300] [--seed 1] [--conc 4] [--out qa-out] [--no-browser]
   Needs playwright (pre-installed locally; in GitHub Actions: npm i playwright && npx playwright install chromium). */
const fs = require('fs'), path = require('path');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : (process.argv[i + 1] && !process.argv[i + 1].startsWith('--') ? process.argv[i + 1] : true); };
const BASE = arg('base', 'https://torah-world.yosefrosner39.workers.dev'), N = +arg('n', 300), SEED = +arg('seed', 1), CONC = +arg('conc', 4), OUT = arg('out', 'qa-out'), NOBROWSER = !!arg('no-browser', false);
const UA = 'Mozilla/5.0 (X11; Linux x86_64) torah-world-qa';
fs.mkdirSync(OUT, { recursive: true });
let s = SEED * 2654435761 >>> 0; const rnd = () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296;
const pick = a => a[Math.floor(rnd() * a.length)];
async function api(p) {
  for (let i = 0; i < 3; i++) {
    try { const r = await fetch(BASE + p, { headers: { 'user-agent': UA } }); const t = await r.text(); let j = null; try { j = JSON.parse(t); } catch (e) {} return { status: r.status, json: j, bytes: t.length }; }
    catch (e) { if (i === 2) return { status: 0, json: null, err: String(e) }; await new Promise(r => setTimeout(r, 800)); }
  }
}
const strip = h => String(h || '').replace(/<[^>]+>/g, '');
const NIK = /[֑-ׇ]/g, FIN = { ך: 'כ', ם: 'מ', ן: 'נ', ף: 'פ', ץ: 'צ' };
const hnorm = t => strip(t).replace(NIK, '').replace(/[ךםןףץ]/g, c => FIN[c]).replace(/[^א-ת ]/g, ' ').replace(/\s+/g, ' ').trim();
const PRE = 'ובהלמשכד'; const stem = w => { for (let i = 0; i < 2; i++) if (w.length >= 4 && PRE.includes(w[0])) w = w.slice(1); return w; };

const CATS = arg('cats', ''); // --cats Talmud,Mishnah : data checks on EVERY section of those families (use with --no-browser)
function sample(books) {
  if (CATS) return books.filter(b => CATS.split(',').includes(b.cat)).flatMap(b => b.secs.map(sec => ({ book: b.id, sec, cat: b.cat, why: 'all' })));
  const by = {}; books.forEach(b => (by[b.cat] = by[b.cat] || []).push(b));
  const cats = Object.keys(by), out = []; const seen = new Set();
  const add = (b, sec, why) => { const k = b.id + '|' + sec; if (!seen.has(k) && sec != null) { seen.add(k); out.push({ book: b.id, sec, cat: b.cat, why }); } };
  const per = Math.max(8, Math.round(N / cats.length));
  for (const c of cats) {
    const bs = by[c]; let n = 0;
    while (n < per && n < per * 3) { const b = pick(bs); const r = rnd(); add(b, r < 0.12 ? b.secs[0] : r < 0.2 ? b.secs[b.secs.length - 1] : pick(b.secs), r < 0.12 ? 'first' : r < 0.2 ? 'last' : 'random'); n = out.filter(o => o.cat === c).length; }
  }
  return out.slice(0, N + 30);
}

function dataChecks(it, d, links, book) {
  const iss = []; const add = (sev, type, msg) => iss.push({ sev, type, msg });
  const segs = d.segments || [];
  if (!segs.length) add('high', 'empty-text', 'section has no text segments');
  const hebTotal = segs.reduce((n, x) => n + (hnorm(x.he).length), 0);
  if (segs.length && hebTotal < 20) add('high', 'empty-text', `only ${hebTotal} Hebrew letters in ${segs.length} segments`);
  for (const x of segs) { const t = strip(x.he); if (/�|undefined|\[object|NaN|\bnull\b/.test(t)) { add('high', 'garbled', `segment ${x.idx}: ${t.slice(0, 60)}`); break; } if (t.length > 20 && !/[א-ת]/.test(t)) { add('med', 'non-hebrew-segment', `segment ${x.idx}: ${t.slice(0, 60)}`); break; } }
  const maxIdx = segs.reduce((m, x) => Math.max(m, x.idx), 0);
  const cm = d.comments || [];
  if (cm.some(c => c.idx > maxIdx)) add('med', 'comment-beyond-text', `comment placed on segment > ${maxIdx}`);
  if (!cm.length && !CATS && ['Tanakh', 'Talmud', 'Mishnah'].includes(it.cat)) add('low', 'no-commentary', 'no commentary at all');
  // misplaced commentators: DH words must occur in the base segment the comment sits on
  const segMap = Object.fromEntries(segs.map(x => [x.idx, new Set(hnorm(x.he).split(' ').map(stem))]));
  const stat = {};
  for (const c of cm) {
    if (!c.idx || !segMap[c.idx]) continue;
    const m = /<b>(.*?)<\/b>/.exec(c.he || ''); if (!m) continue;
    const w = hnorm(m[1]).split(' ').filter(x => x.length > 1).map(stem); if (w.length < 2 || w.length > 12) continue;
    const hit = w.filter(x => segMap[c.idx].has(x)).length / w.length;
    const st = stat[c.who] = stat[c.who] || { n: 0, ok: 0 }; st.n++; if (hit >= 0.6) st.ok++;
  }
  it.dhstat = stat;
  const bad = Object.entries(stat).filter(([, v]) => v.n >= 6 && v.ok / v.n < 0.35).map(([k, v]) => `${k} ${v.ok}/${v.n}`);
  if (bad.length) add('med', 'misplaced-commentary', 'DH not in base segment: ' + bad.slice(0, 6).join(', '));
  if (links && links.status >= 400) add('high', 'api-error', `/api/links ${links.status}`);
  const lk = links && links.json; if (lk) for (const l of (lk.links || []).concat(lk.incoming || []).slice(0, 400)) {
    const t = l.to && l.to.work ? l.to : l.from && l.from.work ? l.from : null;
    if (t && !book[t.work]) { add('med', 'link-to-unknown-book', `${t.work} not in catalog`); break; }
    if (t && book[t.work] && !book[t.work].secs.includes(String(t.sec))) { add('med', 'link-to-unknown-section', `${t.work} ${t.sec}`); break; }
  }
  return iss;
}

async function browserCheck(browser, it, vp, book) {
  const ctx = await browser.newContext({ viewport: vp.size, userAgent: UA, isMobile: vp.mobile, hasTouch: vp.mobile, deviceScaleFactor: 1 });
  const page = await ctx.newPage(); const iss = []; const add = (sev, type, msg) => iss.push({ sev, type, msg, vp: vp.name });
  page.on('pageerror', e => add('high', 'page-error', String(e.message).slice(0, 200)));
  page.on('console', m => { if (m.type() === 'error' && !/favicon|Failed to load resource/.test(m.text())) add('med', 'console-error', m.text().slice(0, 200)); });
  page.on('response', r => { const st = r.status(); if (st >= 400 && !/favicon|\/api\/(me|notes|inbox)/.test(r.url()) && !/\/api\/section/.test(r.url())) add(st >= 500 ? 'high' : 'med', 'http-' + st, r.url().replace(BASE, '').slice(0, 120)); });
  page.on('requestfailed', r => { if (!/favicon/.test(r.url())) add('med', 'request-failed', r.url().replace(BASE, '').slice(0, 120)); });
  let res = {};
  try {
    await page.goto(`${BASE}/#/read/${it.book}/${encodeURIComponent(it.sec)}`, { waitUntil: 'domcontentloaded', timeout: 45000 });
    await page.waitForSelector('.reader, .empty, #app .card', { timeout: 25000 });
    await page.waitForTimeout(900);
    res = await page.evaluate(() => {
      const app = document.querySelector('#app') || document.body, de = document.documentElement;
      const wide = [...app.querySelectorAll('*')].filter(e => e.getBoundingClientRect().right > innerWidth + 3 && !e.closest('.pagewrap,.viewpanel,.cm-scroll,table,[style*="overflow"]')).slice(0, 3).map(e => e.tagName + '.' + String(e.className).slice(0, 40));
      return { sw: de.scrollWidth, iw: innerWidth, sh: de.scrollHeight, text: (app.innerText || '').length, heb: ((app.innerText || '').match(/[א-ת]/g) || []).length,
        empty: !!document.querySelector('.empty'), emptyText: (document.querySelector('.empty') || {}).innerText || '', h1: (document.querySelector('h1,.reader h2') || {}).innerText || '',
        cmt: document.querySelectorAll('.cmt').length, segs: document.querySelectorAll('.sg').length, secsel: (document.querySelector('#secsel') || {}).value,
        hrefs: [...app.querySelectorAll('a[href^="#/read/"]')].slice(0, 25).map(a => a.getAttribute('href')), wide,
        bad: /undefined|\[object|NaN|�/.test(app.innerText) };
    });
    if (res.empty) add('high', 'section-unavailable', res.emptyText.slice(0, 120).replace(/\n/g, ' '));
    if (res.sw > res.iw + 3) add('med', 'h-overflow', `scrollWidth ${res.sw} > ${res.iw}; wide: ${res.wide.join(', ')}`);
    if (res.sh > 90000) add('med', 'huge-layout', `page height ${res.sh}px`);
    if (!res.empty && res.heb < 15) add('high', 'empty-render', `only ${res.heb} Hebrew letters rendered`);
    if (res.bad) add('med', 'garbled-render', 'page contains undefined/[object/NaN');
    if (!res.empty && res.secsel != null && String(res.secsel) !== String(it.sec)) add('med', 'wrong-section-label', `selector shows ${res.secsel}, requested ${it.sec}`);
    for (const h of res.hrefs) { const m = /^#\/read\/([^/]+)\/([^/]+)/.exec(h); if (m) { const b = book[m[1]]; const sec = decodeURIComponent(m[2]); if (!b || !b.secs.includes(sec)) { add('med', 'broken-link', h); break; } } }
  } catch (e) { add('high', 'timeout', String(e.message).slice(0, 150)); }
  await ctx.close(); return { iss, res };
}

(async () => {
  const cat = await api('/api/catalog'); if (!cat.json) { console.error('catalog failed', cat.status); process.exit(2); }
  const books = cat.json.books, book = Object.fromEntries(books.map(b => [b.id, b]));
  const items = sample(books); console.log('sample', items.length, 'sections');
  let browser = null; if (!NOBROWSER) { const { chromium } = require('playwright'); browser = await chromium.launch(); }
  const VPS = [{ name: 'desktop', size: { width: 1280, height: 900 }, mobile: false }, { name: 'phone', size: { width: 390, height: 844 }, mobile: true }];
  const outf = fs.createWriteStream(path.join(OUT, 'results.jsonl')); let done = 0, qi = 0; const all = [];
  async function worker() {
    while (qi < items.length) {
      const it = items[qi++]; const t0 = Date.now();
      const [sec, lnk] = await Promise.all([api(`/api/section?work=${it.book}&sec=${encodeURIComponent(it.sec)}`), api(`/api/links?work=${it.book}&sec=${encodeURIComponent(it.sec)}`)]);
      let iss = [];
      if (sec.status >= 400 || !sec.json) iss.push({ sev: 'high', type: 'api-' + sec.status, msg: '/api/section failed' });
      else iss = dataChecks(it, sec.json, lnk, book);
      const info = { ms: sec.bytes, comments: sec.json && sec.json.comments ? sec.json.comments.length : 0, segs: sec.json && sec.json.segments ? sec.json.segments.length : 0 };
      if (browser && sec.status < 400) for (const vp of VPS) { const r = await browserCheck(browser, it, vp, book); iss.push(...r.iss); info[vp.name] = { cmt: r.res.cmt, h: r.res.sh, heb: r.res.heb }; }
      const rec = { ...it, ...info, issues: iss }; all.push(rec); outf.write(JSON.stringify(rec) + '\n');
      if (++done % 20 === 0) console.log(done + '/' + items.length, ((Date.now() - t0) / 1000).toFixed(1) + 's');
    }
  }
  await Promise.all(Array.from({ length: CONC }, worker)); outf.end(); if (browser) await browser.close();
  const byType = {}; for (const r of all) for (const i of r.issues) { const k = i.sev + ' ' + i.type; (byType[k] = byType[k] || { n: 0, ex: [] }); byType[k].n++; if (byType[k].ex.length < 4) byType[k].ex.push(`${r.book} ${r.sec} ${i.vp || ''}: ${i.msg}`); }
  const summary = { base: BASE, sections: all.length, withIssues: all.filter(r => r.issues.length).length, byType };
  fs.writeFileSync(path.join(OUT, 'summary.json'), JSON.stringify(summary, null, 1)); console.log(JSON.stringify(summary, null, 1).slice(0, 3000));
})();
