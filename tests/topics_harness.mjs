// Local harness: serves public/ from disk, handles /api/topics* with worker/topics.js against a LOCAL shard dir (R2 stand-in) and an in-memory SQLite (D1 stand-in);
// every other /api/* is proxied to the live site (read-only data). Usage: node tests/topics_harness.mjs <shardDir> [port]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { DatabaseSync } from 'node:sqlite';
import { topicsApi } from '../worker/topics.js';
const [dir, port = '8799'] = process.argv.slice(2); const LIVE = process.env.TOPICS_LIVE || 'https://torah-world.yosefrosner39.workers.dev';
const db = new DatabaseSync(':memory:');
const D1 = { prepare(sql) { const st = db.prepare(sql); let args = []; const o = { bind(...a) { args = a; return o; }, async run() { const r = st.run(...args); return { meta: { last_row_id: Number(r.lastInsertRowid) } }; }, async first() { return st.get(...args) || null; }, async all() { return { results: st.all(...args) }; } }; return o; } };
const R2 = { async get(k) { const f = path.join(dir, k); if (!fs.existsSync(f)) return null; const b = fs.readFileSync(f); return { async json() { return JSON.parse(b.toString('utf8')); } }; } };
let ACCT = null;
const AI = { async run(model, body) { ACCT = ACCT || (await (await fetch('https://api.cloudflare.com/client/v4/accounts', { headers: { authorization: 'Bearer dummy' } })).json()).result[0].id; const r = await fetch(`https://api.cloudflare.com/client/v4/accounts/${ACCT}/ai/run/${model}`, { method: 'POST', headers: { authorization: 'Bearer dummy', 'content-type': 'application/json' }, body: JSON.stringify(body) }); return (await r.json()).result; } };
const json = (o, s = 200, h = {}) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json; charset=utf-8', ...h } });
const err = (m, s = 400) => json({ error: m }, s);
const T = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2', '.webmanifest': 'application/manifest+json' };
http.createServer(async (rq, rs) => {
  try {
    const url = new URL(rq.url, 'http://x'); const chunks = []; for await (const c of rq) chunks.push(c); const body = Buffer.concat(chunks);
    if (url.pathname.startsWith('/api/')) {
      let resp = null;
      if (url.pathname.startsWith('/api/topics')) { const u = /tw=test/.test(rq.headers.cookie || '') ? { id: 1, name: 'tester', level: 'student' } : null; const req = new Request(url, { method: rq.method, headers: { ...(rq.headers.origin ? { origin: rq.headers.origin } : {}) }, body: rq.method === 'GET' ? undefined : body }); resp = await topicsApi({ req, env: { R2, DB: D1, AI }, url, u, json, err, limited: null }); }
      if (!resp && url.pathname === '/api/me') resp = json({ user: /tw=test/.test(rq.headers.cookie || '') ? { id: 1, name: 'tester', level: 'student' } : null });
      if (!resp) { const r = await fetch(LIVE + rq.url, { method: rq.method, headers: { 'user-agent': 'Mozilla/5.0', 'content-type': rq.headers['content-type'] || 'application/json' }, body: rq.method === 'GET' ? undefined : body }); resp = new Response(await r.arrayBuffer(), { status: r.status, headers: { 'content-type': r.headers.get('content-type') || 'application/json' } }); }
      rs.writeHead(resp.status, Object.fromEntries(resp.headers)); rs.end(Buffer.from(await resp.arrayBuffer())); return;
    }
    let f = path.join('public', url.pathname === '/' ? 'index.html' : url.pathname); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = 'public/index.html';
    rs.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); rs.end(fs.readFileSync(f));
  } catch (e) { rs.writeHead(500); rs.end(String(e)); }
}).listen(+port, () => console.log('harness on', port));
