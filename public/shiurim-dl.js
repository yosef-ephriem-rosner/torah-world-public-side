/* Download many shiurim at once: a range of dapim, whole masechtos, a seder, or everything of one speaker.
   Chrome and Edge on a computer: straight into a folder, with folders per sefer; files that are already there are skipped, so a stopped download can go on later.
   Other browsers: ZIP files made here in the browser, in parts. The files come straight from where the recordings stand, a few at a time.
   A new series is one more entry in SERIES: { id, speaker, area, credit, load() -> [{ id, name, group, items: [{ id, label, url, kb, file }] }] } */
(function () {
  const H = () => document.documentElement.lang === 'he', T = (en, he) => H() ? he : en;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const SEDER = [['זרעים ומועד', 'Zeraim and Moed', 'berakhot shabbat eruvin pesachim rosh-hashanah yoma sukkah beitzah taanit megillah moed-katan chagigah'], ['נשים', 'Nashim', 'yevamot ketubot nedarim nazir sotah gittin kiddushin'], ['נזיקין', 'Nezikin', 'bava-kamma bava-metzia bava-batra sanhedrin makkot shevuot avodah-zarah horayot'], ['קדשים וטהרות', 'Kodashim and Taharos', 'zevachim menachot chullin bekhorot arakhin temurah keritot meilah tamid niddah']];
  const gem = n => { let o = ''; for (const [v, l] of [[100, 'ק'], [90, 'צ'], [80, 'פ'], [70, 'ע'], [60, 'ס'], [50, 'נ'], [40, 'מ'], [30, 'ל'], [20, 'כ'], [10, 'י'], [9, 'ט'], [8, 'ח'], [7, 'ז'], [6, 'ו'], [5, 'ה'], [4, 'ד'], [3, 'ג'], [2, 'ב'], [1, 'א']]) { if (n === 15) return o + 'טו'; if (n === 16) return o + 'טז'; while (n >= v) { o += l; n -= v; } } return o; };
  const SERIES = [{
    id: 'grossman', speaker: ['Rav Dovid Grossman zt"l', 'הרב דוד גרוסמן זצ״ל'], area: ['Gemara (English)', 'גמרא (באנגלית)'],
    credit: 'Shiurim of Rav Dovid Grossman zt"l. Source: Dafyomi.org, through archive.org.\r\nLicense: CC BY-NC-ND 3.0 (https://creativecommons.org/licenses/by-nc-nd/3.0/): pass them on free of charge, unchanged, and name the source.\r\n',
    async load() {
      const d = await window.dafShiurim(), out = [];
      for (const [k, x] of Object.entries(d)) {
        const t = k.replace('bavli-', ''), s = SEDER.find(s => s[2].split(' ').includes(t)) || SEDER[3], items = []; let i = 0;
        for (let n = parseInt(x.first), ab = x.first.slice(-1); ;) {
          const id = n + ab;
          if (!(x.miss || []).includes(id)) { const f = `${x.pre}_${String(n).padStart(3, '0')}${ab}`; items.push({ id, label: H() ? `דף ${gem(n)} ${ab === 'a' ? 'ע״א' : 'ע״ב'}` : 'Daf ' + id, url: `https://archive.org/download/${x.item}/${f}.MP3`, kb: x.kb[i++], file: f + '.mp3' }); }
          if (id === x.last) break; if (ab === 'b') { n++; ab = 'a'; } else ab = 'b';
        }
        out.push({ id: k, name: x.he, dir: x.pre + ' ' + x.he.replace(/["״'׳\\/:*?<>|]/g, ''), group: T(s[1], s[0]), items });
      }
      return out;
    }
  }, {
    id: 'klein', speaker: ['Rabbi Reuven Chaim Klein', 'הרב ראובן חיים קליין'], area: ['Pirkei DeRabbi Eliezer (English)', 'פרקי דרבי אליעזר (באנגלית)'],
    credit: 'Shiurim of Rabbi Reuven Chaim Klein on Pirkei DeRabbi Eliezer. Source: https://archive.org/details/pirkei-drabbi-eliezer\r\nLicense: CC BY-NC-ND 4.0 (https://creativecommons.org/licenses/by-nc-nd/4.0/): pass them on free of charge, unchanged, with his name and the source.\r\n',
    async load() {
      const x = await fetch('/series/midrash-pirkei-derabbi-eliezer.json').then(r => r.json()).catch(() => null); if (!x) return [];
      return [{ id: 'midrash-pirkei-derabbi-eliezer', name: H() ? 'פרקי דרבי אליעזר' : 'Pirkei DeRabbi Eliezer', dir: 'Pirkei DeRabbi Eliezer - Rabbi Klein', group: T('Midrash', 'מדרש'),
        items: x.all.map((i, n) => ({ id: n, label: i[0].replace('Pirkei DeRabbi Eliezer, ', ''), url: x.base + encodeURI(i[1]), kb: i[3], file: i[1] })) }];
    }
  }, {
    id: 'bechhofer', speaker: ['Rabbi Yosef Gavriel Bechhofer', 'הרב יוסף גבריאל בכהופר'], area: ['Yerushalmi (English)', 'ירושלמי (באנגלית)'],
    credit: 'Shiurim of Rabbi Yosef Gavriel Bechhofer on the Yerushalmi and on Tosefta Bava Kamma. Source: https://archive.org/details/ygb_yerushalmi\r\nWith the permission of Rabbi Bechhofer.\r\n',
    async load() {
      const get = u => fetch(u).then(r => r.ok ? r.json() : null).catch(() => null), d = await get('/ygb/index.json'); if (!d) return [];
      const ks = Object.keys(d).filter(k => k !== '_rav'), L = await Promise.all(ks.map(k => get(`/ygb/${k}.json`))); if (L.some(l => !l)) return [];
      return ks.map((k, n) => { const y = k.startsWith('yerushalmi-');
        return { id: k, name: d[k][0], dir: 'Rabbi Bechhofer - ' + k, group: y ? T('Yerushalmi', 'ירושלמי') : T('Tosefta', 'תוספתא'),
          items: L[n].map((i, m) => ({ id: m, label: i[0], url: 'https://archive.org/download/' + encodeURI(i[1]), kb: i[5], file: y ? i[1].split('/').pop().replace('.mp3', ' ' + i[0].replace(/ \(.*/, '').replace(/[\\/:*?<>|]/g, '') + '.mp3') : i[1].split('/').pop() })) }; });
    }
  }, {
    id: 'halachos', speaker: ['Rabbi Yitzhak Grossman', 'הרב יצחק גרוסמן'], area: ['Halachos of the Daf (English)', 'הלכות הדף (באנגלית)'],
    credit: 'Halachos of the Daf, Rabbi Yitzhak Grossman, Greater Washington Community Kollel. Source: archive.org\r\nLicense: CC BY-NC-ND 4.0 (https://creativecommons.org/licenses/by-nc-nd/4.0/), two recordings CC BY-ND 4.0: pass them on free of charge, unchanged, with the name.\r\n',
    async load() {
      const d = await fetch('/halachos-daf.json').then(r => r.json()).catch(() => null); if (!d) return [];
      return Object.entries(d).map(([k, l]) => { const e = k.slice(6), name = e[0].toUpperCase() + e.slice(1); return { id: k, name, dir: 'Halachos of the Daf - ' + name, group: T('Gemara', 'גמרא'),
        items: l.map((x, n) => ({ id: n, label: x[0], url: x[1], kb: x[4], file: decodeURIComponent(x[1].split('/').pop()) })) }; });
    }
  }, {
    id: 'yg', speaker: ['Rabbi Yitzhak Grossman', 'הרב יצחק גרוסמן'], area: ['Parashah, Yehoshua, haburos, responsa (English)', 'פרשה, יהושע, חבורות, שו״ת (באנגלית)'],
    credit: 'Shiurim of Rabbi Yitzhak Grossman. Source: archive.org. Each file name ends with the name of the recording on archive.org, where its item page is found.\r\nEach recording has its own license, written on its item page: CC BY-NC-ND 4.0 (https://creativecommons.org/licenses/by-nc-nd/4.0/), CC BY-NC-ND 3.0 (https://creativecommons.org/licenses/by-nc-nd/3.0/), a few CC BY-ND (https://creativecommons.org/licenses/by-nd/4.0/).\r\nPass them on free of charge, unchanged, with his name, the source and the license.\r\n',
    async load() {
      const get = u => fetch(u).then(r => r.ok ? r.json() : null).catch(() => null), [x, d] = await Promise.all([get('/yg/all.json'), get('/yg/index.json')]); if (!x || !d) return [];
      const G = { parashah: ['Parashah', 'פרשה'], yehoshua: ['Yehoshua', 'יהושע'], gemara: ['Gemara', 'גמרא'], haburah: ['Haburah', 'חבורות'], responsa: ['Responsa', 'שו״ת'], other: ['Other subjects', 'נושאים נוספים'] }, books = new Map();
      for (const r of x) { const [title, item, file, date, , , kb, kind, work] = r, id = kind + (work ? '-' + work : ''), g = T(...G[kind]);
        if (!books.has(id)) books.set(id, { id, name: work ? d[work][0] : g, dir: ('Rabbi Y Grossman - ' + G[kind][0] + (work ? ' - ' + work : '')), group: g, items: [] });
        books.get(id).items.push({ id: item, label: `${title}${date && !title.includes(date) ? ` (${date})` : ''}`, url: `https://archive.org/download/${item}/${encodeURIComponent(file)}`, kb, file: `${title.replace(/[\\/:*?"<>|]/g, '').slice(0, 80).trim()} - ${file.replace(/\.mp3$/i, '').slice(-60)}.mp3` }); }
      return Object.keys(G).flatMap(k => [...books.values()].filter(b => b.id === k || b.id.startsWith(k + '-')));
    }
  }];
  const size = kb => kb > 1048576 ? (kb / 1048576).toFixed(1) + ' GB' : Math.max(1, Math.round(kb / 1024)) + ' MB';
  // ---- small ZIP writer (stored, no compression: MP3 does not get smaller)
  const CT = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  const crc = u => { let c = 0xFFFFFFFF; for (let i = 0; i < u.length; i++) c = CT[(c ^ u[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };
  function zipper() {
    const parts = [], dir = []; let off = 0, n = 0;
    const head = (sig, name, c, len, at) => { const cen = sig === 0x02014b50, b = new DataView(new ArrayBuffer(cen ? 46 : 30)); let p = 0; const u16 = v => { b.setUint16(p, v, true); p += 2; }, u32 = v => { b.setUint32(p, v, true); p += 4; };
      u32(sig); if (cen) u16(20); u16(20); u16(0x0800); u16(0); u16(0); u16(0x5C21); u32(c); u32(len); u32(len); u16(name.length); u16(0); if (cen) { u16(0); u16(0); u16(0); u32(0); u32(at); } return new Uint8Array(b.buffer); };
    return {
      get bytes() { return off; }, get count() { return n; },
      add(path, u) { const nm = new TextEncoder().encode(path), c = crc(u); parts.push(head(0x04034b50, nm, c, u.length), nm, new Blob([u])); dir.push(head(0x02014b50, nm, c, u.length, off), nm); off += 30 + nm.length + u.length; n++; },
      blob() { const cl = dir.reduce((a, x) => a + x.length, 0), b = new DataView(new ArrayBuffer(22)); b.setUint32(0, 0x06054b50, true); b.setUint16(8, n, true); b.setUint16(10, n, true); b.setUint32(12, cl, true); b.setUint32(16, off, true); return new Blob([...parts, ...dir, b.buffer], { type: 'application/zip' }); }
    };
  }
  const wait = ms => new Promise(r => setTimeout(r, ms));
  let JOB = null;
  async function grab(url, job) { let err; for (let k = 0; k < 4; k++) { if (job.stop) throw new Error('stopped'); try { const r = await fetch(url, { signal: job.ac.signal }); if (!r.ok) throw new Error('HTTP ' + r.status); const u = new Uint8Array(await r.arrayBuffer()); const want = +r.headers.get('content-length'); if (want && u.length !== want && !r.headers.get('content-encoding')) throw new Error('cut off'); return u; } catch (e) { err = e; if (job.stop) throw e; await wait(1500 * (k + 1)); } } throw err; }
  async function run(job, list, credit, show) { // list: [{dir, file, url, kb}]
    const zipMode = !job.folder, LIMIT = /Mobi|Android|iPhone|iPad/.test(navigator.userAgent) ? 150e6 : 400e6; let z = zipMode && zipper(), part = 1, next = 0; const dirs = {};
    const save = last => { if (!z.count) return; z.add('README.txt', new TextEncoder().encode(credit)); const a = document.createElement('a'), u = URL.createObjectURL(z.blob()); a.href = u; a.download = `shiurim${part > 1 || !last ? '-' + part : ''}.zip`; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 120000); part++; z = zipper(); };
    if (job.folder) { const f = await job.folder.getFileHandle('README.txt', { create: true }), w = await f.createWritable(); await w.write(credit); await w.close(); }
    const worker = async () => {
      while (next < list.length && !job.stop) {
        const x = list[next++];
        try {
          if (job.folder) {
            const d = dirs[x.dir] || (dirs[x.dir] = job.folder.getDirectoryHandle(x.dir, { create: true })), D = await d;
            const old = await D.getFileHandle(x.file).then(h => h.getFile()).catch(() => null);
            if (old && Math.abs(old.size / 1024 - x.kb) <= 1) job.skipped++;
            else { const u = await grab(x.url, job), w = await (await D.getFileHandle(x.file, { create: true })).createWritable(); await w.write(u); await w.close(); }
          } else { const u = await grab(x.url, job); if (z.count && z.bytes + u.length > LIMIT) save(false); z.add(x.dir + '/' + x.file, u); }
          job.done++; job.kb += x.kb;
        } catch (e) { if (job.stop) break; if (e && (e.name === 'QuotaExceededError' || e.name === 'NotAllowedError')) { job.fatal = e.name === 'QuotaExceededError' ? T('The disk is full.', 'הדיסק מלא.') : T('The browser has no permission to write to this folder.', 'לדפדפן אין הרשאה לכתוב בתיקייה.'); job.stop = true; break; } job.failed.push(x); }
        show();
      }
    };
    await Promise.all([1, 2, 3].map(worker)); if (zipMode) save(true);
  }
  window.shiurDownloadPage = async function (pre) {
    const app = document.getElementById('app'); app.innerHTML = '…'; const canDir = !!window.showDirectoryPicker;
    let sr = SERIES[0], books = await sr.load();
    if (!location.hash.startsWith('#/shiurim-download')) return;
    if (!books.length) { app.innerHTML = `<div class="card">${T('The list could not be loaded. Please try again.', 'הרשימה לא נטענה. נסו שוב.')}</div>`; return; }
    const draw = () => {
      const groups = [...new Set(books.map(b => b.group))];
      app.innerHTML = `<div class="card"><p><a href="#/shiurim">← ${T('Shiurim', 'שיעורים')}</a></p><h2 style="margin:0 0 4px">⬇ ${T('Download many shiurim at once', 'הורדת הרבה שיעורים בבת אחת')}</h2>
        <p class="mut">${canDir ? T('The files go straight into a folder that you choose, for example on a memory card. If you stop, start again with the same folder: files that are there already are skipped.', 'הקבצים נשמרים ישר בתיקייה שתבחרו, למשל בכרטיס זיכרון. אם עצרתם, התחילו שוב עם אותה תיקייה: קבצים שכבר נמצאים בה לא יורדים שוב.') : T('This browser saves ZIP files, in parts. For a very large download, use Chrome or Edge on a computer: there the files go straight into a folder.', 'בדפדפן הזה יישמרו קובצי ZIP, בחלקים. להורדה גדולה מאוד השתמשו ב־Chrome או Edge במחשב: שם הקבצים נשמרים ישר בתיקייה.')}</p>
        <label>${T('Speaker', 'מגיד השיעור')} <select id="sdsp">${SERIES.map(s => `<option value="${s.id}" ${s === sr ? 'selected' : ''}>${esc(T(...s.speaker))} · ${esc(T(...s.area))}</option>`).join('')}</select></label>
        <div class="row" style="flex-wrap:wrap;margin:10px 0"><button class="ghost sm" data-all="1">${T('Select everything', 'בחירת הכול')}</button><button class="ghost sm" data-all="0">${T('Clear', 'ניקוי')}</button></div>
        ${groups.map(g => `<fieldset style="border:1px solid var(--line,#ccc);border-radius:10px;margin:0 0 10px;padding:8px 12px"><legend><label><input type="checkbox" data-g="${esc(g)}"> <b>${esc(g)}</b></label></legend><div style="display:flex;flex-wrap:wrap;gap:4px 16px">${books.filter(b => b.group === g).map(b => `<label><input type="checkbox" data-b="${esc(b.id)}" ${b.id === pre ? 'checked' : ''}> ${esc(b.name)}</label>`).join('')}</div></fieldset>`).join('')}
        <div id="sdrange" class="row" style="flex-wrap:wrap;display:none" hidden></div>
        <p id="sdsum" role="status" style="font-weight:600"></p>
        <div class="row"><button id="sdgo">${T('Download', 'הורדה')}</button><button id="sdstop" class="ghost" hidden>${T('Stop', 'עצירה')}</button></div>
        <progress id="sdbar" max="1" value="0" style="width:100%;margin-top:10px" hidden></progress><p id="sdmsg" role="status"></p></div>`;
      const $ = s => app.querySelector(s), $$ = s => [...app.querySelectorAll(s)]; let rangeOf = null;
      const chosen = () => { const on = new Set($$('[data-b]:checked').map(x => x.dataset.b)), out = []; for (const b of books) if (on.has(b.id)) { let it = b.items; if (on.size === 1) { const a = +$('#sdfrom').value, z = +$('#sdto').value; it = it.slice(Math.min(a, z), Math.max(a, z) + 1); } for (const x of it) out.push({ ...x, dir: b.dir }); } return out; };
      const sum = () => {
        const on = $$('[data-b]:checked'), one = on.length === 1 ? on[0].dataset.b : null;
        if (one !== rangeOf) { rangeOf = one; $('#sdrange').hidden = !one; $('#sdrange').style.display = one ? '' : 'none'; if (one) { const b = books.find(b => b.id === one), o = sel => b.items.map((x, i) => `<option value="${i}" ${i === sel ? 'selected' : ''}>${esc(x.label)}</option>`).join(''); $('#sdrange').innerHTML = `<label>${T('From', 'מ')} <select id="sdfrom">${o(0)}</select></label><label>${T('to', 'עד')} <select id="sdto">${o(b.items.length - 1)}</select></label>`; $('#sdfrom').onchange = $('#sdto').onchange = sum; } }
        for (const g of $$('[data-g]')) { const c = books.filter(b => b.group === g.dataset.g).map(b => $(`[data-b="${b.id}"]`).checked); g.checked = c.every(Boolean); g.indeterminate = !g.checked && c.some(Boolean); }
        const l = chosen(), kb = l.reduce((a, x) => a + x.kb, 0); $('#sdsum').textContent = l.length ? `${l.length.toLocaleString()} ${T('files', 'קבצים')} · ${size(kb)}` : T('Choose what to download.', 'בחרו מה להוריד.'); $('#sdgo').disabled = !l.length || !!JOB;
      };
      $('#sdsp').onchange = async e => { sr = SERIES.find(s => s.id === e.target.value); books = await sr.load(); pre = ''; draw(); };
      $$('[data-b]').forEach(x => x.onchange = sum); $$('[data-g]').forEach(g => g.onchange = () => { for (const b of books) if (b.group === g.dataset.g) $(`[data-b="${b.id}"]`).checked = g.checked; sum(); });
      $$('[data-all]').forEach(b => b.onclick = () => { $$('[data-b]').forEach(x => x.checked = b.dataset.all === '1'); sum(); });
      $('#sdstop').onclick = () => { if (JOB) { JOB.stop = true; JOB.ac.abort(); } };
      $('#sdgo').onclick = async () => {
        const list = chosen(); if (!list.length || JOB) return; let folder = null;
        if (canDir) { try { folder = await window.showDirectoryPicker({ mode: 'readwrite', id: 'shiurim' }); } catch (e) { if (e.name === 'AbortError') return; } }
        const job = JOB = { folder, ac: new AbortController(), done: 0, skipped: 0, kb: 0, failed: [], stop: false }, all = list.reduce((a, x) => a + x.kb, 0), t0 = Date.now();
        const el = s => document.querySelector(s); el('#sdgo').disabled = true; el('#sdstop').hidden = false; el('#sdbar').hidden = false;
        const show = () => { if (!el('#sdbar')) return; el('#sdbar').value = job.kb / all; const left = job.kb ? (Date.now() - t0) / job.kb * (all - job.kb) / 60000 : 0; el('#sdmsg').textContent = `${job.done} / ${list.length} · ${size(job.kb)} / ${size(all)}${job.done > job.skipped + 2 ? ` · ${T('about', 'עוד כ־')} ${Math.max(1, Math.round(left))} ${T('min left', 'דקות')}` : ''}${job.failed.length ? ` · ${T('failed', 'נכשלו')}: ${job.failed.length}` : ''}`; };
        const leave = e => { e.preventDefault(); }; addEventListener('beforeunload', leave); show();
        try { await run(job, list, sr.credit, show); } catch (e) { job.fatal = e.message; }
        removeEventListener('beforeunload', leave); JOB = null; if (!el('#sdmsg')) { if (window.toast) window.toast(T('The download has ended.', 'ההורדה הסתיימה.')); return; }
        el('#sdstop').hidden = true; el('#sdgo').disabled = false;
        el('#sdmsg').textContent = `${job.fatal ? job.fatal + ' ' : ''}${job.stop ? T('Stopped.', 'נעצר.') : job.failed.length ? T('Ended, but some files are missing', 'הסתיים, אבל חסרים קבצים') + ': ' + job.failed.slice(0, 8).map(x => x.file).join(', ') + (job.failed.length > 8 ? ' …' : '') + '. ' + (folder ? T('Press Download again and choose the same folder to complete them.', 'לחצו שוב על הורדה ובחרו את אותה תיקייה כדי להשלים.') : T('Choose only these and download again.', 'בחרו רק אותם והורידו שוב.')) : T('Done.', 'הסתיים.')} ${job.done} / ${list.length} ${T('files', 'קבצים')}${job.skipped ? ` (${job.skipped} ${T('were there already', 'כבר היו שם')})` : ''}`;
      };
      sum();
      if (JOB) document.querySelector('#sdmsg').textContent = T('Another download is still running.', 'הורדה אחרת עדיין פועלת.');
    };
    draw();
  };
})();
