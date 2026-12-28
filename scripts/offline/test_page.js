// node scripts/offline/test_page.js <library> <screenshots> [part of] [parts]   The printed page (Vilna shape) on EVERY daf of the Bavli: is it drawn, is nothing lying over something else, is no word missing, is Rashi on the inner side; and samples of the other kinds
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
(async () => {
  const U = 'file://' + path.resolve(process.argv[2]) + '/index.html', shots = process.argv[3], P = +(process.argv[4] || 0), OF = +(process.argv[5] || 1), EACH = +(process.env.EACH || 1); fs.mkdirSync(shots, { recursive: true });
  const b = await chromium.launch(), cx = await b.newContext({ viewport: { width: 1366, height: 900 }, offline: true }), p = await cx.newPage(), er = []; p.setDefaultTimeout(20000); p.on('pageerror', e => er.push(e.message)); await p.goto(U); await p.waitForSelector('#q');
  const ids = await p.evaluate(() => LIB().filter(([, w]) => w.type === 'd').map(x => x[0])), other = await p.evaluate(() => ['tanakh-genesis', 'tanakh-exodus', 'tanakh-psalms', 'tanakh-isaiah', 'mishnah-shabbat', 'mishnah-negaim', 'yerushalmi-berakhot', 'tosefta-berakhot', 'halakhah-mishneh-torah-sabbath', 'halakhah-tur-orach-chayim', 'halakhah-shulchan-arukh-orach-chayim', 'halakhah-shulchan-arukh-yoreh-de-ah', 'halakhah-shulchan-arukh-choshen-mishpat', 'halakhah-rif-berakhot', 'midrash-bereshit-rabbah'].filter(x => WORKS[x]));
  const all = [...ids, ...other].filter((_, i) => i % OF === P), T = {}; let n = 0, bad = 0;
  for (const id of all) {
    const r = await p.evaluate(async ([id, each]) => {
      const m = await meta(id), daf = WORKS[id].type === 'd', out = { page: 0, plain: [], over: [], lost: [], side: [], empty: 0 }, secs = m.secs.filter((_, i) => daf ? i % each === 0 : i % Math.ceil(m.secs.length / 6) === 0); lang = 'he';
      for (const s of secs) {
        await read(id, s); if (!S.data.segments.length) { out.empty++; continue; } if (document.querySelector('#mode') && document.querySelector('#mode').value !== 'page' || !document.querySelector('#daf')) { out.plain.push(s); continue; } out.page++;
        const root = document.querySelector('#daf'), boxes = { main: [], inner: [], outer: [] };
        for (const k of ['main', 'inner', 'outer']) for (const sp of root.querySelectorAll(`[class*=styles_${k}__] [class*=styles_text__]>span`)) for (const q of sp.getClientRects()) if (q.width > 2) boxes[k].push(q);
        for (const sp of root.querySelectorAll('.sg,.cs')) { const k = sp.classList.contains('sg') ? 'main' : sp.closest('[class*=styles_inner__]') ? 'inner' : 'outer'; for (const q of sp.getClientRects()) if (q.width > 2) boxes[k].push(q); }
        let ov = 0; const K = Object.keys(boxes); for (let a = 0; a < 3; a++) for (let c = a + 1; c < 3; c++) for (const x of boxes[K[a]]) for (const y of boxes[K[c]]) { const w = Math.min(x.right, y.right) - Math.max(x.left, y.left), h = Math.min(x.bottom, y.bottom) - Math.max(x.top, y.top); if (w > 3 && h > Math.min(x.height, y.height) * .5) ov++; }
        if (ov) out.over.push(s + ':' + ov); if (root.querySelectorAll('.sg').length !== S.data.segments.length || root.querySelectorAll('.sg').length && !root.querySelector('.sg').textContent) out.lost.push(s);
        const cfg = pageCfg(id, S.data), want = S.data.comments.filter(c => cfg.inner.includes(c.who) || cfg.outer.includes(c.who)).length; if (root.querySelectorAll('.cs').length !== want) out.lost.push(s + ' mefarshim');
        if (daf && boxes.inner.length && boxes.outer.length) { const W = root.offsetWidth, mid = l => { const n = l.filter(q => q.width < W * .4).map(q => (q.left + q.right) / 2).sort((x, y) => x - y); return n.length ? n[n.length >> 1] : NaN; }, f = mid(boxes.inner) - mid(boxes.outer); if (s.endsWith('a') ? f < 0 : f > 0) out.side.push(s); }
      } return out; }, [id, EACH]);
    T[id] = r; n += r.page; bad += r.over.length + r.lost.length + r.side.length; const l = x => x.length + (x.length ? ' ' + x.slice(0, 6).join(' ') : '');
    console.log(`${id}: drawn ${r.page} | not in this shape (too few mefarshim) ${l(r.plain)} | no text ${r.empty} | lying over each other ${l(r.over)} | missing ${l(r.lost)} | wrong side ${l(r.side)}`);
  }
  console.log(`pages drawn ${n}, faults ${bad}, errors ${er.length} ${er.slice(0, 3).join(' | ')}`); await b.close(); process.exit(bad || er.length ? 1 : 0);
})();
