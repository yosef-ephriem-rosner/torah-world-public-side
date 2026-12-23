// Offline engine: runs the site's own Worker code (worker/index.js: texts, search, topics, notes, ...) inside the page and answers the page's /api requests from local files.
import worker from '../../worker/index.js';
import { R2, loadDir, has } from './store.js';
import { DB, exportFile, importFile, open, flush } from './db.js';
const env = { R2, DB }, ORIGIN = 'https://offline.invalid', realFetch = window.fetch.bind(window);
const dir = loadDir(); let legacy = null, session = null;
// one local user, always signed in (nothing leaves this computer)
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const TOKEN = 'offline-local-user';
async function sign() { await open(); const h = hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(TOKEN))); await DB.prepare('INSERT OR IGNORE INTO sessions(token_hash,user_id,created) VALUES(?,1,0)').bind(h).run(); }
const NET = { login: 1, register: 1, logout: 1, feedback: 1, 'sefer-request': 1, hw: 1, phone: 1 };
const reply = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json' } });
async function handle(path, opt = {}) {
  await dir; const url = new URL(path, ORIGIN);
  if (url.pathname === '/hier.json') return new Response((await R2.get('hier.json')).body);
  const top = url.pathname.split('/')[2];
  if (NET[top]) return reply({ error: 'This part needs the internet and is not in the offline edition · דורש אינטרנט' }, 503);
  // the plain text routes do not need the notes database; do not let a database problem stop reading
  if (['catalog', 'manifest', 'links', 'layouts'].includes(top)) return worker.fetch(mk(url, opt, false), env);
  session = session || sign(); try { await session; } catch (e) { console.warn('notes database unavailable', e); return worker.fetch(mk(url, opt, false), { R2, DB: NODB }); }
  const r = await worker.fetch(mk(url, opt, true), env);
  if (top === 'search' && r.ok) {   // -excluded words can empty a whole page of results: go on to the first page that has some
    let j = await r.json(); for (let i = 0; i < 12 && !j.text.length && j.more && j.next; i++) { url.searchParams.set('after', j.next); const k = await (await worker.fetch(mk(url, opt, true), env)).json(); if (!k.text) break; j = { ...j, ...k, notes: j.notes }; }
    return reply(j);
  }
  if (top === 'section' && r.ok && has('offline/legacy.json')) {   // hand-made cross references + Onkelos word pairs (kept in the online database)
    legacy = legacy || (await R2.get('offline/legacy.json')).json(); const l = (await legacy)[url.searchParams.get('work') + '|' + url.searchParams.get('sec')];
    if (l) { const j = await r.json(); j.xrefs = l.xrefs; j.align = l.align; return reply(j); }
  }
  return r;
}
const EMPTY = { bind() { return this; }, async all() { return { results: [], meta: {} }; }, async first() { return null; }, async run() { throw new Error('Notes cannot be saved in this browser'); } };
const NODB = { prepare: () => EMPTY, batch: async l => l.map(() => ({ results: [], meta: {} })) };
function mk(url, opt, auth) {   // plain object instead of Request: browsers do not let a page set the cookie header
  const h = { ...(auth ? { cookie: 'tw=' + TOKEN } : {}) }; return { url: url.href, method: (opt.method || 'GET').toUpperCase(), headers: { get: k => h[k.toLowerCase()] ?? null }, json: async () => JSON.parse(opt.body || '{}'), text: async () => String(opt.body || '') };
}
window.fetch = (u, o) => { const s = typeof u === 'string' ? u : u.url || String(u); return s.startsWith('/') ? handle(s, o) : realFetch(u, o); };
window.TWOFF = { exportFile, importFile, flush, dir };
