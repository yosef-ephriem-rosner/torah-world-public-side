// Local harness: serves public/ from disk and runs the REAL worker for /api/extras and /img/*; every other /api/* is proxied to the live site (read-only).
// R2 is read through Cloudflare's REST API (a proxy or CLOUDFLARE_API_TOKEN supplies the credential) or, with EXTRAS_DIR=<dir>, from local files first.
// Usage: node tests/extras_harness.mjs [port]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import worker from '../worker/index.js';
const port = +(process.argv[2] || 8798), LIVE = 'https://torah-world.yosefrosner39.workers.dev', DIR = process.env.EXTRAS_DIR || '';
const auth = { authorization: 'Bearer ' + (process.env.CLOUDFLARE_API_TOKEN || 'dummy') }; let acct = process.env.CLOUDFLARE_ACCOUNT_ID;
const R2 = { async get(k, o) {
  const f = DIR && path.join(DIR, k); let b;
  if (f && fs.existsSync(f)) b = fs.readFileSync(f);
  else {
    acct = acct || (await (await fetch('https://api.cloudflare.com/client/v4/accounts', { headers: auth })).json()).result[0].id;
    const r = await fetch(`https://api.cloudflare.com/client/v4/accounts/${acct}/r2/buckets/torah-world-data/objects/${k.split('/').map(encodeURIComponent).join('/')}`, { headers: { ...auth, ...(o && o.range ? { range: `bytes=${o.range.offset}-${o.range.offset + o.range.length - 1}` } : {}) } }); if (!r.ok) return null; b = Buffer.from(await r.arrayBuffer()); if (o && o.range && r.status === 206) return { body: b, async json() { return JSON.parse(b.toString('utf8')); }, async arrayBuffer() { return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); } };
  }
  if (o && o.range) b = b.subarray(o.range.offset, o.range.offset + o.range.length);
  return { body: b, httpEtag: '"x"', async json() { return JSON.parse(b.toString('utf8')); }, async arrayBuffer() { return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); } };
} };
const T = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2', '.webmanifest': 'application/manifest+json' };
http.createServer(async (rq, rs) => {
  try {
    const url = new URL(rq.url, 'http://x');
    if (url.pathname.startsWith('/api/extras') || url.pathname.startsWith('/api/altbase') || url.pathname.startsWith('/api/tie') || (process.env.SEARCH && url.pathname === '/api/search') || url.pathname.startsWith('/img/')) { const r = await worker.fetch(new Request(url, { method: rq.method }), { R2, DB: { prepare() { const o = { bind: () => o, all: async () => ({ results: [] }), first: async () => null, run: async () => ({}) }; return o; }, batch: async l => l.map(() => ({ results: [] })) } }); rs.writeHead(r.status, Object.fromEntries(r.headers)); rs.end(Buffer.from(await r.arrayBuffer())); return; }
    // PREVIEW_DIR=<import output> shows books that are not published yet (sections/, catalog/*.json) on top of the live library
    if (process.env.PREVIEW_DIR && url.pathname === '/api/section') { const f = path.join(process.env.PREVIEW_DIR, 'sections', path.normalize(url.searchParams.get('work').replace('-', '/')), url.searchParams.get('sec') + '.json'); if (fs.existsSync(f)) { const d = JSON.parse(fs.readFileSync(f)); rs.writeHead(200, { 'content-type': 'application/json' }); return rs.end(JSON.stringify({ segments: d.text.segments.map((he, i) => ({ idx: i + 1, he })), comments: [], clauses: null, xrefs: [], noteCounts: [], align: [], sources: { text: { version: d.text.version, license: d.text.license, source: d.text.source }, others: d.others, commentary: [] } })); } }
    if (process.env.PREVIEW_DIR && url.pathname === '/api/catalog') { const j = await (await fetch(LIVE + '/api/catalog', { headers: { 'user-agent': 'Mozilla/5.0' } })).json(); for (const f of fs.readdirSync(path.join(process.env.PREVIEW_DIR, 'catalog'))) j.books.push(...JSON.parse(fs.readFileSync(path.join(process.env.PREVIEW_DIR, 'catalog', f))).books); rs.writeHead(200, { 'content-type': 'application/json' }); return rs.end(JSON.stringify(j)); }
    if (url.pathname.startsWith('/api/')) { if (rq.method !== 'GET') { rs.writeHead(405); return rs.end('{}'); } const r = await fetch(LIVE + rq.url, { headers: { 'user-agent': 'Mozilla/5.0' } }); rs.writeHead(r.status, { 'content-type': r.headers.get('content-type') || 'application/json' }); rs.end(Buffer.from(await r.arrayBuffer())); return; }
    let f = path.join('public', path.normalize(url.pathname === '/' ? 'index.html' : url.pathname)); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = 'public/index.html';
    rs.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); rs.end(fs.readFileSync(f));
  } catch (e) { rs.writeHead(500); rs.end(String(e)); }
}).listen(port, () => console.log('harness on', port));
