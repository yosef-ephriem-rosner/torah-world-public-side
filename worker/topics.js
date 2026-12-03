// Topics API: GET /api/topics?q=  ·  GET /api/topics/tree  ·  GET /api/topics/:id  ·  POST /api/topics/suggest
// Data: R2 topics/index.json (taxonomy + counts), topics/by-topic/<id>.json (tags). Built by scripts/topics/. Hook in worker/index.js is one `if`.
const CORPORA = ['Tanakh', 'Mishnah', 'Talmud', 'Rishonim', 'Halacha', 'Other'];
const NIKUD = /[֑-ׇ]/g, FINAL = { ך: 'כ', ם: 'מ', ן: 'נ', ף: 'פ', ץ: 'צ' };
const PREF = 'ובהלמשכד';
const hebNorm = s => String(s || '').replace(NIKUD, '').replace(/[ךםןףץ]/g, c => FINAL[c]).replace(/["'׳״`’‘“”.,:;!?()\[\]{}\-–—/\\|*_]/g, ' ').replace(/\s+/g, ' ').trim();
const skelHe = w => { const k = w.replace(/[וי]/g, ''); return k.length >= 2 ? k : w; };
const isHe = s => /[֐-׿]/.test(s);
// Latin: lowercase, drop apostrophes, spelling variants collapsed (kibud/kibbud, tzedaka/tzedakah, chanuka/hanukkah)
function latNorm(w) {
  w = w.toLowerCase().replace(/['’`]/g, '');
  w = w.replace(/tz|ts/g, 'z').replace(/kh|ch/g, 'h').replace(/ph/g, 'f').replace(/w/g, 'v').replace(/ou/g, 'u').replace(/(.)\1+/g, '$1').replace(/q/g, 'k').replace(/y$/, 'i');
  if (w.length > 4) w = w.replace(/(ing|ed|es|s)$/, '');
  if (w.length > 3) w = w.replace(/h$/, '');
  return w;
}
const skelLat = w => { const k = w[0] + w.slice(1).replace(/[aeiouy]/g, ''); return k; };
const STOP_EN = new Set('the of a an and in on for to about is are was were with what why how when where who which that this these those it its be by from at as or not do does did can could should would into than then also your my our his her their i me we you they someone people person one have has get make if ok okay'.split(' '));
const SOFT_EN = new Set('law laws rule rules halacha halachot halakha halachic mitzvah mitzvot mitzvos concept concepts topic topics jewish judaism torah laws'.split(' '));
const STOP_HE = new Set('של על את לא כי אם הוא היא זה זו או גם בו בה הם אלו אלה דין דיני הלכות הלכה מה מי איך למה כל אשר'.split(' '));
function lev(a, b, max) {            // bounded Levenshtein: returns > max when farther
  if (Math.abs(a.length - b.length) > max) return max + 1;
  let prev = Array.from({ length: b.length + 1 }, (_, j) => j);
  for (let i = 1; i <= a.length; i++) {
    const cur = [i]; let mn = i;
    for (let j = 1; j <= b.length; j++) { const v = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); cur[j] = v; if (v < mn) mn = v; }
    if (mn > max) return max + 1; prev = cur;
  }
  return prev[b.length];
}
function toks(s, he) {
  if (he) return hebNorm(s).split(' ').filter(Boolean);
  return s.toLowerCase().replace(/[^a-z0-9' ’]/g, ' ').split(/\s+/).filter(Boolean);
}
// ---- search structure (built once per isolate from index.json)
export function prepare(idx) {
  const P = []; const df = new Map();
  for (const t of idx.topics) {
    const mk = (txt, lang, w) => {
      const he = lang === 'he'; let tk = toks(txt, he); if (!tk.length) return;
      const norm = he ? tk.slice() : tk.map(latNorm);
      P.push({ id: t.id, w, he, raw: txt, tk: norm, sk: he ? norm.map(skelHe) : norm.map(skelLat) });
    };
    mk(t.he, 'he', 1); mk(t.en, 'en', 1);
    if (t.d) { const tk = toks(t.d, false).filter(w => !STOP_EN.has(w) && w.length > 2).map(latNorm); if (tk.length) P.push({ id: t.id, he: false, w: 0.72, raw: t.d, tk, sk: tk.map(skelLat), desc: true }); }
    for (const a of (t.al && t.al.he) || []) mk(a, 'he', 0.97);
    for (const a of (t.al && t.al.en) || []) mk(a, 'en', 0.97);
  }
  const seen = new Set();
  for (const p of P) for (const w of new Set(p.tk)) { const k = (p.he ? 'h:' : 'e:') + w; df.set(k, (df.get(k) || 0) + 1); }
  return { P, df, N: P.length, byId: new Map(idx.topics.map(t => [t.id, t])) };
}
function qprep(q) {
  const he = isHe(q), raw = toks(q, he);
  let tk = raw.filter(w => he ? !STOP_HE.has(w) : !STOP_EN.has(w));
  if (!he) { const hard = tk.filter(w => !SOFT_EN.has(w)); if (hard.length) tk = hard; }
  if (!tk.length) tk = raw;
  const norm = he ? tk : tk.map(latNorm);
  return { he, tk: norm, sk: he ? norm.map(skelHe) : norm.map(skelLat), joined: norm.join(' ') };
}
function tokMatch(S, q, qi, p, pi) {   // 1 exact, .92 skeleton/prefix, .8 one edit, 0 none
  const a = q.tk[qi], b = p.tk[pi];
  if (a === b) return 1;
  if (p.he) {
    const as = [a], bs = [b]; if (a.length > 3 && PREF.includes(a[0])) as.push(a.slice(1)); if (b.length > 3 && PREF.includes(b[0])) bs.push(b.slice(1));
    for (const x of as) for (const y of bs) if (x === y || skelHe(x) === skelHe(y)) return 0.92;
    if (a.length >= 4 && lev(a, b, 1) <= 1) return 0.8;
    return 0;
  }
  if (q.sk[qi] === p.sk[pi] && a.length >= 3 && a[a.length - 1] === b[b.length - 1]) return 0.92;
  if (a.length >= 5 && lev(a, b, a.length >= 9 ? 2 : 1) <= (a.length >= 9 ? 2 : 1)) return 0.8;
  return 0;
}
function scorePhrase(S, q, p) {
  if (q.he !== p.he) return 0;
  if (q.joined === p.tk.join(' ')) return 1 * p.w;
  // coverage of query tokens by phrase tokens, weighted by rarity; penalise phrase tokens the query does not cover
  let tot = 0, got = 0;
  const used = new Set();
  for (let i = 0; i < q.tk.length; i++) {
    const wgt = Math.log(1 + S.N / (S.df.get((q.he ? 'h:' : 'e:') + q.tk[i]) || 1)); tot += wgt;
    let best = 0, bj = -1;
    for (let j = 0; j < p.tk.length; j++) { if (used.has(j)) continue; const m = tokMatch(S, q, i, p, j); if (m > best) { best = m; bj = j; } }
    if (bj >= 0) { used.add(bj); got += wgt * best; }
  }
  if (!tot || !got) return 0;
  const cover = got / tot;
  const extra = p.tk.length - used.size;           // phrase words the query did not mention
  const prec = p.desc ? 1 : used.size / p.tk.length;
  let s = cover * (0.55 + 0.45 * prec);
  if (cover >= 0.95 && extra === 0) s = Math.max(s, 0.95);
  return Math.min(0.99, s) * p.w;
}
export function searchTopics(S, q, max = 8) {
  const Q = qprep(q); if (!Q.tk.length) return [];
  const best = new Map();
  for (const p of S.P) {
    if (p.he !== Q.he) continue;
    const sc = scorePhrase(S, Q, p);
    if (sc >= 0.5) { const o = best.get(p.id); if (!o || sc > o.score) best.set(p.id, { id: p.id, score: sc, via: p.raw }); }
  }
  return [...best.values()].sort((a, b) => b.score - a.score || (S.byId.get(b.id).n || 0) - (S.byId.get(a.id).n || 0)).slice(0, max);
}
// ---- semantic layer: topic vectors (topics/emb.json, built by scripts/topics/embed_topics.py) vs. the query embedded with Workers AI (@cf/baai/bge-m3).
// Only used when the word match is not already strong, so most requests never call the model. Any failure -> word match only.
let embCache = null;
async function getEmb(env) {
  const j = await r2json(env, 'topics/emb.json', 3600000); if (!j) return null;
  if (embCache && embCache.src === j) return embCache;
  const bin = atob(j.v), n = bin.length, a = new Int8Array(n); for (let i = 0; i < n; i++) a[i] = bin.charCodeAt(i);   // two's complement bytes
  const d = j.dim, norms = new Float32Array(j.ids.length);
  for (let k = 0; k < norms.length; k++) { let t = 0; for (let x = k * d; x < (k + 1) * d; x++) t += a[x] * a[x]; norms[k] = Math.sqrt(t) || 1; }
  embCache = { src: j, a, d, norms }; return embCache;
}
async function semantic(env, q) {
  if (!env.AI) return null;
  try {
    const E = await getEmb(env); if (!E) return null;
    const r = await env.AI.run('@cf/baai/bge-m3', { text: [q] }); const v = r && r.data && r.data[0]; if (!v || v.length !== E.d) return null;
    let nv = 0; for (let i = 0; i < E.d; i++) nv += v[i] * v[i]; nv = Math.sqrt(nv) || 1;
    const best = new Map();
    for (let k = 0; k < E.norms.length; k++) { let dot = 0; const o = k * E.d; for (let i = 0; i < E.d; i++) dot += E.a[o + i] * v[i]; const c = dot / (E.norms[k] * nv); const id = E.src.ids[k]; if (c > (best.get(id) || -1)) best.set(id, c); }
    return best;
  } catch (e) { return null; }
}
const semScore = c => Math.max(0, Math.min(1, (c - 0.3) / 0.3)) * 0.9;
export async function findTopics(env, S, q, max = 8) {
  const lex = searchTopics(S, q, 12); const top = lex.length ? lex[0].score : 0;
  if (top >= 0.85) return lex.slice(0, max).map(x => ({ ...x, how: 'words' }));
  const sem = await semantic(env, q); if (!sem) return lex.slice(0, max).map(x => ({ ...x, how: 'words' }));
  const m = new Map(lex.map(x => [x.id, { ...x, how: 'words' }]));
  for (const [id, c] of sem) { const sc = semScore(c); if (sc < 0.45) continue; const o = m.get(id); if (!o) m.set(id, { id, score: sc, via: '', how: 'meaning', cos: +c.toFixed(3) }); else if (sc > o.score) { o.score = Math.min(0.99, sc + 0.05); o.how = 'words+meaning'; o.cos = +c.toFixed(3); } else { o.score = Math.min(0.99, o.score + 0.05); o.how = 'words+meaning'; } }
  return [...m.values()].sort((a, b) => b.score - a.score).slice(0, max);
}
// ---- R2 access (cached per isolate)
const cache = new Map();
async function r2json(env, key, ttl = 300000) {
  const c = cache.get(key); if (c && Date.now() - c.t < ttl) return c.v;
  const o = await env.R2.get(key); const v = o ? await o.json() : null; cache.set(key, { t: Date.now(), v }); return v;
}
let prep = null;
async function getIndex(env) {
  const idx = await r2json(env, 'topics/index.json'); if (!idx) return null;
  if (!prep || prep.src !== idx) prep = { src: idx, S: prepare(idx) };
  return { idx, S: prep.S };
}
function group(tags, works, per) {
  const out = {};
  for (const c of CORPORA) out[c] = [];
  for (const t of tags) { const w = works[t.w]; const c = (w && w.corpus) || 'Other'; if (out[c].length < per) out[c].push({ ...t, he: w && w.he, en: w && w.en, secs: w && w.secs, type: w && w.type }); }
  return out;
}
const brief = t => ({ id: t.id, he: t.he, en: t.en, p: t.p, d: t.d, n: t.n, corpus: t.corpus, prov: t.prov });
const safe = s => String(s ?? '').slice(0, 300);

export async function topicsApi({ req, env, url, u, json, err, limited }) {
  const path = url.pathname; const H = { 'cache-control': 'public, max-age=300' };
  if (req.method === 'POST' && path === '/api/topics/suggest') {
    if (!u) return err('Please log in to suggest a topic tag', 401);
    if (req.headers.get('origin') && new URL(req.headers.get('origin')).host !== url.host) return err('bad origin', 403);
    if (limited && await limited(req, env, path, u)) return err('Too many requests - please wait a few minutes and try again.', 429);
    const b = await req.json().catch(() => ({})); const X = await getIndex(env); if (!X) return err('topics not available', 503);
    const topic = String(b.topic || ''), work = String(b.work || ''), sec = String(b.sec || ''), idx = Number.isFinite(+b.idx) ? Math.trunc(+b.idx) : 0, note = safe(b.note);
    if (!X.S.byId.has(topic)) return err('unknown topic'); if (!/^[a-z]{3,14}-[a-z0-9-]{1,120}$/.test(work) || !/^[0-9A-Za-z.:_-]{1,30}$/.test(sec)) return err('bad passage');
    await env.DB.prepare('CREATE TABLE IF NOT EXISTS topic_suggestions(id INTEGER PRIMARY KEY, topic TEXT NOT NULL, work TEXT NOT NULL, sec TEXT NOT NULL, idx INTEGER DEFAULT 0, note TEXT, user_id INTEGER, created INTEGER NOT NULL, status TEXT DEFAULT \'new\', votes INTEGER DEFAULT 0)').run();
    const dup = await env.DB.prepare('SELECT id FROM topic_suggestions WHERE topic=? AND work=? AND sec=? AND idx=? AND user_id=?').bind(topic, work, sec, idx, u.id).first();
    if (dup) return json({ ok: 1, id: dup.id, dup: 1 });
    const r = await env.DB.prepare('INSERT INTO topic_suggestions(topic,work,sec,idx,note,user_id,created) VALUES(?,?,?,?,?,?,?)').bind(topic, work, sec, idx, note, u.id, Date.now()).run();
    return json({ ok: 1, id: r.meta.last_row_id, status: 'new' });
  }
  if (req.method !== 'GET') return null;
  const X = await getIndex(env);
  if (path === '/api/topics/tree') {
    if (!X) return json({ topics: [], available: false }, 200, H);
    return json({ available: true, generated: X.idx.generated, topics: X.idx.topics.map(t => ({ id: t.id, he: t.he, en: t.en, p: t.p, n: t.n })) }, 200, H);
  }
  if (path === '/api/topics') {
    const q = safe(url.searchParams.get('q')).trim(); const per = Math.min(12, Math.max(1, +url.searchParams.get('per') || 6)), withp = Math.min(3, Math.max(0, url.searchParams.get('passages') == null ? 2 : +url.searchParams.get('passages')));
    if (!X || q.length < 2) return json({ q, topics: [], passages: {}, available: !!X }, 200, H);
    const hits = (await findTopics(env, X.S, q, 8)).filter(h => h.score >= 0.5);
    const topics = hits.map(h => ({ ...brief(X.S.byId.get(h.id)), score: +h.score.toFixed(3), via: h.via, how: h.how, children: X.idx.topics.filter(t => t.p === h.id).slice(0, 12).map(t => ({ id: t.id, he: t.he, en: t.en })) }));
    const passages = {};
    for (const t of topics.slice(0, withp)) {
      if (!t.n) continue; const sh = await r2json(env, `topics/by-topic/${t.id}.json`); if (sh) passages[t.id] = group(sh.tags, X.idx.works, per);
    }
    return json({ q, available: true, topics, passages, generated: X.idx.generated }, 200, H);
  }
  const m = /^\/api\/topics\/([a-z0-9-]{1,60})$/.exec(path);
  if (m) {
    if (!X || !X.S.byId.has(m[1])) return err('unknown topic', 404);
    const t = X.S.byId.get(m[1]); const sh = await r2json(env, `topics/by-topic/${t.id}.json`);
    const per = Math.min(60, Math.max(1, +url.searchParams.get('per') || 20));
    let community = [];
    try { community = (await env.DB.prepare("SELECT id,work,sec,idx,note,votes,created FROM topic_suggestions WHERE topic=? AND status!='rejected' ORDER BY votes DESC,created DESC LIMIT 50").bind(t.id).all()).results; } catch { }
    return json({ topic: brief(t), al: t.al, parent: t.p ? brief(X.S.byId.get(t.p) || { id: t.p }) : null, children: X.idx.topics.filter(c => c.p === t.id).map(brief), passages: sh ? group(sh.tags, X.idx.works, per) : group([], {}, 0), total: sh ? sh.total : 0, community, generated: X.idx.generated }, 200, { 'cache-control': 'public, max-age=120' });
  }
  return null;
}
