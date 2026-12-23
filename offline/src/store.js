// Read-only copy of the site's R2 bucket, kept in script files so it works from file:// (USB drive, no server).
// Every group (one per book + core/topics/search) is one long byte stream cut into 2 MB pieces: data/<group>/<n>.js = TWD("<group>/<n>", "<gzip bytes, one character per byte>").
// data/dir.js = TWDIR({chunk, groups: {<group>: {key: [offset, size]}}}). The files are read with charset windows-1252, which maps every byte to one character.
const REV = new Map(); { const d = new TextDecoder('windows-1252').decode(Uint8Array.from({ length: 256 }, (_, i) => i)); for (let i = 0; i < 256; i++) REV.set(d.charCodeAt(i), i); }
const wait = new Map(), cache = new Map(); let bytes = 0; const MAX = 160e6;
window.TWD = (id, s) => { const w = wait.get(id); if (w) w.data = s; };
let DIR = null, KEYS = null, KEYLIST = null;
window.TWDIR = d => { DIR = d; KEYS = new Map(); for (const g in d.groups) for (const k in d.groups[g]) KEYS.set(k, [g, d.groups[g][k][0], d.groups[g][k][1]]); };
async function gunzip(s) {
  const u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); u[i] = c < 128 ? c : REV.get(c); }
  const st = new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip')); return new Uint8Array(await new Response(st).arrayBuffer());
}
export function script(src, charset) {
  return new Promise((ok, bad) => { const e = document.createElement('script'); if (charset) e.charset = charset; e.src = src; e.onload = () => { e.remove(); ok(); }; e.onerror = () => { e.remove(); bad(new Error('File missing: ' + src)); }; document.head.append(e); });
}
function piece(g, n) {
  const id = g + '/' + n; let p = cache.get(id); if (p) { cache.delete(id); cache.set(id, p); return p.p; }
  const w = {}; wait.set(id, w); p = { n: 0 }; cache.set(id, p);
  const load = () => script('data/' + id + '.js', 'windows-1252').then(() => { if (w.data == null) throw new Error('Damaged file: data/' + id + '.js'); return gunzip(w.data); });
  p.p = load().catch(() => new Promise(r => setTimeout(r, 400)).then(load)).then(u => { wait.delete(id); p.n = u.length; bytes += u.length;
    for (const [k, v] of cache) { if (bytes <= MAX) break; if (k === id || !v.n) continue; bytes -= v.n; cache.delete(k); } return u; }, e => { cache.delete(id); wait.delete(id); throw e; });
  return p.p;
}
async function read(key, off, len) {
  const [g, start] = KEYS.get(key), C = DIR.chunk, a = start + off, z = a + len; if (!len) return new Uint8Array(0);
  const ps = []; for (let n = Math.floor(a / C); n * C < z; n++) ps.push(piece(g, n));
  const parts = await Promise.all(ps), out = new Uint8Array(len); let n0 = Math.floor(a / C), at = 0;
  for (const p of parts) { const s = Math.max(0, a - n0 * C), e = Math.min(p.length, z - n0 * C); out.set(p.subarray(s, e), at); at += e - s; n0++; }
  if (at !== len) throw new Error('Damaged data: ' + key); return out;
}
export const has = k => KEYS.has(k);
export const R2 = {
  async get(key, opt) {
    const e = KEYS.get(key); if (!e) return null; const r = opt && opt.range, u = await read(key, r ? r.offset || 0 : 0, r ? r.length ?? e[2] - (r.offset || 0) : e[2]);
    return { key, size: e[2], body: u, arrayBuffer: async () => u.buffer, text: async () => new TextDecoder().decode(u), json: async () => JSON.parse(new TextDecoder().decode(u)) };
  },
  async list({ prefix = '' } = {}) { KEYLIST = KEYLIST || [...KEYS.keys()].sort(); return { objects: KEYLIST.filter(k => k.startsWith(prefix)).map(key => ({ key })), truncated: false }; },
  async put() { throw new Error('read only'); }, async delete() { throw new Error('read only'); }
};
export const loadDir = () => script('data/dir.js');
