#!/usr/bin/env node
/* Builds the strict address (wrangler.strict.toml) from the same sources as the main site: build/strict/{strict.js, index.js, ...} and the site files in build/strict/public/ (free static assets).
   What is not wanted is cut out of the pages and is missing on the server too (scripts/strict/worker.js). Each cut must fit exactly once; if the main site changed there, the build stops. */
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm';
const ROOT = path.resolve(import.meta.dirname, '../..'), OUT = ROOT + '/build/strict', rd = p => fs.readFileSync(ROOT + '/' + p, 'utf8');
function edit(name) {
  let s = rd(name); const one = a => { const n = s.split(a).length - 1; if (n !== 1) throw new Error(`${name}: found ${n} times: ${a.slice(0, 90)}`); };
  const e = { rep(a, b) { one(a); s = s.replace(a, () => b); return e; }, cut(a, z, b = '') { one(a); const i = s.indexOf(a), j = s.indexOf(z, i + a.length); if (j < 0) throw new Error(`${name}: no end: ${z}`); s = s.slice(0, i) + b + s.slice(j); return e; },
    line(a) { one(a); const i = s.lastIndexOf('\n', s.indexOf(a)) + 1, j = s.indexOf('\n', i); s = s.slice(0, i) + s.slice(j + 1); return e; }, get: () => s }; return e;
}
const NAME = 'עולם התורה';
// ---- index.html
const html = edit('public/index.html')
  .rep('<html lang="en" dir="ltr">', '<html lang="he" dir="rtl">').rep('<title>Torah World · עולם התורה</title>', '<title>עולם התורה</title>').rep('Free Tanach, Mishnah, Gemara and sefarim with mefarshim, notes and chavrusa.', 'תנ״ך, משנה, גמרא וספרי קודש עם מפרשים, בחינם')
  .line('<a href="#/chavrusa" data-t="chavrusa">').rep('<a href="#/topics" class="navx">Topics</a><a href="#/shiurim" class="navx">Shiurim</a><a href="#/links" class="navx">Links</a>', '')
  .cut('<button id="verbtn"', '<div class="schemewrap">').rep('<span id="who"></span>', '<span id="who" hidden></span>')
  .rep('<button type="button" class="ftbtn" onclick="PROFILE.open()">Choose your version</button> <button type="button" class="ftbtn" data-fb-btn>Report a bug / suggest a feature</button>', '')
  .rep('<a href="#/requests">Request a sefer</a>', '').line('<h4>Community</h4>')
  .cut('<a href="#/hizma">', '</div></div>\n').cut('<p id="ftlic" class="ftlic">', '</footer>', '<p id="ftlic" class="ftlic"></p>')
  .rep('<script src="/versions.js"></script>', '<script src="/strict.js"></script>')
  .cut('<script>if("serviceWorker"', '</body>', '').get().replace(/<script src="\/(links|shiurim|visuals|harbracha|yg|avigdor|daf-digest|real-clear-daf|yutorah|shiurim-dl|handwriting|topics|hizma|chavrusa)\.js"><\/script>\n/g, '');
// ---- app.js
const LIC = /<a href="\$\{esc\(x\.source\)\}" target="_blank" rel="noopener">source<\/a>/g;
const app = edit('public/app.js')
  .rep("let lang = localStorage.lang || 'en';", "let lang = localStorage.lang || 'he';")
  .line("closest('[data-fb-btn]')) feedbackModal()").line("const a = e.target.closest && e.target.closest('a[data-fb]')")
  .rep("f.innerHTML = lang === 'he' && window.HE ? HE.FOOT : f.__enHtml;", 'f.innerHTML = STRICT.foot();')
  .cut('async function loadMe() {', 'let modalReturnFocus', 'async function loadMe() { }\nfunction renderWho() { }\n')
  .cut('function authModal(', 'async function needLogin()').cut('async function needLogin()', '\n', 'async function needLogin() { return false; }')
  .cut("{ label: 'Shiurim', sub: '', href: '#/shiurim'", "{ label: 'Mefarshim shelf'").cut("{ label: 'Chavrusa', sub: ''", "{ label: 'Bookmarks', sub: ''")
  .rep("SCHEME_TAG[n] || 'Learn the text. Add your notes and questions right on the words. See the mefarshim and links beside it.'", 'STRICT.tag()')
  .rep('<p class="mut" id="schemetag">Learn the text. Add your notes and questions right on the words. See the mefarshim and links beside it.</p>', '<p class="mut" id="schemetag"></p>')
  .cut('<a class="feat" href="#/shiurim">', '<a class="feat" href="#/search">').cut('<a class="feat" href="#/chavrusa">', '<a class="feat" href="#/bookmarks">')
  .line('<h2 style="font-size:18px;margin:18px 0 6px">חברותא</h2>')
  .cut('<summary><b>How it works</b></summary><p>', '<p class="mut">Keyboard:', '<summary><b>How it works</b></summary><p>${STRICT.how()}</p>').rep('<p class="mut hzlink"><a href="#/hizma">A hope: Hizma</a></p>', '')
  .line("if (p[0] === 'chavrusa') return").line("if (p[0] === 'hizma') return").line("if (p[0] === 'requests') return").line("if (p[0] === 'handwriting') return").line("if (p[0] === 'shiurim-download') return")
  .line("if (p[0] === 'shiurim') return").line("if (p[0] === 'shiur') return").line("if (p[0] === 'links') return").line("if (p[0] === 'topics') return").line("if (p[0] === 'me') return")
  .line('id="chbtn" href="#/chavrusa"').rep("chk('lmk', 'Markers (◆ commentary, ★ notes)', pref.get('mk', true))}${chk('lhl', 'Highlights of notes', pref.get('hl', true))}", "chk('lmk', STRICT.L('Markers of commentary', 'סימוני מפרשים'), pref.get('mk', true))}")
  .rep(" $('#lhl').onchange = e => { pref.set('hl', e.target.checked); applyView(); };", '').rep('aria-label="Open commentary and notes panel"', 'aria-label="Open commentary panel"').rep('aria-label="Commentary, links and notes"', 'aria-label="Commentary and links"')
  .cut('  if (window.VISUALS) VISUALS.load(work, sec);', '  if (WORKS[work] && WORKS[work].partial)').line('if (window.VISUALS) VISUALS.side(tb, sel);')
  .rep("/toratemetfreeware/i.test(data.sources.text.source || '')", "/toratemetfreeware/i.test(data.sources.text.license || '')")
  .cut('function feedbackModal(kind) {', 'function mefarshimModal() {')
  .cut('async function loadSectionNotes() {', 'let selBtn', 'async function loadSectionNotes() { S.notes = []; }\n')
  .cut('selBtn = h(`<button class="selbtn sm">', '}\ndocument.addEventListener', '')
  .cut(' סמנו מילים כדי לצרף להן הערה.', '`', '').rep(' Select words to attach a note to them.', '')
  .rep('<h2 style="font-size:17px">${t(\'notes\')} — ${W.label(S.sec)}</h2><div id="nb"></div>', '').rep("notesBrowser($('#nb', side), { scope: 'page' }); return;", 'return;')
  .rep("${tabBtn('notes', t('notes'))}", '').cut("if (xr.length) tb.insertAdjacentHTML('beforeend', '<p class=\"mut\" style=\"font-size:12px\">Imported from the Sefaria link graph.", '  } else {\n')
  .cut("  } else {\n    tb.append(h(`<div class=\"row\"><button id=\"an\">", '  }\n}').cut('// ---------- notes browser (filters + list)', '// ---------- search\n')
  .cut("  if (t.sefaria) return { href: 'https://www.sefaria.org/'", '  return t.work ?', '').rep("Connections from Sefaria\\'s official links and from word-matching.", 'Connections between seforim.')
  .cut('async function topicInSearch(q) {', '// seforim whose own name', '').rep('topicInSearch(q); ', '').line('if (window.shiurimInSearch) shiurimInSearch(q, app);')
  .cut('\n      <h2 style="font-size:20px">Notes (${r.notes.length})</h2>` + (', ";\n    $('#so-l').value", '`')
  .cut("if (lang === 'he' && window.HE) { document.title = 'אודות", '\n  const show = async', 'app.innerHTML = STRICT.about(opts);')
  .cut('const TEXTS = {\n  terms:', 'function textPage(k) {').cut("const [title, paras] = lang === 'he' && window.HE", ' document.title', 'const [title, paras] = STRICT.text(k);').cut(' · <a href="#/hizma">', '</p></div>`;')
  .rep("'Second Temple': 'Apocrypha · Philo · Josephus'", "'Second Temple': 'Megillat Taanit'")
  .cut('async function mePage() {', '// ---------- init').get().replace(LIC, '')
  .replace('`<a href="${esc(o.url)}" target="_blank" rel="noopener">${esc(o.name)}</a>`', 'esc(o.name)')
  .replace(/<a href="https?:\/\/([^"]+?)\/?" target="_blank" rel="noopener">([^<]*)<\/a>/g, (_, u, t) => `${t} (${u})`);   // an address of another site is only text here
// ---- i18n: the three pages of the main site are replaced by strict.js
const i18n = edit('public/i18n-he.js').cut('  const ABOUT = (opts) =>', '  const TEXTS = {').cut('  const TEXTS = {', '  const FOOT =').cut('  const FOOT =', '\n', '').cut('  const FOOTLINKS =', '\n', '').rep('window.HE = { E, P, ABOUT, TEXTS, FOOT, FOOTLINKS };', 'window.HE = { E, P };').get();
const abovePage = (() => { const s = rd('public/shiurim.js'), a = s.indexOf('window.abovePage'); return s.slice(a, s.indexOf('\n};\n', a) + 4); })();
const finder = edit('public/finder.js').cut('<label class="chk"><input type="checkbox" id="fsh"', '<label>${T(\'Order\'').rep("$('#fsh').onchange = e => { st.sh = e.target.checked; draw(); };", '').get();
const files = {}, T = { '.txt': 'text/plain; charset=utf-8', '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.woff2': 'font/woff2', '.png': 'image/png', '.svg': 'image/svg+xml' };
const put = (n, body) => { const x = path.extname(n); files['/' + n] = typeof body === 'string' ? { type: T[x], body } : { type: T[x], b64: body.toString('base64') }; };
put('index.html', html); put('app.js', app); put('i18n-he.js', i18n); put('finder.js', finder); put('download.js', rd('public/download.js')); put('strict.js', rd('scripts/strict/page.js') + '\n' + abovePage); put('robots.txt', 'User-agent: *\nDisallow:\n');
put('manifest.webmanifest', JSON.stringify({ ...JSON.parse(rd('public/manifest.webmanifest')), name: NAME, short_name: NAME, description: 'תנ״ך, משנה, גמרא וספרי קודש עם מפרשים' })); files['/manifest.webmanifest'].type = 'application/manifest+json; charset=utf-8';
// the main site had a service worker; here none
for (const f of ['daf-renderer.js', 'layouts.js', 'extras.js', 'companions.js', 'editions.js', 'styles.css', 'fonts.css', 'icon.svg', 'logo-mark.svg', 'licenses/gfdl-1.3.txt']) put(f, rd('public/' + f));
for (const f of ['favicon-48.png', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png', 'og-image.png', ...fs.readdirSync(ROOT + '/public/fonts').filter(f => f.endsWith('.woff2')).map(f => 'fonts/' + f)]) put(f, fs.readFileSync(ROOT + '/public/' + f));
// finder.json: only the seforim of this address
const { ruleOut } = await import('./rules.mjs'); { const d = JSON.parse(rd('public/finder.json')); for (const id of Object.keys(d.books)) if (ruleOut({ id })) delete d.books[id];
  if (d.who) for (const k of Object.keys(d.who)) if (ruleOut.who(k)) delete d.who[k]; else d.who[k] = d.who[k].filter(id => !ruleOut({ id })); const used = new Set(Object.values(d.books).flatMap(b => b[0] || [])); d.authors = d.authors.map((a, i) => used.has(i) ? a : ['', '', null, null, '', '']); put('finder.json', JSON.stringify(d));
  put('hier.json', JSON.stringify(Object.fromEntries(Object.entries(JSON.parse(rd('public/hier.json'))).filter(([id]) => !ruleOut({ id }))))); }
fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT, { recursive: true });
for (const [n, f] of Object.entries(files)) { if (!f.type) throw new Error('no type: ' + n); if (n.endsWith('.js')) new vm.Script(f.body, { filename: n });
  const bad = !/licenses|layouts/.test(n) && f.body && f.body.match(/chavrusa\.js|getUserMedia|RTCPeer|data-fb|\/api\/(notes|chav|feedback|shiurim|topics)|api\([`'"]\/(notes|groups|login|register|topics|chav|feedback|me)|href="https?:/i); if (bad) throw new Error(`${n}: still there: ${f.body.slice(bad.index - 150, bad.index + 120)}`); }
fs.mkdirSync(OUT + '/public', { recursive: true });
for (const [n, f] of Object.entries(files)) { const p = OUT + '/public' + n; fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, f.b64 ? Buffer.from(f.b64, 'base64') : f.body); }
// the headers that scripts/strict/worker.js gives its own answers, for the static files too
const { HEAD } = await import('./headers.mjs');
fs.writeFileSync(OUT + '/public/_headers', '/*\n' + Object.entries(HEAD).map(([k, v]) => `  ${k}: ${v}\n`).join('') + '/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n');
for (const f of fs.readdirSync(ROOT + '/worker')) if (f.endsWith('.js') && f !== 'assets.js') fs.copyFileSync(ROOT + '/worker/' + f, OUT + '/' + f);
fs.copyFileSync(ROOT + '/scripts/strict/headers.mjs', OUT + '/headers.js');
const { WHO, ST } = await import('./rules.mjs'); fs.writeFileSync(OUT + '/rules.js', `export const WHO = ${JSON.stringify(WHO)}, ST = ${ST};\n`);
fs.copyFileSync(ROOT + '/scripts/strict/worker.js', OUT + '/strict.js'); console.log('strict:', Object.keys(files).length, 'files', Math.round(JSON.stringify(files).length / 1024), 'KB');
