// Editions of one sefer on one page: the reader sees one edition, and a script (not AI) marks where the other one differs.
// Three kinds: a large difference (a clear mark that opens both texts side by side), a small one (* with a note), spelling only (hidden behind a button).
// It never says which text is right. The comparing part has no DOM, so it can be tested in node.
const EDITIONS = (() => {
  // the pairs that are switched on; both sides show the same marks
  const PAIRS = [
    { a: 'mishnah-berakhot', b: 'mishnah-kaufmann-berakhot', an: 'נוסח הדפוס', bn: 'כתב יד קאופמן', ae: 'printed text', be: 'Kaufmann manuscript' },
  ];
  const BIG = 4;          // this many words added, missing or replaced in one place = a large difference
  const TOO_FAR = 0.45;   // fewer equal words than this: the texts differ too much for notes
  const FIN = { 'ם': 'מ', 'ן': 'נ', 'ץ': 'צ', 'ף': 'פ', 'ך': 'כ' };
  const bare = w => w.replace(/[\u0591-\u05bd\u05bf-\u05c7]/g, '').replace(/[^א-ת]/g, '');
  // the written forms of the Names count as one word: editions change them, the text does not differ there
  const NAME = /^([ולבכמש]{0,2})(ה|ד|יי|ייי|אדנות)$/;
  // same word in another spelling: vowel letters, final nun or mem, final alef or he
  const norm = w => {
    const p = w.replace(/[\u0591-\u05bd\u05bf-\u05c7]/g, '').replace(/[^א-ת'׳]/g, '');
    let x = bare(w); const nm = x.match(NAME);
    if (nm && (x.length > 2 + nm[1].length || nm[2] === 'יי' || /['׳]/.test(p))) return nm[1] + '#';
    if (/^ה?צבקות$|^ה?צבאות$/.test(x)) return '##';
    if (/^ר['׳]?$/.test(p) || x === 'רבי') return 'רב';
    if (x === 'רבן') return 'רבנ';
    if (x.length > 3) x = x[0] + x.slice(1).replace(/[וי]/g, '');
    x = x.replace(/[םןץףך]/g, c => FIN[c]);
    return x.length > 2 ? x.replace(/נ$/, 'מ').replace(/א$/, 'ה') : x;
  };
  // words of a page, numbered the way the page numbers them (wrapWords in app.js): split at spaces and tags, from 0 in every segment.
  // What stands in round brackets (chapter and verse, paragraph letters) is not part of the text and is left out.
  function words(segs) {
    const out = [];
    for (const s of segs) {
      let open = false;
      String(s.he || '').replace(/<[^>]*>/g, ' ').replace(/&nbsp;/g, ' ').replace(/&quot;/g, '"').replace(/&amp;/g, '&').split(/\s+/).filter(Boolean).forEach((t, w) => {
        const was = open; if (t.includes('(')) open = true; const skip = was || open; if (t.includes(')')) open = false;
        if (!skip && bare(t)) out.push({ idx: s.idx, w, t, n: norm(t) });
      });
    }
    return out;
  }
  function lev(a, b) { let p = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { const q = [i]; for (let j = 1; j <= b.length; j++) q[j] = Math.min(q[j - 1] + 1, p[j] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); p = q; } return p[b.length]; }
  // longest common run of words; returns the places where the two texts part: [from a, to a, from b, to b]
  function diff(A, B) {
    const n = A.length, m = B.length, L = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
    for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) L[i][j] = A[i].n === B[j].n ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
    const out = []; let i = 0, j = 0, same = 0;
    while (i < n || j < m) {
      if (i < n && j < m && A[i].n === B[j].n) { i++; j++; same++; continue; }
      const i0 = i, j0 = j;
      while ((i < n || j < m) && !(i < n && j < m && A[i].n === B[j].n)) { if (j >= m || (i < n && L[i + 1][j] >= L[i][j + 1])) i++; else j++; }
      out.push([i0, i, j0, j]);
    }
    return { out, same };
  }
  const join = (l, f) => l.map(f).join('');
  const skel = w => { const x = bare(w); return (x[0] || '') + x.slice(1).replace(/[אהוי]/g, '').replace(/[םןץףך]/g, c => FIN[c]).replace(/נ$/, 'מ'); };
  // two words that differ in writing or light grammar only: vowel letters, the ending, or a vav or he before the word
  const near = (v, w) => {
    const a = bare(v.t), b = bare(w.t), l = Math.min(a.length, b.length);
    if (['ו', 'ה'].some(p => a === p + b || b === p + a)) return true;
    if (v.n[0] === '#' || w.n[0] === '#') return false;
    if (skel(v.t) === skel(w.t) && l >= 2 && (a.length !== b.length || l > 3)) return true;
    return l >= 4 && lev(v.n, w.n) <= 1 && a.slice(0, -1) === b.slice(0, -1);
  };
  function kind(x, y, n) {
    if (join(x, w => w.n) === join(y, w => w.n) || join(x, w => bare(w.t)) === join(y, w => bare(w.t)) || (x.length && y.length && join(x, w => skel(w.t)) === join(y, w => skel(w.t)))) return 'spell';
    if ((n || Math.max(x.length, y.length)) >= BIG) return 'big';
    return x.length === y.length && x.every((w, i) => near(w, y[i])) ? 'spell' : 'small';
  }
  function compare(segA, segB) {
    const A = words(segA), B = words(segB), { out, same } = diff(A, B);
    if (!A.length || !B.length || same / Math.min(A.length, B.length) < TOO_FAR) return { far: true, list: [], A, B };
    // places with at most one equal word between them are one place; a place with only spelling stays by itself
    const m = [], kd = d => kind(A.slice(d[0], d[1]), B.slice(d[2], d[3]));
    for (const d of out) {
      const p = m[m.length - 1], k = kd(d), n = Math.max(d[1] - d[0], d[3] - d[2]);
      if (p && p.k !== 'spell' && k !== 'spell' && d[0] - p.d[1] <= 1) { p.d[1] = d[1]; p.d[3] = d[3]; p.n += n; p.k = kind(A.slice(p.d[0], p.d[1]), B.slice(p.d[2], p.d[3]), p.n); } else m.push({ d: [...d], k, n });
    }
    const list = m.map(({ d: [i, j, k, l], k: kd }) => ({ kind: kd, i, j, k, l, a: A.slice(i, j).map(w => w.t).join(' '), b: B.slice(k, l).map(w => w.t).join(' ') }));
    return { far: false, list, A, B };
  }

  // ---------- the page
  let D = null; // what is known about the section that is open
  const pair = w => PAIRS.find(p => p.a === w || p.b === w), he = () => lang === 'he';
  const names = work => { const p = pair(work), A = p.a === work; return { other: A ? p.b : p.a, me: A ? p.an : p.bn, meE: A ? p.ae : p.be, to: A ? p.bn : p.an, toE: A ? p.be : p.ae }; };
  const on = () => pref.get('ed', true), spell = () => pref.get('edsp', false);
  async function load(work, sec, data) {
    D = null; const p = pair(work); if (!p) return;
    const N = names(work); if (!WORKS[N.other] || !WORKS[N.other].secs.includes(sec)) return;
    const d = D = { work, sec, N, res: null };
    const get = api(`/section?work=${N.other}&sec=${encodeURIComponent(sec)}`).then(j => { if (D === d) d.res = compare(data.segments, j.segments); return true; }).catch(() => false);
    // the page does not wait long for the other edition; when it comes late the marks are added afterwards
    const fast = await Promise.race([get, new Promise(r => setTimeout(() => r(null), 1200))]);
    if (fast === null) get.then(ok => { if (ok && D === d && S && S.work === work && S.sec === sec) renderText().then(paintHighlights); });
  }
  const here = () => D && S && D.work === S.work && D.sec === S.sec;
  const shown = () => here() && on() && D.res && !D.res.far ? D.res.list.map((d, n) => ({ ...d, n })).filter(d => d.kind !== 'spell' || spell()) : [];
  const text = d => d.b ? (d.a ? d.b : (he() ? 'נוסף: ' : 'added: ') + d.b) : (he() ? 'חסר: ' : 'missing: ') + d.a;
  // called for every segment while the page is drawn: puts the marks behind the words they belong to
  function mark(idx, html) {
    const l = shown().filter(d => { const w = D.res.A[d.j > d.i ? d.j - 1 : Math.max(0, d.i - 1)]; return w.idx === idx; }); if (!l.length) return html;
    const box = document.createElement('div'); box.innerHTML = html;
    for (const d of l) {
      const A = D.res.A, first = d.j === d.i && d.i === 0, w = $(`.w[data-w="${A[d.j > d.i ? d.j - 1 : Math.max(0, d.i - 1)].w}"]`, box); if (!w) continue;
      const lab = d.kind === 'big' ? (he() ? 'שינוי משמעותי במהדורת ' + D.N.to : 'Major difference in the ' + D.N.toE) : (he() ? 'במהדורת ' + D.N.to : 'In the ' + D.N.toE) + ': ' + text(d);
      const b = h(d.kind === 'big' ? `<button type="button" class="edbig" data-ed="${d.n}" title="${esc(lab)}">◆ שינוי משמעותי במהדורת ${esc(D.N.to)}</button>` : `<button type="button" class="edn${d.kind === 'spell' ? ' edsp' : ''}" data-ed="${d.n}" title="${esc(lab)}" aria-label="${esc(lab)}">*</button>`);
      first ? w.before(b) : w.after(b);
    }
    return box.innerHTML;
  }
  const side = (W, i, j) => { const a = Math.max(0, i - 9), z = Math.min(W.length, j + 9), t = (x, y) => W.slice(x, y).map(w => esc(stripT(w.t))).join(' '); return `${a ? '… ' : ''}${t(a, i)} ${j > i ? `<mark>${t(i, j)}</mark>` : `<span class="edgap" title="${he() ? 'חסר כאן' : 'missing here'}">[—]</span>`} ${t(j, z)}${z < W.length ? ' …' : ''}`; };
  function open(n) {
    const d = D.res.list[n], N = D.N, big = d.kind === 'big'; if (!d) return;
    const m = modal(`<h3>${big ? (he() ? 'שינוי משמעותי במהדורת ' + N.to : 'Major difference · ' + N.toE) : (he() ? 'במהדורת ' + N.to : 'In the ' + N.toE)}</h3>
      <div class="edcmp"><section><h4>${he() ? N.me : esc(N.meE)}</h4><div class="he" dir="rtl">${side(D.res.A, d.i, d.j)}</div></section><section><h4>${he() ? N.to : esc(N.toE)}</h4><div class="he" dir="rtl">${side(D.res.B, d.k, d.l)}</div></section></div>
      <p class="mut">${he() ? 'ההשוואה נעשית במחשב, בלי הכרעה איזה נוסח נכון.' : 'Compared by a program. It does not say which text is right.'}</p><div class="row"><a class="ghost btnlink" href="#/read/${N.other}/${encodeURIComponent(D.sec)}">${he() ? 'פתיחת מהדורת ' + N.to : 'Open the ' + esc(N.toE)}</a><button id="edx">${he() ? 'סגירה' : 'Close'}</button></div>`);
    $('#edx', m).onclick = closeModal; $('a', m).onclick = () => closeModal();
  }
  // the bar over the text (choice of edition, counts, switches) and the list of notes under it
  function after() {
    $$('#edbar,#edlist').forEach(x => x.remove()); const box = $('#text'); if (!box || !here()) return;
    const N = D.N, r = D.res, c = k => r.list.filter(d => d.kind === k).length, L = (a, b) => he() ? a : b;
    const info = !r ? '' : r.far ? `<span class="mut">${L('הנוסחים רחוקים זה מזה, ולכן אין הערות.', 'The texts differ too much for notes.')}</span>`
      : `<label class="chk"><input type="checkbox" id="edon" ${on() ? 'checked' : ''}> ${L(`הצגת השינויים: ${c('big')} משמעותיים, ${c('small')} קטנים`, `Show differences: ${c('big')} major, ${c('small')} small`)}</label>${on() ? `<button type="button" class="ghost" id="edspb" aria-pressed="${spell()}">${L(`כתיב ודקדוק (${c('spell')})`, `Spelling and grammar (${c('spell')})`)}</button>` : ''}`;
    const bar = h(`<div id="edbar" role="group" aria-label="${L('מהדורות', 'Editions')}"><b>${L('מהדורה', 'Edition')}:</b> <span class="edcur" aria-current="true">${L(N.me, esc(N.meE))}</span> <a class="ghost btnlink" href="#/read/${N.other}/${encodeURIComponent(D.sec)}">${L(N.to, esc(N.toE))}</a> ${info}</div>`);
    box.before(bar); const redraw = () => renderText().then(paintHighlights);
    if ($('#edon')) $('#edon').onchange = e => { pref.set('ed', e.target.checked); redraw(); };
    if ($('#edspb')) $('#edspb').onclick = () => { pref.set('edsp', !spell()); redraw(); };
    const l = shown(); if (!l.length) return;
    box.after(h(`<details id="edlist"><summary>${L('כל השינויים בעמוד זה', 'All differences on this page')} (${l.length})</summary><ol dir="rtl">${l.map(d => `<li class="he"><button type="button" class="linkbtn" data-ed="${d.n}">${d.kind === 'big' ? '◆ ' : ''}${d.a ? esc(stripT(d.a)) : '[—]'}</button> <span class="mut">${L('במהדורת ' + N.to, esc(N.toE))}:</span> ${d.b ? esc(stripT(d.b)) : '[—]'}</li>`).join('')}</ol></details>`));
  }
  if (typeof document !== 'undefined') document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('[data-ed]'); if (b && here() && D.res) { e.preventDefault(); e.stopPropagation(); open(+b.dataset.ed); } }, true);
  return { PAIRS, compare, words, norm, pair, load, mark, after };
})();
if (typeof module !== 'undefined') module.exports = EDITIONS;
