// Takes the lists the site itself uses (Hebrew names of mefarshim and shelves, version rules, shelf tree) out of public/*.js, so that nothing is kept twice. Prints JSON.
const fs = require('fs'), path = require('path'), P = f => fs.readFileSync(path.join(__dirname, '../../public', f), 'utf8');
const app = P('app.js'), grab = n => { const m = new RegExp('^const ' + n + ' = (\\{.*\\});', 'm').exec(app); if (!m) throw new Error(n); return eval('(' + m[1] + ')'); };
const HEWHO = grab('HEWHO');
const add = /^Object\.assign\(HEWHO, COMPANIONS\.NAMES, (\{.*?\})\);/m.exec(app); if (add) Object.assign(HEWHO, eval('(' + add[1] + ')'));
const V = P('versions.js'), VERSIONS = eval('(' + /const VERSIONS = (\{[\s\S]*?\n\});/.exec(V)[1] + ')');
const out = {};
for (const [k, m] of Object.entries(VERSIONS.MODES)) { const r = m.out.map(t => VERSIONS.RULES[t]).filter(Boolean); out[k] = { he: m.he, en: m.en, ids: r.flatMap(x => x.ids.map(y => y.source)), who: r.flatMap(x => x.who || []), src: m.out.includes('steinsaltz') ? VERSIONS.RULES.steinsaltz.src.source : null }; }
const order = eval(/^const WHO_ORDER = (\[.*\]);/m.exec(app)[1]);
// what the printed-page view of the reader takes from the site as it is: which mefarshim stand on which side, and the bold opening words
const cut = (a, b) => { const i = app.indexOf(a), j = app.indexOf(b, i); if (i < 0 || j < 0) throw new Error(a); return app.slice(i, j); }, line = n => new RegExp('^const ' + n + ' = .*$', 'm').exec(app)[0];
const PAGE = [cut('const TZ_DEFAULT = {', 'Object.assign(HEWHO'), line('TZ_BOOKS'), line('CHUMASH'), line('DH_WHO'), cut('function baseWords()', '// ---------- word-level link')].join('\n');
console.log(JSON.stringify({ PAGE,  HEWHO, HEGROUP: grab('HEGROUP'), CAT: grab('CAT_TITLES'), ORDER: order, HIER: JSON.parse(P('hier.json')), VERSIONS: out }));
