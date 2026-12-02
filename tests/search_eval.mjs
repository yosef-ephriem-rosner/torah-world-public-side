// Evaluation harness: node tests/search_eval.mjs <worker/search.js> <index dir containing search/> <queries.json> [out.json] [extra query string, e.g. sort=reading]
// Section texts come from a caching R2 proxy on 127.0.0.1:8765 (see docs/reports/search-v2.md) or a local dir in R2_DIR.
import fs from 'node:fs'; import { execFileSync } from 'node:child_process'; import path from 'node:path';
const [mod, idx, qfile, outfile, extra] = process.argv.slice(2);
const LIVE = process.env.LIVE;   // e.g. LIVE=https://torah-world.yosefrosner39.workers.dev -> query the deployed worker instead of the module
const { searchText: st, words } = await import(path.resolve(mod)); const searchText = LIVE ? async (_env, url) => { for (let i = 0; i < 3; i++) { try { return JSON.parse(execFileSync('curl', ['-s', '-m', '30', LIVE + url.pathname + url.search], { maxBuffer: 1e8 }).toString()); } catch (e) { console.error("LIVE ERR", String(e).slice(0, 200)); } } return { text: [] }; } : st;
const W = words || (s => s.replace(/<[^>]*>/g, '').replace(/[֑-ׇ]/g, '').replace(/[ךםןףץ]/g, c => ({ 'ך': 'כ', 'ם': 'מ', 'ן': 'נ', 'ף': 'פ', 'ץ': 'צ' }[c])).replace(/[^א-ת]+/g, ' ').trim().split(' '));
const env = { R2: { async get(k, opt) {
  let b;
  if (k.startsWith('search/')) { const f = idx + '/' + k; if (!fs.existsSync(f)) return null; b = fs.readFileSync(f); if (opt && opt.range) b = b.subarray(opt.range.offset, opt.range.offset + opt.range.length); }
  else { const r = await fetch('http://127.0.0.1:8765/get?key=' + encodeURIComponent(k)); if (!r.ok) return null; b = Buffer.from(await r.arrayBuffer()); if (!b.length) return null; if (opt && opt.range) b = b.subarray(opt.range.offset, opt.range.offset + opt.range.length); }
  return { json: async () => JSON.parse(b.toString()), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) };
} } };
const FOLD = { 'ך': 'כ', 'ם': 'מ', 'ן': 'נ', 'ף': 'פ', 'ץ': 'צ' }; const Q = JSON.parse(fs.readFileSync(qfile, 'utf8')); for (const q of Q) q.must = q.must.map(w => w.replace(/[ךםןףץ]/g, c => FOLD[c])); const rows = [];
const plain = h => W(h.he.replace(/<[^>]*>/g, ' ').replace(/&amp;|&lt;|&gt;|&quot;/g, ' '));
const relevant = (h, q) => {
  if (q.expect.includes(`${h.work}/${h.sec}/${h.idx}`) && h.kind === 'base') return true;
  const ws = plain(h); if (!q.must.length) return false;
  if (q.contig) { for (let i = 0; i + q.must.length <= ws.length; i++) if (q.must.every((m, j) => ws[i + j] === m)) return true; return false; }
  return q.must.every(m => ws.includes(m));
};
for (const q of Q) {
  const c0 = process.cpuUsage(); const t = performance.now(); let r; const url = new URL('http://x/api/search?limit=10&' + (extra || '') + '&q=' + encodeURIComponent(q.q));
  try { r = await searchText(env, url); } catch (e) { r = { text: [], error: String(e) }; }
  const ms = performance.now() - t, cu = process.cpuUsage(c0), cpu = (cu.user + cu.system) / 1000; const hits = (r && r.text) || []; const rel = hits.map(h => relevant(h, q));
  rows.push({ type: q.type, q: q.q, n: hits.length, rel, first: rel.indexOf(true) + 1, ms, cpu, suggest: r && r.suggest, meta: r && r.meta, top: hits.slice(0, 3).map(h => `${h.work}/${h.sec}/${h.idx}${h.fuzzy ? '~' : ''}`) });
}
const grp = {}; for (const r of rows) { const k = r.type.split('-')[0]; (grp[k] = grp[k] || []).push(r); } grp.ALL = rows;
const sum = {};
for (const [k, rs] of Object.entries(grp)) {
  const n = rs.length, at = x => rs.filter(r => r.first && r.first <= x).length / n, p = x => rs.reduce((a, r) => a + r.rel.slice(0, x).filter(Boolean).length / x, 0) / n;
  sum[k] = { n, 'hit@1': +at(1).toFixed(3), 'hit@3': +at(3).toFixed(3), 'hit@10': +at(10).toFixed(3), 'P@3': +p(3).toFixed(3), 'P@10': +p(10).toFixed(3), mrr: +(rs.reduce((a, r) => a + (r.first ? 1 / r.first : 0), 0) / n).toFixed(3), 'ms_p50': +rs.map(r => r.ms).sort((a, b) => a - b)[n >> 1].toFixed(0), 'ms_max': +Math.max(...rs.map(r => r.ms)).toFixed(0), 'cpu_p50': +rs.map(r => r.cpu).sort((a, b) => a - b)[n >> 1].toFixed(1), 'cpu_max': +Math.max(...rs.map(r => r.cpu)).toFixed(0) };
}
console.log(JSON.stringify(sum, null, 1)); if (outfile) fs.writeFileSync(outfile, JSON.stringify({ sum, rows }, null, 1));
