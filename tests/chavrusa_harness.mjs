// Local site with the REAL worker and a throw-away database in memory; texts and lists come (read only) from the live site.
// Usage: node tests/chavrusa_harness.mjs [port]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { DatabaseSync } from 'node:sqlite'; import worker from '../worker/index.js';
const port = +(process.argv[2] || 8797), LIVE = 'https://torah-world.yosefrosner39.workers.dev', db = new DatabaseSync(':memory:'); db.exec(fs.readFileSync('schema.sql', 'utf8'));
const st = (q, v = []) => ({ bind: (...x) => st(q, x), all: async () => ({ results: db.prepare(q).all(...v) }), first: async () => db.prepare(q).get(...v) ?? null, run: async () => { const r = db.prepare(q).run(...v); return { meta: { changes: r.changes, last_row_id: Number(r.lastInsertRowid) } }; }, raw: () => db.prepare(q).run(...v) });
const DB = { prepare: q => st(q), batch: async l => { for (const x of l) x.raw(); return l.map(() => ({ results: [] })); } };
const T = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2', '.webmanifest': 'application/manifest+json' }, cache = {};
http.createServer(async (q, r) => {
  try {
    const url = new URL(q.url, 'http://localhost:' + port), p = url.pathname;
    if (/^\/api\/(chav|chavrusa|me|login|register|logout|inbox|groups|notes|feedback)\b/.test(p)) {
      const ch = []; for await (const c of q) ch.push(c); const a = await worker.fetch(new Request(url, { method: q.method, headers: q.headers, body: q.method === 'GET' ? undefined : Buffer.concat(ch) }), { DB, R2: { get: async () => null } });
      const hd = Object.fromEntries(a.headers); if (hd['set-cookie']) hd['set-cookie'] = hd['set-cookie'].replace(' Secure;', ''); r.writeHead(a.status, hd); return r.end(Buffer.from(await a.arrayBuffer()));
    }
    if (p.startsWith('/api/')) { const k = q.url; if (!cache[k]) { const a = await fetch(LIVE + q.url, { headers: { 'user-agent': 'Mozilla/5.0' } }); cache[k] = [a.status, Buffer.from(await a.arrayBuffer())]; } r.writeHead(cache[k][0], { 'content-type': 'application/json' }); return r.end(cache[k][1]); }
    let f = path.join('public', path.normalize(p === '/' ? 'index.html' : p)); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = 'public/index.html'; r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); r.end(fs.readFileSync(f));
  } catch (e) { console.error(q.url, e); r.writeHead(500); r.end(String(e)); }
}).listen(port, () => console.log('harness on', port));
