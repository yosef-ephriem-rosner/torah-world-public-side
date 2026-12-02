// CPU bench: node tests/search_cpu.mjs <search.js> <index dir>   (needs the caching R2 proxy on :8765 for section texts; each query is run once to warm, then measured)
import fs from 'node:fs'; import path from 'node:path';
const [mod, idx] = process.argv.slice(2); const { searchText } = await import(path.resolve(mod));
const MEM = new Map(), IDX = new Map();
const env = { R2: { async get(k, opt) {
  let b;
  if (k.startsWith('search/')) { if (!IDX.has(k)) { const f = idx + '/' + k; if (!fs.existsSync(f)) return null; IDX.set(k, fs.readFileSync(f)); } b = IDX.get(k); }
  else { if (!MEM.has(k)) { const r = await fetch('http://127.0.0.1:8765/get?key=' + encodeURIComponent(k)); const x = r.ok ? Buffer.from(await r.arrayBuffer()) : null; MEM.set(k, x && x.length ? x : null); } b = MEM.get(k); if (!b) return null; }
  if (opt && opt.range) b = b.subarray(opt.range.offset, opt.range.offset + opt.range.length);
  return { json: async () => JSON.parse(b.toString()), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) };
} } };
const Q = ['בראשית ברא אלהים', '"שמע ישראל"', 'שמע ישראל', 'תשובה', 'בראשת ברא אלהים', 'bereshis bara elokim', 'ואהבת לרעך כמוך near:3', 'את', 'על הדבר -שבת', 'אמר רבי יוחנן', 'ברוך אתה', 'לשון הרע', 'שבת', 'וידבר יהוה אל משה לאמר', 'משיב הרוח', 'אהימ בציונ', 'שמע', 'layer=comm&q=בראשית'];
console.log('query | cold cpu ms | warm cpu ms | wall warm ms | secs');
for (let qq of Q) {
  let qs = qq.startsWith('layer=') ? qq : 'q=' + encodeURIComponent(qq); const url = new URL('http://x/api/search?limit=10&' + qs);
  const c0 = process.cpuUsage(); await searchText(env, url); const cold = process.cpuUsage(c0);
  const c1 = process.cpuUsage(), t = performance.now(); const r = await searchText(env, url); const warm = process.cpuUsage(c1), wall = performance.now() - t;
  console.log(qq.padEnd(28), ((cold.user + cold.system) / 1000).toFixed(1).padStart(7), ((warm.user + warm.system) / 1000).toFixed(1).padStart(7), wall.toFixed(0).padStart(6), r.meta && r.meta.secs, r.text.length);
}
