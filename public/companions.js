// Mefarshim that the library holds as SEPARATE books (Beit Yosef, Bach, Shach, Magen Avraham ...) shown on the page of the sefer they explain.
// Nothing is copied: the reader loads the matching siman of the separate book and adds it to the page as one more mefaresh.
// Sections are matched by siman number and part name only. A book without a matching siman adds nothing.
const COMPANIONS = (() => {
  const PART = { oc: /^(orach chayim|אורח חיים)/i, yd: /^(yoreh de['’]?ah|יורה דעה)/i, eh: /^(even ha['’]?ezer|אבן העזר)/i, cm: /^(choshen mishpat|חושן משפט)/i };
  const tail = { 'orach-chayim': 'oc', 'yoreh-de-ah': 'yd', 'even-haezer': 'eh', 'choshen-mishpat': 'cm' };
  const SA = p => '-on-shulchan-arukh-' + p;
  // who, Hebrew name, book id, and part (only for books that hold several parts in one)
  const T = {
    'halakhah-tur-': Object.fromEntries(['oc', 'yd', 'eh', 'cm'].map(p => [p, [['Beit Yosef', 'בית יוסף', 'halakhah-beit-yosef', 1], ['Bach', 'ב״ח', 'halakhah-bach', 1], ['Darkhei Moshe', 'דרכי משה', 'halakhah-darkhei-moshe', 1], ['Drisha', 'דרישה', 'halakhah-drisha', 1], ['Prisha', 'פרישה', 'halakhah-prisha', 1]]])),
    'halakhah-shulchan-arukh-': {
      oc: [['Magen Avraham', 'מגן אברהם', 'halakhah-magen-avraham'], ['Mishnah Berurah', 'משנה ברורה', 'halakhah-mishnah-berurah'], ['Machatzit HaShekel', 'מחצית השקל', 'halakhah-machatzit-hashekel-on-orach-chayim'], ['Netiv Chayim', 'נתיב חיים', 'halakhah-netiv-chayim' + SA('orach-chayim')]],
      yd: [['Siftei Kohen', 'ש״ך', 'halakhah-siftei-kohen' + SA('yoreh-de-ah')], ['Kereti', 'כרתי', 'halakhah-kereti' + SA('yoreh-de-ah')], ['Yad Avraham', 'יד אברהם', 'halakhah-yad-avraham' + SA('yoreh-deah')]],
      eh: [['Beit Shmuel', 'בית שמואל', 'halakhah-beit-shmuel'], ['Chelkat Mechokek', 'חלקת מחוקק', 'halakhah-chelkat-mechokek'], ['Chokhmat Shlomo', 'חכמת שלמה', 'halakhah-chokhmat-shlomo' + SA('even-haezer')]],
      cm: [['Siftei Kohen', 'ש״ך', 'halakhah-siftei-kohen' + SA('choshen-mishpat')], ['Netivot HaMishpat, Beurim', 'נתיבות המשפט, ביאורים', 'halakhah-netivot-hamishpat-beurim' + SA('choshen-mishpat')], ['Pitchei Teshuva', 'פתחי תשובה', 'halakhah-pitchei-teshuva' + SA('choshen-mishpat')], ['Chatam Sofer', 'חתם סופר', 'halakhah-chatam-sofer' + SA('choshen-mishpat')]] }
  };
  const FIXED = { 'midrash-bereshit-rabbah': [['Etz Yosef', 'עץ יוסף', 'midrash-etz-yosef-on-bereishit-rabbah']] };
  // mefarshim of the Rambam that are separate books: <who>-on-mishneh-torah-<laws>; every comment carries its halakhah (field "at")
  const RAMBAM = [['Maggid Mishneh', 'מגיד משנה', 'maggid-mishneh'], ['Kessef Mishneh', 'כסף משנה', 'kessef-mishneh'], ['Lechem Mishneh', 'לחם משנה', 'lechem-mishneh'], ["Hasagot HaRa'avad", 'השגות הראב״ד', 'hasagot-hara-avad'], ['Peirush', 'פירוש', 'peirush']];
  const NAMES = {}; for (const [w, he] of RAMBAM) NAMES[w] = he; for (const f of Object.values(T)) for (const l of Object.values(f)) for (const [w, he] of l) NAMES[w] = he; for (const l of Object.values(FIXED)) for (const [w, he] of l) NAMES[w] = he;

  // the Gra on Nach (Aderet Eliyahu): a section per perek, every comment carries its pasuk (field "at")
  for (const b of ['joshua', 'i-samuel', 'ii-samuel', 'i-kings', 'ezekiel', 'hosea', 'jonah', 'nahum', 'habakkuk', 'job', 'i-chronicles', 'ii-chronicles']) FIXED['tanakh-' + b] = [['Aderet Eliyahu', 'אדרת אליהו', 'tanakh-aderet-eliyahu-on-' + b]];
  for (const l of Object.values(FIXED)) for (const [w, he] of l) NAMES[w] = he;
  const raw = (W, s) => { const r = W.secLabels && W.secLabels[s] != null ? String(W.secLabels[s]) : s; return r.trim(); };
  const num = r => { const m = /^0*(\d+)$/.exec(r); return m ? +m[1] : null; };
  function findSec(C, n, part) {
    for (const s of C.secs) { const r = raw(C, s); if (part) { const m = PART[part].exec(r); if (m && num(r.slice(m[0].length).trim()) === n) return s; } else if (num(r) === n) return s; }
    return null;
  }
  function plan(work, sec) {
    const W = WORKS[work], n = W && num(raw(W, sec)); if (!n) return [];
    let list = FIXED[work] || null, part = null;
    const mt = /^halakhah-mishneh-torah-(.+)$/.exec(work); if (mt) list = RAMBAM.map(([w, he, s]) => [w, he, `halakhah-${s}-on-mishneh-torah-${mt[1]}`]);
    if (!list) for (const [pre, parts] of Object.entries(T)) if (work.startsWith(pre)) { part = tail[work.slice(pre.length)]; list = part && parts[part]; }
    return (list || []).map(([who, he, id, multi]) => { const C = WORKS[id], s = C && findSec(C, n, multi ? part : null); return s ? { who, he, id, sec: s } : null; }).filter(Boolean);
  }
  // line of the base text that a comment quotes: its bold opening words, kept in order. No clear match -> 0 = "the whole page"
  function place(segments, items) {
    if (segments.length === 1) return items.map(() => segments[0].idx);
    const plain = h => ' ' + hnorm(h).split(' ').filter(Boolean).map(stripPre).join(' ') + ' ', base = segments.map(s => plain(s.he));
    let from = 0;
    return items.map(he => {
      const m = /<b[^>]*>([\s\S]*?)<\/b>/i.exec(he.slice(0, 400)); if (!m) return 0;
      const w = hnorm(m[1]).split(' ').filter(x => x && !/^(וכו|וגו|כו)$/.test(x)).map(stripPre); if (!w.length) return 0;
      for (let len = Math.min(w.length, 6); len >= Math.min(2, w.length); len--) {
        const q = ' ' + w.slice(0, len).join(' ') + ' ', hits = base.map((b, i) => b.includes(q) ? i : -1).filter(i => i >= 0);
        const next = hits.filter(i => i >= from); if (next.length && (len > 1 || hits.length === 1)) { from = next[0]; return segments[from].idx; }
        if (hits.length === 1) return segments[hits[0]].idx;
      }
      return 0;
    });
  }
  async function add(work, sec, data) {
    const P = plan(work, sec); if (!P.length) return;
    const have = new Set(data.comments.map(c => c.who));
    const got = await Promise.all(P.filter(p => !have.has(p.who)).map(p => fetch(`/api/section?work=${p.id}&sec=${encodeURIComponent(p.sec)}`).then(r => r.ok ? r.json() : null).then(j => j && { p, j }).catch(() => null)));
    for (const x of got) {
      if (!x) continue; const list = x.j.segments.map(s => s.he), at = Array.isArray(x.j.at) && x.j.at.length === list.length ? x.j.at.map(n => data.segments.some(s => s.idx === n) ? n : 0) : place(data.segments, list);
      let pos = data.segments[0] ? data.segments[0].idx : 0;   // unmatched comments keep their printed order on the page but stay tied to no line
      list.forEach((he, i) => { if (at[i]) pos = at[i]; data.comments.push({ idx: at[i], pos, who: x.p.who, n: i + 1, he, from: x.p.id }); });
      if (data.sources && x.j.sources) data.sources.commentary.push({ who: x.p.who, title: x.p.who, version: x.j.sources.text.version, license: x.j.sources.text.license, source: x.j.sources.text.source });
    }
  }
  // ---- seforim numbered by printed page (Dicta library), tied by computer to the daf / siman / perek: a list under the text, each opens in place
  const L = (en, he) => (lang === 'he' ? he : en), page = (id, p) => fetch(`/api/section?work=${id}&sec=${encodeURIComponent(p)}`).then(r => { if (!r.ok) throw new Error('load'); return r.json(); });
  function toLine(n) { const q = $(`.sg[data-idx="${n}"]`); if (!q) return; $$('.chpt').forEach(x => x.classList.toggle('chpt', false)); q.classList.add('chpt'); q.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
  function piece(id, [, p, a, b, line], segs) {
    const e = h('<div class="tiec he" dir="rtl"></div>');
    if (line) { const g = h(`<button type="button" class="ghost sm">${L('Line', 'שורה')} ${line}</button>`); g.onclick = () => toLine(line); e.append(g); }
    segs.slice(a, b + 1).forEach(s => { const q = document.createElement('p'); q.textContent = String(s.he).replace(/^[\s:]+/, ''); e.append(q); });
    e.append(h(`<a href="#/read/${id}/${encodeURIComponent(p)}">${L('Open in the sefer, page', 'פתיחה בספר, עמוד')} ${esc(p)}</a>`)); return e;
  }
  async function tie(work, sec) {
    let j = null; try { const r = await fetch(`/api/tie?work=${work}&sec=${encodeURIComponent(sec)}`); if (r.ok) j = await r.json(); } catch { }
    if (!j || !j.list || !j.list.length || !S || S.work !== work || S.sec !== sec || !$('#rmain') || $('#tie')) return;
    const ok = new Set(LIB().map(x => x[0])), by = new Map(); for (const x of j.list) if (ok.has(x[0])) by.set(x[0], [...(by.get(x[0]) || []), x]); if (!by.size) return;
    const el = h(`<section id="tie" class="card"><h2>${L('More mefarshim on this page', 'עוד מפרשים על הדף')} <span class="mut">(${by.size})</span></h2><p class="mut">${L('Read from the print and placed here by a computer. Expect some wrong words, and at times a place that is a page off.', 'נקראו מהדפוס והוצמדו לכאן על ידי מחשב. ייתכנו מילים שגויות, ולפעמים מקום שזז בדף.')}</p><div class="tiel"></div></section>`);
    const sure = l => l.filter(x => x[4]).length;
    for (const [id, l] of [...by].sort((a, b) => sure(b[1]) - sure(a[1]))) {
      const d = h(`<details><summary><b class="he">${esc(WORKS[id].he)}</b></summary><div class="tieb"></div></details>`), box = $('.tieb', d);
      d.ontoggle = async () => {
        if (!d.open || box.dataset.on) return; box.dataset.on = '1'; box.textContent = '…';
        try { const pages = [...new Set(l.map(x => x[1]))], got = new Map(await Promise.all(pages.map(async p => [p, (await page(id, p)).segments]))); box.textContent = ''; l.forEach(x => box.append(piece(id, x, got.get(x[1])))); }
        catch { box.textContent = L('Could not load. Close and open to try again.', 'לא נטען. סגרו ופתחו לניסיון נוסף.'); box.dataset.on = ''; }
      };
      $('.tiel', el).append(d);
    }
    $('#rmain').append(el);
  }
  return { add, plan, place, tie, NAMES };
})();
