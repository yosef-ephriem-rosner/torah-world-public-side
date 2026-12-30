// The strict address (wrangler.strict.toml): reading and searching only. No database, no accounts, no AI: it can only read the texts in R2.
// Only books of the list strict/books.json are served (made by scripts/strict/publish.py), so a new sefer of the main site does not appear here by itself.
import main from './index.js'; import { offline } from './download.js'; import ASSETS from './assets.js'; import { WHO, ST } from './rules.js';
const json = (o, status = 200, h = {}) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json; charset=utf-8', ...h } }), none = () => json({ error: 'not found' }, 404);
const OUT = new Set(WHO), Q = { bind: () => Q, first: async () => null, all: async () => ({ results: [] }), run: async () => ({ meta: {} }) }, DB = { prepare: () => Q, batch: async a => a.map(() => ({ results: [] })) };
let IDS = null, AT = 0;
async function ids(env) { if (!IDS || Date.now() - AT > 300000) try { const o = await env.R2.get('strict/books.json'); if (o) { IDS = new Set(await o.json()); AT = Date.now(); } } catch (e) { } return IDS || new Set(); }
const host = u => { try { return new URL(u).hostname.replace(/^www\./, ''); } catch (e) { return ''; } };
const src = x => { if (!x) return x; const h = host(x.source), y = { ...x, source: '' }; if (h && !String(x.license || '').includes(h)) y.license = [x.license, h].filter(Boolean).join(' · '); return y; };   // the credit stays, as text
const HEAD = { 'x-content-type-options': 'nosniff', 'referrer-policy': 'no-referrer', 'permissions-policy': 'camera=(), microphone=(), geolocation=()', 'content-security-policy': "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-src 'none'; object-src 'none'; form-action 'self'; base-uri 'none'" };
const bin = {};
export default { async fetch(req, env0) {
  const r = await answer(req, env0).catch(() => json({ error: 'error' }, 500)), h = new Headers(r.headers); for (const [k, v] of Object.entries(HEAD)) h.set(k, v); h.delete('set-cookie');
  return new Response(req.method === 'HEAD' ? null : r.body, { status: r.status, headers: h });
} };
async function answer(req, env0) {
  if (req.method !== 'GET' && req.method !== 'HEAD') return none();
  const url = new URL(req.url), P = url.pathname, env = { R2: { get: (k, o) => env0.R2.get(k, o), list: o => env0.R2.list(o), put: async () => null }, DB };
  if (P === '/offline/list.json') { const o = await env.R2.get('offline/list.json'); return json(o ? (await o.json()).filter(f => f.v === 'strict') : []); }
  if (P.startsWith('/offline/')) return /strict/.test(P) ? offline(req, env0, P.slice(9)) : none();
  if (!P.startsWith('/api/')) {
    if (P.startsWith('/img/')) return new Response('not found', { status: 404 });
    const a = ASSETS[P] || (P === '/' ? ASSETS['/index.html'] : null); if (!a) return new Response('not found', { status: 404 });
    if (a.b64) bin[P] = bin[P] || Uint8Array.from(atob(a.b64), c => c.charCodeAt(0));
    return new Response(a.b64 ? bin[P] : a.body, { headers: { 'content-type': a.type, 'cache-control': P.startsWith('/fonts/') ? 'public, max-age=31536000, immutable' : 'no-cache' } });
  }
  const kind = P.slice(5); if (!['section', 'catalog', 'manifest', 'links', 'extras', 'tie', 'layouts', 'search'].includes(kind)) return none();
  if (kind === 'catalog') { const o = await env.R2.get('strict/catalog.json'); return o ? new Response(o.body, { headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'public, max-age=300' } }) : none(); }
  const ok = await ids(env), work = url.searchParams.get('work'); if (kind !== 'search' && !ok.has(work)) return none();
  const call = async p => { const r = await main.fetch(new Request(url.origin + p), env); return { r, d: r.ok ? await r.json() : null }; }, { r, d } = await call(P + url.search);
  if (!d) return new Response(await r.text().catch(() => ''), { status: r.status, headers: { 'content-type': 'application/json; charset=utf-8' } });
  const cc = { 'cache-control': r.headers.get('cache-control') || 'no-cache' };
  if (kind === 'section') {
    d.comments = d.comments.filter(c => !OUT.has(c.who)); d.xrefs = []; d.noteCounts = []; const S = d.sources;
    if (ST.test(S.text.version || '')) {   // the Gemara text in the edition without Steinsaltz, as public/versions.js does it
      const a = (await call(`/api/altbase?work=${work}&sec=${encodeURIComponent(url.searchParams.get('sec'))}`)).d, n = d.segments.reduce((m, s) => Math.max(m, s.idx), 0); d.clauses = null; d.alt = true;
      if (a && a.segments && a.segments.length === n) { d.segments = d.segments.map(s => ({ idx: s.idx, he: a.segments[s.idx - 1] })).filter(s => s.he); S.text = { version: a.version, license: a.license, source: a.source }; } else { d.segments = []; d.noAlt = true; S.text = { version: '—', license: '', source: '' }; }
    }
    S.text = src(S.text); S.commentary = S.commentary.filter(c => !OUT.has(c.who) && !ST.test(c.version || '')).map(src); S.others = (S.others || []).map(o => ({ name: [o.name, host(o.url)].filter(Boolean).join(' · '), url: '' }));
  } else if (kind === 'manifest') { d.base = src(d.base); d.commentaries = d.commentaries.filter(c => !OUT.has(c.who) && !ST.test(c.version || '')).map(src); d.skipped = []; }
  else if (kind === 'links') { const good = t => t && t.work && ok.has(t.work) && !OUT.has(t.who); d.links = (d.links || []).filter(l => good(l.to)); d.incoming = (d.incoming || []).filter(l => good(l.from)); }
  else if (kind === 'extras') { d.scans = []; d.sources = []; d.en = (d.en || []).filter(v => !ST.test((v.title || '') + ' ' + (v.source || ''))).map(src); }
  else if (kind === 'tie') d.list = (d.list || []).filter(x => ok.has(x[0]));
  else if (kind === 'search') { d.text = (d.text || []).filter(x => ok.has(x.work) && !OUT.has(x.who)); d.notes = []; }
  return json(d, 200, cc);
}
