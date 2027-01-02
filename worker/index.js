import ASSETS from './assets.js';
import { offline } from './download.js';
import { searchText } from './search.js';
import { looksEnglish, expandEnglish } from './enquery.js';
import { topicsApi } from './topics.js';
import { hwApi } from './hw.js';
import { phoneApi } from './phone.js';
import { chavApi } from './chavrusa.js';
import { HIDDEN, HIDDEN_SRC } from './hidden.js';
const bin = {};
// Torah World API — Cloudflare Worker + D1
const PRO = ['avreich', 'rav', 'talmid_chacham', 'rosh_yeshiva'];
const LEVELS = ['student', 'working_man', 'avreich', 'talmid_chacham', 'rav', 'rosh_yeshiva'];
const KINDS = ['note', 'question', 'answer', 'comment'];
const VIS = ['public', 'private', 'professionals', 'group'];
const json = (o, s = 200, h = {}) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...h } });
const err = (m, s = 400) => json({ error: m }, s);
const now = () => Math.floor(Date.now() / 1000);
const enc = new TextEncoder();
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const rnd = n => hex(crypto.getRandomValues(new Uint8Array(n)));
async function sha(s) { return hex(await crypto.subtle.digest('SHA-256', enc.encode(s))); }
async function pbkdf(pin, salt) {
  const k = await crypto.subtle.importKey('raw', enc.encode(pin), 'PBKDF2', false, ['deriveBits']);
  return hex(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: enc.encode(salt), iterations: 100000 }, k, 256));
}
const cookie = (req, n) => (req.headers.get('cookie') || '').split(/;\s*/).map(c => c.split('=')).find(c => c[0] === n)?.[1];
async function me(req, env) {
  const t = cookie(req, 'tw'); if (!t) return null;
  return await env.DB.prepare('SELECT u.id,u.name,u.level FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token_hash=?').bind(await sha(t)).first();
}
async function login(env, user) {
  const t = rnd(24);
  await env.DB.prepare('INSERT INTO sessions(token_hash,user_id,created) VALUES(?,?,?)').bind(await sha(t), user.id, now()).run();
  return { 'set-cookie': `tw=${t}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=7776000` };
}
const s = (v, n) => String(v ?? '').slice(0, n);
// D1 refuses a LIKE pattern over 50 bytes (about 24 Hebrew letters), so a long search is cut there; it then finds a little more, never an error
const likeOf = q => { let t = String(q).replace(/[%_]/g, ' ').trim(); while (enc.encode(t).length > 48) t = t.slice(0, -1); return '%' + t.trim() + '%'; };
const int = v => (Number.isFinite(+v) ? Math.trunc(+v) : null);
// any book id of the form <category>-<name> (tanakh-genesis, bavli-pesachim, yerushalmi-berakhot, midrash-..., halakhah-...) is valid (the data itself lives in R2; unknown ids simply 404)
const WORKS = new Proxy({}, { get: (_, k) => (typeof k === 'string' && /^[a-z]{3,14}-[a-z0-9-]{1,120}$/.test(k) ? 1 : undefined) });
// older D1 tables (cross-reference groups, Onkelos alignment) were keyed by the first three work ids
const LEGACY = { 'tanakh-exodus': 'shemos', 'mishnah-berakhot': 'mishnah', 'bavli-berakhot': 'gemara' };

// Visibility predicate for notes `n` for viewer `u` (may be null)
function visSql(u, groupIds) {
  const parts = ["n.visibility='public'"], binds = [];
  if (u) {
    parts.push('n.user_id=?'); binds.push(u.id);
    if (PRO.includes(u.level)) parts.push("n.visibility='professionals'");
    if (groupIds.length) { parts.push(`(n.visibility='group' AND n.group_id IN (${groupIds.map(() => '?').join(',')}))`); binds.push(...groupIds); }
  }
  return { sql: '(' + parts.join(' OR ') + ')', binds };
}
async function groupIds(env, u) {
  if (!u) return [];
  return (await env.DB.prepare('SELECT group_id FROM memberships WHERE user_id=?').bind(u.id).all()).results.map(r => r.group_id);
}
function autoTags(text) {
  const stop = new Set(('של על את לא הוא היא כי אם מה זה זו אבל גם כל או אל עם אני לי לו לה בין יש אין הם הן אנו אתה כך לפי אחר אחד שם מן אצל כמו לכן הרי ואם והוא והיא שהוא שהיא למה איך מדוע האם היה היתה יהיה ' + 'the and for that this with from have does what why how are was were not but can you your there their about into than then also when which where would could should only just like some any all one two ' + 'torah repeat list').split(' '));
  const c = {};
  for (const w of (text.toLowerCase().match(/[א-ת]{3,}|[a-z]{4,}/g) || [])) if (!stop.has(w)) c[w] = (c[w] || 0) + 1;
  return Object.entries(c).sort((a, b) => b[1] - a[1]).slice(0, 5).map(e => e[0]);
}
async function aiTags(env, text) {
  if (!env.ANTHROPIC_API_KEY) return { tags: autoTags(text), ai: false };
  try {
    const r = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST', headers: { 'x-api-key': env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json' },
      body: JSON.stringify({ model: env.TAG_MODEL || 'claude-haiku-5-5', max_tokens: 120, messages: [{ role: 'user', content: 'Give 3-6 short topic keywords (Hebrew or English, comma separated, no other text) for this Torah-learning note:\n\n' + text.slice(0, 1500) }] })
    });
    const j = await r.json();
    const out = (j.content?.[0]?.text || '').split(/[,\n،]/).map(x => x.trim().toLowerCase()).filter(x => x && x.length < 30).slice(0, 6);
    return out.length ? { tags: out, ai: true } : { tags: autoTags(text), ai: false };
  } catch { return { tags: autoTags(text), ai: false }; }
}
function normTags(a) { return [...new Set((Array.isArray(a) ? a : String(a || '').split(/[,،]/)).map(x => s(x, 30).trim().toLowerCase()).filter(Boolean))].slice(0, 12); }


// ---- sections live either as packs (packs/<book>/index.json + big .bin files, read with range requests) or as one file per section
const packIdx = new Map(); // book id -> { t, idx } (cached per isolate for 5 minutes; idx null = book has no packs)
async function getPackIndex(env, work) {
  const c = packIdx.get(work); if (c && Date.now() - c.t < 300000) return c.idx;
  const o = await r2get(env, 'packs/' + work + '/index.json'); const idx = o ? await o.json() : null;
  packIdx.set(work, { t: Date.now(), idx }); return idx;
}
async function getSectionDoc(env, work, sec) {
  const idx = await getPackIndex(env, work), e = idx && idx.secs && idx.secs[sec];
  if (e) { const o = await r2get(env, 'packs/' + work + '/' + idx.files[e[0]], { range: { offset: e[1], length: e[2] } }); if (o) return await o.json(); }
  const o = await r2get(env, 'sections/' + work.replace('-', '/') + '/' + sec + '.json'); return o ? await o.json() : null;
}

// ---- links / linksin / placement: packed (linkpacks/<book>/<kind>.index.json + bin files named in the index) or one file per section
const kindIdx = new Map();
const r2get = async (env, k, o) => { try { return await env.R2.get(k, o); } catch (e) { return await env.R2.get(k, o); } };
const packDir = kind => kind === 'clauses' ? 'clausepacks/' : 'linkpacks/';
async function getKindIndex(env, work, kind) {
  const k = work + '|' + kind, c = kindIdx.get(k); if (c && Date.now() - c.t < 300000) return c.idx;
  const o = await env.R2.get(packDir(kind) + work + '/' + kind + '.index.json'); const idx = o ? await o.json() : null;
  kindIdx.set(k, { t: Date.now(), idx }); return idx;
}
async function getKindDoc(env, work, kind, sec) {
  const idx = await getKindIndex(env, work, kind), e = idx && idx.secs && idx.secs[sec];
  if (e) { const o = await r2get(env, packDir(kind) + work + '/' + idx.files[e[0]], { range: { offset: e[1], length: e[2] } }); if (o) return await o.json(); }
  if (kind === 'clauses') { const o = await env.R2.get('clauses/' + work.replace('-', '/') + '/' + sec + '.json'); return o ? await o.json() : null; }
  const o = await env.R2.get(kind + '/' + work + '/' + sec + '.json'); return o ? await o.json() : null;
}
const IMG_KEY = /^img\/[a-z]{3,14}-[a-z0-9-]{1,120}\/[0-9A-Za-z._-]{1,40}\.webp$/;
// Books whose permission was withdrawn: R2 config/withdrawn.json {"books": [id, ...]}. Their files may still be in R2; the site answers 404 for text, pages, photos and leaves them out of the search.
// Also left out: texts with no written permission and no open license (worker/hidden.js, made by scripts/hidden/build_hidden.py from docs/permissions/hidden_sources.json).
// HIDDEN.books = books whose main text is such a source; HIDDEN.who[book] = such commentaries on a book; HIDDEN_SRC = their source sites. Nothing is deleted.
let GONE = null, GONE_AT = 0;
async function withdrawn(env) {
  if (!GONE || Date.now() - GONE_AT > 300000) try { const o = await env.R2.get('config/withdrawn.json'); GONE = new Set([...(o ? (await o.json()).books : []), ...HIDDEN.books]); GONE_AT = Date.now(); } catch (e) { GONE = GONE || new Set(HIDDEN.books); }
  return GONE;
}
const srcHidden = x => { try { return !!(x && x.source && HIDDEN_SRC.test(new URL(x.source).hostname.toLowerCase())); } catch (e) { return false; } };
const whoHidden = (work, who) => !!(who && HIDDEN.who[work] && HIDDEN.who[work].includes(who));
const routes = [];
const R = (m, p, f) => routes.push([m, new RegExp('^' + p.replace(/:(\w+)/g, '(?<$1>[^/]+)') + '$'), f]);

// ---- auth
R('POST', '/api/register', async ({ req, env }) => {
  const b = await req.json(); const name = s(b.name, 30).trim(), pin = s(b.pin, 100);
  if (name.length < 2 || pin.length < 6) return err('Name ≥2 chars, passcode ≥6 chars');
  const level = LEVELS.includes(b.level) ? b.level : 'student';
  if (await env.DB.prepare('SELECT 1 FROM users WHERE name=?').bind(name).first()) return err('Name taken', 409);
  const salt = rnd(12), hash = await pbkdf(pin, salt);
  const r = await env.DB.prepare('INSERT INTO users(name,level,salt,hash,created) VALUES(?,?,?,?,?)').bind(name, level, salt, hash, now()).run();
  const u = { id: r.meta.last_row_id, name, level };
  return json({ user: u }, 200, await login(env, u));
});
R('POST', '/api/login', async ({ req, env }) => {
  const b = await req.json();
  const u = await env.DB.prepare('SELECT * FROM users WHERE name=?').bind(s(b.name, 30).trim()).first();
  if (!u || (await pbkdf(s(b.pin, 100), u.salt)) !== u.hash) return err('Wrong name or passcode', 401);
  return json({ user: { id: u.id, name: u.name, level: u.level } }, 200, await login(env, u));
});
R('POST', '/api/logout', async ({ req, env }) => {
  const t = cookie(req, 'tw'); if (t) await env.DB.prepare('DELETE FROM sessions WHERE token_hash=?').bind(await sha(t)).run();
  return json({ ok: 1 }, 200, { 'set-cookie': 'tw=; Path=/; Max-Age=0' });
});
R('GET', '/api/me', async ({ u }) => json({ user: u }));
R('POST', '/api/me/level', async ({ req, env, u }) => {
  if (!u) return err('Login required', 401); const b = await req.json();
  if (!LEVELS.includes(b.level)) return err('Bad level');
  await env.DB.prepare('UPDATE users SET level=? WHERE id=?').bind(b.level, u.id).run(); return json({ ok: 1 });
});

// ---- text
R('GET', '/api/section', async ({ url, env }) => {
  const work = url.searchParams.get('work'), sec = url.searchParams.get('sec');
  if (!WORKS[work] || !sec || !/^[0-9A-Za-z.:_-]{1,30}$/.test(sec)) return err('bad ref');
  const [doc, pobj, cobj] = await Promise.all([getSectionDoc(env, work, sec), getKindDoc(env, work, 'placement', sec), getKindDoc(env, work, 'clauses', sec).catch(() => null)]);
  if (!doc || srcHidden(doc.text)) return err('not found', 404);
  doc.commentary = doc.commentary.filter(c => !srcHidden(c) && !whoHidden(work, c.who));
  const pl = pobj || null; // corrections for commentaries whose own numbering is not the base-text segment numbering
  const segments = doc.text.segments.map((he, i) => ({ idx: i + 1, he })).filter(s => s.he);
  const comments = [], cl = (cobj && cobj.comments) || {};
  for (const c of doc.commentary) {
    const mv = (pl && pl.moves && pl.moves[c.who]) || null, pg = new Set((pl && pl.page && pl.page[c.who]) || []);
    for (const [seg, arr] of Object.entries(c.seg)) arr.forEach((he, n) => {
      const k = seg + ':' + (n + 1);
      if (mv && mv[k]) { if (mv[k].length) for (const t of mv[k]) comments.push({ idx: +t, who: c.who, n: n + 1, he }); else comments.push({ idx: 0, who: c.who, n: n + 1, he }); }
      else if (pg.has(k)) comments.push({ idx: 0, who: c.who, n: n + 1, he }); // idx 0 = the whole page
      else { const q = cl[c.who] && cl[c.who][k]; comments.push(q == null ? { idx: +seg, who: c.who, n: n + 1, he } : { idx: +seg, who: c.who, n: n + 1, he, cl: q }); }
    });
    if (Array.isArray(c.unplaced)) c.unplaced.forEach((he, n) => comments.push({ idx: 0, who: c.who, n: 1000 + n, he })); // section-level commentary (could not be tied to one line)
  }
  comments.sort((a, b) => a.idx - b.idx || a.who.localeCompare(b.who) || a.n - b.n);
  const lw = LEGACY[work] || '-';
  const [xr, nc, al] = await env.DB.batch([
    env.DB.prepare('SELECT idx,cat,items FROM xrefs WHERE work=? AND sec=?').bind(lw, sec),
    env.DB.prepare("SELECT idx,COUNT(*) c FROM notes WHERE work=? AND sec=? AND visibility='public' GROUP BY idx").bind(work, sec),
    env.DB.prepare('SELECT idx,pairs FROM align WHERE work=? AND sec=?').bind(lw, sec),
  ]);
  const sources = { text: { version: doc.text.version, license: doc.text.license, source: doc.text.source }, others: Array.isArray(doc.others) ? doc.others.slice(0, 12).map(o => ({ name: String(o.name || '').slice(0, 80), url: String(o.url || '').slice(0, 400) })) : [],
    commentary: doc.commentary.map(c => ({ who: c.who, title: c.title, version: c.version, license: c.license, source: c.source })) };
  const clauses = cobj && cobj.segs ? Object.fromEntries(Object.entries(cobj.segs).filter(([, v]) => v && v.cuts && v.cuts.length > 1).map(([i, v]) => [i, v.cuts])) : null;
  return json({ segments, comments, ...(Array.isArray(doc.at) ? { at: doc.at } : {}), clauses, xrefs: xr.results.map(r => ({ idx: r.idx, cat: r.cat, items: JSON.parse(r.items) })), noteCounts: nc.results, align: al.results, sources });
});
// The merged catalog is about 6 MB. Parsing all its parts on a cold isolate went over the CPU limit (error 503), so a ready-made file is streamed.
// Its name carries the signature of the parts it was made from. scripts/merge_catalog.py makes it after every upload; if it is missing, the parts are merged here.
R('GET', '/api/catalog', async ({ env }) => {
  // catalog.json (core books) + every catalog/<group>.json (other sessions add their own group files without touching the core one)
  const hdr = { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'public, max-age=300' };
  const list = await env.R2.list({ prefix: 'catalog' });
  const parts = list.objects.filter(o => o.key === 'catalog.json' || o.key.startsWith('catalog/'));
  const sig = [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(parts.map(o => o.key + ':' + o.etag).sort().join('\n'))))].map(x => x.toString(16).padStart(2, '0')).join('');
  const MK = `cache/catalog-${sig}.json`, ready = await env.R2.get(MK);
  if (ready) return new Response(ready.body, { headers: hdr });
  const get = async key => { const o = await env.R2.get(key); return o ? (await o.json()).books || [] : []; };
  const keys = ['catalog.json', ...parts.map(o => o.key).filter(k => k !== 'catalog.json').sort((x, y) => x.localeCompare(y))];
  const books = new Map(); for (const arr of await Promise.all(keys.map(get))) for (const b of arr) books.set(b.id, b);
  if (!books.size) return err('no catalog yet', 404);
  const body = JSON.stringify({ schema: 1, books: [...books.values()] });
  await env.R2.put(MK, body).catch(() => { });
  return new Response(body, { headers: hdr });
});
R('GET', '/api/manifest', async ({ url, env }) => {
  const work = url.searchParams.get('work'); if (!WORKS[work]) return err('bad book');
  const o = await env.R2.get('manifest/' + work + '.json'); if (!o) return err('no manifest for this book', 404);
  const m = await o.json(); if (srcHidden(m.base)) return err('not found', 404);
  return json({ book: m.book, base: m.base, commentaries: (m.commentaries || []).filter(c => !srcHidden(c) && !whoHidden(work, c.who)).map(c => ({ who: c.who, title: c.title, version: c.version, license: c.license, source: c.source })), skipped: m.skipped || [], note: m.note }, 200, { 'cache-control': 'public, max-age=600' });
});
R('GET', '/api/links', async ({ url, env }) => {
  const work = url.searchParams.get('work'), sec = url.searchParams.get('sec');
  if (!WORKS[work] || !sec || !/^[0-9A-Za-z.:_-]{1,30}$/.test(sec)) return err('bad ref');
  const [a, b] = await Promise.all([getKindDoc(env, work, 'links', sec), getKindDoc(env, work, 'linksin', sec)]);
  const gone = await withdrawn(env), ok = t => !t || !t.work || (!gone.has(t.work) && !whoHidden(t.work, t.who));
  const out = { links: (a ? a.links : []).filter(l => ok(l.to)), incoming: (b ? b.links : []).filter(l => ok(l.from)) };
  return json(out, 200, { 'cache-control': 'public, max-age=300' });
});
// English translation versions + photos of the original printed page for one section (both optional; written by scripts/import_en.py and scripts/scans/)
const enIdx = new Map(); // work -> { at, idx }, per isolate, 10 min
async function getEnglish(env, work, sec) { // one pack per book (scripts/pack_en.py), else one file per section
  let c = enIdx.get(work);
  if (!c || Date.now() - c.at > 600000) { const o = await r2get(env, 'enpacks/' + work + '/index.json'); c = { at: Date.now(), idx: o ? await o.json() : null }; if (enIdx.size > 60) enIdx.clear(); enIdx.set(work, c); }
  const e = c.idx && c.idx.secs && c.idx.secs[sec];
  if (e) { const o = await r2get(env, 'enpacks/' + work + '/' + c.idx.file, { range: { offset: e[0], length: e[1] } }); if (o) return await o.json(); }
  if (c.idx) return null;
  const o = await r2get(env, 'en/' + work + '/' + sec + '.json'); return o ? await o.json() : null;
}
const SCANS_CACHE = new Map(); // work -> { at, doc }, per isolate, 10 min
R('GET', '/api/extras', async ({ url, env }) => {
  const work = url.searchParams.get('work'), sec = url.searchParams.get('sec');
  if (!WORKS[work] || !sec || !/^[0-9A-Za-z.:_-]{1,30}$/.test(sec)) return err('bad ref');
  const scans = async () => {
    const c = SCANS_CACHE.get(work); if (c && Date.now() - c.at < 600000) return c.doc;
    const o = await r2get(env, 'scans/' + work + '.json'), doc = o ? await o.json() : null;
    if (SCANS_CACHE.size > 40) SCANS_CACHE.clear(); SCANS_CACHE.set(work, { at: Date.now(), doc }); return doc;
  };
  const [e, sc] = await Promise.all([getEnglish(env, work, sec).catch(() => null), scans().catch(() => null)]);
  const pages = ((sc && sc.pages && sc.pages[sec]) || []).filter(p => IMG_KEY.test(p.img || ''));
  return json({ en: (e && e.versions) || [], scans: pages, sources: pages.length ? sc.sources || [] : [], ...(sc && sc.clean ? { clean: 1 } : {}) }, 200, { 'cache-control': 'public, max-age=300' });
});
// second Gemara text for versions without Steinsaltz material (scripts/altbase.py)
const ALT = new Map();
R('GET', '/api/altbase', async ({ url, env }) => {
  const work = url.searchParams.get('work'), sec = url.searchParams.get('sec'); if (!WORKS[work] || !/^\d{1,3}[ab]$/.test(sec || '')) return err('bad ref');
  let c = ALT.get(work); if (!c || Date.now() - c.at > 600000) { const o = await r2get(env, 'altbase/' + work + '.json'); c = { at: Date.now(), d: o ? await o.json() : null }; if (ALT.size > 4) ALT.clear(); ALT.set(work, c); }
  if (!c.d || !c.d.secs[sec]) return err('no second text', 404);
  return json({ segments: c.d.secs[sec], version: c.d.version, license: c.d.license, source: c.d.source }, 200, { 'cache-control': 'public, max-age=3600' });
});
// machine-read mefarshim tied to a daf / siman / perek (scripts/tie): [[book id, page, first line, last line, line of the text or 0], ...]
const TIE = new Map();
R('GET', '/api/tie', async ({ url, env }) => {
  const work = url.searchParams.get('work') || '', sec = url.searchParams.get('sec') || ''; if (!WORKS[work]) return err('bad book');
  let c = TIE.get(work); if (!c || Date.now() - c.at > 600000) { const o = await r2get(env, 'tie/' + work + '.json'); c = { at: Date.now(), d: o ? await o.json() : null }; if (TIE.size > 6) TIE.clear(); TIE.set(work, c); }
  const l = c.d && Object.hasOwn(c.d.secs, sec) ? c.d.secs[sec] : [], gone = await withdrawn(env);
  return json({ list: l.map(x => [c.d.books[x[0]], ...x.slice(1)]).filter(x => !gone.has(x[0])) }, 200, { 'cache-control': 'public, max-age=600' });
});
R('GET', '/api/layouts', async ({ url, env }) => {
  const work = url.searchParams.get('work'); if (!WORKS[work]) return err('bad book');
  const o = await env.R2.get('layouts/' + work + '.json'); if (!o) return json({}, 200, { 'cache-control': 'public, max-age=300' });
  return new Response(o.body, { headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'public, max-age=3600' } });
});
R('GET', '/api/search', async ({ url, env, u }) => {
  const q = s(url.searchParams.get('q'), 60).replace(/[֑-ׇ]/g, '').trim();
  if (q.length < 2) return json({ text: [], notes: [] });
  const like = likeOf(q);
  let idx = null, expanded = null;
  if (!url.searchParams.get('legacy')) {
    try {
      if (!url.searchParams.get('after') && url.searchParams.get('en') !== '0' && looksEnglish(q, () => false)) {   // English idea query -> Hebrew phrases, results merged
        const ex = await expandEnglish(env, q);
        if (url.searchParams.get('dbg') === 'en') return json(ex);
        if (ex.he.length) {
          const lists = [];
          for (const h of ex.he.slice(0, 3)) { const u2 = new URL(url); u2.searchParams.set('q', h); u2.searchParams.delete('after'); try { const r = await searchText(env, u2); if (r && r.text && r.text.length) lists.push(r.text); } catch (e) { } }
          const seen = new Set(), merged = []; const key = h => h.work + '|' + h.sec + '|' + h.idx + '|' + h.kind + '|' + (h.who || '');
          for (let i = 0; merged.length < 20 && lists.some(l => i < l.length); i++) for (const l of lists) if (i < l.length && !seen.has(key(l[i]))) { seen.add(key(l[i])); merged.push(l[i]); }
          if (merged.length) { idx = { text: merged, more: false, next: '', meta: { idea: { from: q, he: ex.he, via: ex.via } } }; expanded = true; }
        }
      }
      if (!idx) idx = await searchText(env, url);
    } catch (e) { idx = null; }
  }  // static R2 index (worker/search.js); null -> old D1 LIKE search below
  if (idx) { const gone = await withdrawn(env); idx.text = idx.text.filter(x => !gone.has(x.work) && !whoHidden(x.work, x.who)); }
  const text = idx ? { results: idx.text } : await env.DB.prepare('SELECT work,sec,idx,he FROM segments WHERE plain LIKE ? LIMIT 40').bind(like).all();
  if (idx && url.searchParams.get('after')) return json({ text: idx.text, notes: [], more: idx.more, next: idx.next, meta: idx.meta, ...(idx.suggest ? { suggest: idx.suggest } : {}) });
  const g = await groupIds(env, u), v = visSql(u, g);
  const notes = await env.DB.prepare(`SELECT n.id,n.work,n.sec,n.idx,n.kind,n.title,n.body,n.tags,n.level,n.score,us.name author FROM notes n JOIN users us ON us.id=n.user_id WHERE ${v.sql} AND (n.body LIKE ? OR n.title LIKE ? OR n.tags LIKE ? OR n.quote LIKE ?) ORDER BY n.score DESC,n.created DESC LIMIT 40`).bind(...v.binds, like, like, like, like).all();
  return json({ text: text.results, notes: notes.results, ...(idx ? { more: idx.more, next: idx.next, meta: idx.meta, ...(idx.suggest ? { suggest: idx.suggest } : {}) } : {}) });
});

// ---- notes
R('GET', '/api/notes', async ({ url, env, u }) => {
  const p = url.searchParams, g = await groupIds(env, u), v = visSql(u, g);
  const w = [v.sql], b = [...v.binds];
  const add = (c, val) => { w.push(c); b.push(val); };
  if (p.get('work') && p.get('sec')) {
    const wk = p.get('work'), sc = p.get('sec'), ix = p.get('idx') != null && p.get('idx') !== '' ? int(p.get('idx')) : null;
    if (ix != null) { w.push('((n.work=? AND n.sec=? AND n.idx=?) OR n.id IN (SELECT note_id FROM note_links WHERE work=? AND sec=? AND idx=?))'); b.push(wk, sc, ix, wk, sc, ix); }
    else { w.push('((n.work=? AND n.sec=?) OR n.id IN (SELECT note_id FROM note_links WHERE work=? AND sec=?))'); b.push(wk, sc, wk, sc); }
  } else if (p.get('work')) add('n.work=?', p.get('work'));
  if (p.get('author')) add('us.name=?', p.get('author'));
  if (p.get('level')) add('n.level=?', p.get('level'));
  if (p.get('kind')) add('n.kind=?', p.get('kind'));
  if (p.get('tag')) add('n.tags LIKE ?', likeOf(s(p.get('tag'), 30).toLowerCase()));
  if (p.get('q')) { const l = likeOf(s(p.get('q'), 60)); w.push('(n.body LIKE ? OR n.title LIKE ? OR n.quote LIKE ?)'); b.push(l, l, l); }
  if (p.get('mine') && u) add('n.user_id=?', u.id);
  if (p.get('parent')) add('n.parent_id=?', int(p.get('parent'))); else w.push('n.parent_id IS NULL');
  if (p.get('answered') === '1') w.push("(n.kind='question' AND EXISTS(SELECT 1 FROM notes a WHERE a.parent_id=n.id AND a.kind='answer'))");
  if (p.get('answered') === '0') w.push("(n.kind='question' AND NOT EXISTS(SELECT 1 FROM notes a WHERE a.parent_id=n.id AND a.kind='answer'))");
  const order = { votes: 'n.score DESC,n.created DESC', new: 'n.created DESC', long: 'LENGTH(n.body) DESC', idx: 'n.idx,n.ws,n.created' }[p.get('sort')] || 'n.score DESC,n.created DESC';
  const rows = await env.DB.prepare(`SELECT n.id,n.user_id,n.work,n.sec,n.idx,n.ws,n.we,n.quote,n.kind,n.parent_id,n.title,n.body,n.visibility,n.tags,n.level,n.score,n.accepted,n.created,us.name author,
    (SELECT COUNT(*) FROM notes c WHERE c.parent_id=n.id) replies,
    (SELECT COUNT(*) FROM notes a WHERE a.parent_id=n.id AND a.kind='answer') answers,
    (SELECT COUNT(*) FROM dupflags d WHERE d.note_id=n.id) dups,
    ${u ? '(SELECT v FROM votes WHERE note_id=n.id AND user_id=' + u.id + ')' : 'NULL'} myvote
    FROM notes n JOIN users us ON us.id=n.user_id WHERE ${w.join(' AND ')} ORDER BY ${order} LIMIT ${Math.min(int(p.get('limit')) || 100, 200)}`).bind(...b).all();
  const ids = rows.results.map(r => r.id);
  let links = [];
  if (ids.length) links = (await env.DB.prepare(`SELECT note_id,work,sec,idx FROM note_links WHERE note_id IN (${ids.map(() => '?').join(',')})`).bind(...ids).all()).results;
  return json({ notes: rows.results.map(r => ({ ...r, links: links.filter(l => l.note_id === r.id) })) });
});
R('POST', '/api/notes', async ({ req, env, u }) => {
  if (!u) return err('Login required', 401);
  const b = await req.json();
  if (!WORKS[b.work] || !b.sec) return err('bad ref');
  const kind = KINDS.includes(b.kind) ? b.kind : 'note', vis = VIS.includes(b.visibility) ? b.visibility : 'public';
  const body = s(b.body, 8000).trim(); if (body.length < 2) return err('Write something');
  let parent = int(b.parent_id), work = b.work, sec = s(b.sec, 8), idx = int(b.idx) ?? 0, groupId = null;
  if (parent) {
    const p = await env.DB.prepare('SELECT work,sec,idx,visibility,group_id FROM notes WHERE id=?').bind(parent).first();
    if (!p) return err('parent missing', 404); ({ work, sec, idx } = p); if (b.kind !== 'comment') b.kind = 'answer';
  }
  if (vis === 'group') {
    groupId = int(b.group_id); if (!groupId || !(await env.DB.prepare('SELECT 1 FROM memberships WHERE group_id=? AND user_id=?').bind(groupId, u.id).first())) return err('Choose one of your groups');
  }
  let tags = normTags(b.tags), aiUsed = false;
  if (!parent && body.length > 20) { const a = await aiTags(env, (b.title || '') + '\n' + body); tags = normTags([...tags, ...a.tags]); aiUsed = a.ai; }
  const r = await env.DB.prepare('INSERT INTO notes(user_id,work,sec,idx,ws,we,quote,kind,parent_id,title,body,visibility,group_id,tags,level,created) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)')
    .bind(u.id, work, sec, idx, int(b.ws), int(b.we), s(b.quote, 400), parent ? (b.kind === 'comment' ? 'comment' : 'answer') : kind, parent, s(b.title, 200), body, vis, groupId, tags.join(','), u.level, now()).run();
  const id = r.meta.last_row_id;
  for (const l of (Array.isArray(b.links) ? b.links : []).slice(0, 8))
    if (WORKS[l.work] && l.sec) await env.DB.prepare('INSERT INTO note_links(note_id,work,sec,idx) VALUES(?,?,?,?)').bind(id, l.work, s(l.sec, 8), int(l.idx) ?? 0).run();
  return json({ id, tags, aiTagged: aiUsed });
});
R('POST', '/api/notes/:id/vote', async ({ req, env, u, params }) => {
  if (!u) return err('Login required', 401);
  const id = int(params.id), v = int((await req.json()).v);
  const n = await env.DB.prepare('SELECT user_id FROM notes WHERE id=?').bind(id).first();
  if (!n) return err('missing', 404); if (n.user_id === u.id) return err("You can't vote on your own note");
  if (![1, -1, 0].includes(v)) return err('bad vote');
  if (v === 0) await env.DB.prepare('DELETE FROM votes WHERE note_id=? AND user_id=?').bind(id, u.id).run();
  else await env.DB.prepare('INSERT INTO votes(note_id,user_id,v) VALUES(?,?,?) ON CONFLICT(note_id,user_id) DO UPDATE SET v=excluded.v').bind(id, u.id, v).run();
  await env.DB.prepare('UPDATE notes SET score=(SELECT COALESCE(SUM(v),0) FROM votes WHERE note_id=?) WHERE id=?').bind(id, id).run();
  return json({ score: (await env.DB.prepare('SELECT score FROM notes WHERE id=?').bind(id).first()).score });
});
R('POST', '/api/notes/:id/accept', async ({ env, u, params }) => {
  if (!u) return err('Login required', 401);
  const a = await env.DB.prepare('SELECT parent_id FROM notes WHERE id=? AND kind=?').bind(int(params.id), 'answer').first();
  if (!a) return err('missing', 404);
  const q = await env.DB.prepare('SELECT user_id FROM notes WHERE id=?').bind(a.parent_id).first();
  if (!q || q.user_id !== u.id) return err('Only the asker can accept', 403);
  await env.DB.batch([env.DB.prepare('UPDATE notes SET accepted=0 WHERE parent_id=?').bind(a.parent_id), env.DB.prepare('UPDATE notes SET accepted=1 WHERE id=?').bind(int(params.id))]);
  return json({ ok: 1 });
});
R('POST', '/api/notes/:id/dup', async ({ req, env, u, params }) => {
  if (!u) return err('Login required', 401); const of = int((await req.json()).of);
  if (!of || of === int(params.id) || !(await env.DB.prepare("SELECT 1 FROM notes WHERE id=? AND kind='question'").bind(of).first())) return err('Give the id of the original question');
  await env.DB.prepare('INSERT OR REPLACE INTO dupflags(note_id,user_id,of_id) VALUES(?,?,?)').bind(int(params.id), u.id, of).run(); return json({ ok: 1 });
});
R('POST', '/api/notes/:id/delete', async ({ env, u, params }) => {
  if (!u) return err('Login required', 401); const id = int(params.id);
  const n = await env.DB.prepare('SELECT user_id FROM notes WHERE id=?').bind(id).first();
  if (!n || n.user_id !== u.id) return err('Not yours', 403);
  await env.DB.batch(['DELETE FROM notes WHERE id=? OR parent_id=?', 'DELETE FROM note_links WHERE note_id=?', 'DELETE FROM votes WHERE note_id=?'].map((q, i) => env.DB.prepare(q).bind(...(i ? [id] : [id, id]))));
  return json({ ok: 1 });
});
R('GET', '/api/facets', async ({ env, u }) => {
  const g = await groupIds(env, u), v = visSql(u, g);
  const [a, l, t] = await Promise.all([
    env.DB.prepare(`SELECT us.name,COUNT(*) c FROM notes n JOIN users us ON us.id=n.user_id WHERE ${v.sql} GROUP BY us.name ORDER BY c DESC LIMIT 50`).bind(...v.binds).all(),
    env.DB.prepare(`SELECT n.level,COUNT(*) c FROM notes n WHERE ${v.sql} GROUP BY n.level`).bind(...v.binds).all(),
    env.DB.prepare(`SELECT n.tags FROM notes n WHERE ${v.sql} AND n.tags!='' ORDER BY n.created DESC LIMIT 300`).bind(...v.binds).all()]);
  const tc = {}; for (const r of t.results) for (const x of r.tags.split(',')) tc[x] = (tc[x] || 0) + 1;
  return json({ authors: a.results, levels: l.results, tags: Object.entries(tc).sort((x, y) => y[1] - x[1]).slice(0, 40).map(([tag, c]) => ({ tag, c })) });
});

// ---- groups
R('GET', '/api/groups', async ({ env, u }) => {
  if (!u) return json({ groups: [] });
  return json({ groups: (await env.DB.prepare('SELECT g.id,g.name,g.code FROM groups g JOIN memberships m ON m.group_id=g.id WHERE m.user_id=?').bind(u.id).all()).results });
});
R('POST', '/api/groups', async ({ req, env, u }) => {
  if (!u) return err('Login required', 401); const name = s((await req.json()).name, 40).trim(); if (name.length < 2) return err('Name too short');
  const code = rnd(4); const r = await env.DB.prepare('INSERT INTO groups(name,code,owner) VALUES(?,?,?)').bind(name, code, u.id).run();
  await env.DB.prepare('INSERT INTO memberships(group_id,user_id) VALUES(?,?)').bind(r.meta.last_row_id, u.id).run(); return json({ id: r.meta.last_row_id, code });
});
R('POST', '/api/groups/join', async ({ req, env, u }) => {
  if (!u) return err('Login required', 401); const g = await env.DB.prepare('SELECT id,name FROM groups WHERE code=?').bind(s((await req.json()).code, 20).trim().toLowerCase()).first();
  if (!g) return err('No such group code', 404); await env.DB.prepare('INSERT OR IGNORE INTO memberships(group_id,user_id) VALUES(?,?)').bind(g.id, u.id).run(); return json({ group: g });
});

// ---- "Request a sefer": anyone can ask for a book to be added; same title = one row with a vote count. Contact stays private; the public list shows title/author/votes only.
const SEFER_DDL = 'CREATE TABLE IF NOT EXISTS sefer_requests(id INTEGER PRIMARY KEY, title TEXT NOT NULL, tkey TEXT NOT NULL UNIQUE, author TEXT, link TEXT, contact TEXT, votes INTEGER NOT NULL DEFAULT 1, status TEXT NOT NULL DEFAULT \'open\', created INTEGER NOT NULL, updated INTEGER NOT NULL)';
R('POST', '/api/sefer-request', async ({ req, env }) => {
  const b = await req.json().catch(() => ({}));
  if (b.website) return json({ ok: true }); // honeypot
  const title = String(b.title || '').replace(/\s+/g, ' ').trim().slice(0, 150);
  if (title.length < 2) return err('Please write the name of the sefer.', 400);
  const author = String(b.author || '').replace(/\s+/g, ' ').trim().slice(0, 100), contact = String(b.contact || '').trim().slice(0, 200);
  let link = String(b.link || '').trim().slice(0, 300); if (link && !/^https?:\/\/[^\s]+$/i.test(link)) link = '';
  if (/https?:\/\//i.test(title + ' ' + author)) return err('Please write only the name of the sefer (put a web link in the link field).', 400);
  await env.DB.prepare(SEFER_DDL).run();
  // light spam protection: honeypot above + 5 requests per IP per day
  try {
    const ip = req.headers.get('cf-connecting-ip') || 'x', now = Math.floor(Date.now() / 1000), bucket = 'sr:' + ip + ':' + Math.floor(now / 86400);
    const r = await env.DB.prepare('INSERT INTO ratelimit(k,n,exp) VALUES(?,1,?) ON CONFLICT(k) DO UPDATE SET n=n+1 RETURNING n').bind(bucket, now + 172800).first();
    if (r && r.n > 5) return err('Too many requests today - thank you, please try again tomorrow.', 429);
  } catch (e) { }
  const tkey = title.toLowerCase().replace(/[\u0591-\u05C7"'`\u05F3\u05F4.,;:!?()\-\s]/g, ''), t = Date.now();
  await env.DB.prepare('INSERT INTO sefer_requests(title,tkey,author,link,contact,created,updated) VALUES(?,?,?,?,?,?,?) ON CONFLICT(tkey) DO UPDATE SET votes=votes+1, updated=excluded.updated, author=COALESCE(NULLIF(sefer_requests.author,\'\'),excluded.author), link=COALESCE(NULLIF(sefer_requests.link,\'\'),excluded.link), contact=COALESCE(NULLIF(sefer_requests.contact,\'\'),excluded.contact)').bind(title, tkey, author, link, contact, t, t).run();
  return json({ ok: true });
});
R('GET', '/api/sefer-requests', async ({ env }) => {
  try {
    await env.DB.prepare(SEFER_DDL).run();
    const r = await env.DB.prepare('SELECT title,author,link,votes,status,created FROM sefer_requests ORDER BY (status=\'open\') DESC, votes DESC, created DESC LIMIT 200').all();
    return json({ requests: r.results });
  } catch (e) { return json({ requests: [] }); }
});
// ---- feedback (bug / feature) -> D1 + email (needs secrets RESEND_API_KEY and FEEDBACK_TO)
R('POST', '/api/feedback', async ({ req, env, u }) => {
  const b = await req.json().catch(() => ({}));
  if (b.website) return json({ ok: true }); // honeypot
  const kind = b.kind === 'feature' ? 'feature' : 'bug', msg = String(b.message || '').trim().slice(0, 4000);
  if (msg.length < 5) return err('Please write a few words about it.', 400);
  const contact = String(b.contact || '').slice(0, 200), page = String(b.page || '').slice(0, 300), ua = (req.headers.get('user-agent') || '').slice(0, 200);
  await env.DB.prepare('CREATE TABLE IF NOT EXISTS feedback(id INTEGER PRIMARY KEY, kind TEXT, message TEXT, contact TEXT, page TEXT, ua TEXT, user_id INTEGER, created INTEGER NOT NULL, emailed INTEGER DEFAULT 0)').run();
  const r = await env.DB.prepare('INSERT INTO feedback(kind,message,contact,page,ua,user_id,created) VALUES(?,?,?,?,?,?,?)').bind(kind, msg, contact, page, ua, u ? u.id : null, Date.now()).run();
  let emailed = false;
  if (env.RESEND_API_KEY && env.FEEDBACK_TO) {
    try {
      const esc = x => String(x).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
      const er = await fetch('https://api.resend.com/emails', { method: 'POST', headers: { authorization: 'Bearer ' + env.RESEND_API_KEY, 'content-type': 'application/json' },
        body: JSON.stringify({ from: 'Torah World <onboarding@resend.dev>', to: [env.FEEDBACK_TO], subject: (kind === 'bug' ? '[Bug] ' : '[Feature] ') + msg.slice(0, 60),
          html: `<p><b>${kind}</b> #${r.meta.last_row_id}</p><pre style="white-space:pre-wrap;font:inherit">${esc(msg)}</pre><p>Contact: ${esc(contact) || '-'}<br>Page: ${esc(page) || '-'}<br>${esc(ua)}</p>` }) });
      emailed = er.ok;
      if (emailed) await env.DB.prepare('UPDATE feedback SET emailed=1 WHERE id=?').bind(r.meta.last_row_id).run();
    } catch (e) { }
  }
  return json({ ok: true, emailed });
});
// ---- "helped me" on a visual: only a count. No name, no text, no mail. The browser sends a random number of its own; only a hash of it together with the visual is kept,
// so one browser counts once for each visual and its votes cannot be put together. Table: visual_votes, as in schema.sql; made at the first vote.
const VID = /^[a-z0-9][a-z0-9-]{2,59}$/;
const VOTE_DDL = ['CREATE TABLE IF NOT EXISTS visual_votes(work TEXT NOT NULL, visual TEXT NOT NULL, voter TEXT NOT NULL, created INTEGER NOT NULL, PRIMARY KEY(visual,voter)) WITHOUT ROWID', 'CREATE INDEX IF NOT EXISTS visual_votes_work ON visual_votes(work,visual)'];
R('GET', '/api/visual-votes', async ({ url, env }) => {
  const work = url.searchParams.get('work') || ''; if (!WORKS[work]) return err('bad ref');
  try { const r = await env.DB.prepare('SELECT visual,COUNT(*) c FROM visual_votes WHERE work=? GROUP BY visual').bind(work).all(); return json({ counts: Object.fromEntries(r.results.map(x => [x.visual, x.c])) }); }
  catch (e) { if (/no such table/i.test(String(e && e.message))) return json({ counts: {} }); return err('votes are not open now', 503); }
});
R('POST', '/api/visual-vote', async ({ req, env }) => {
  const b = await req.json().catch(() => ({})), work = String(b.work || ''), id = String(b.visual || ''), me = String(b.voter || '');
  if (!WORKS[work] || !VID.test(id) || !/^[0-9a-f]{32}$/.test(me)) return err('bad vote');
  const h = [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(id + ':' + me)))].map(x => x.toString(16).padStart(2, '0')).join('').slice(0, 32);
  try {
    for (const q of VOTE_DDL) await env.DB.prepare(q).run();
    if (b.on === false) await env.DB.prepare('DELETE FROM visual_votes WHERE visual=? AND voter=?').bind(id, h).run();
    else await env.DB.prepare('INSERT OR IGNORE INTO visual_votes(work,visual,voter,created) VALUES(?,?,?,?)').bind(work, id, h, Date.now()).run();
    const r = await env.DB.prepare('SELECT COUNT(*) c FROM visual_votes WHERE visual=? AND work=?').bind(id, work).first(); return json({ ok: true, count: r ? r.c : 0 });
  } catch (e) { return err('votes are not open now', 503); }
});
// ---- shiurim (user-submitted, rights attested; transcripts pasted or AI-made)
const RIGHTS_TEXT = 'v1: I confirm I have the right to share this shiur (it is mine, I have permission, or it is openly licensed). I understand it may be removed if reported.';
const LIC = ['own', 'permission', 'cc-by', 'cc-by-sa', 'cc-by-nc', 'public-domain'];
async function shTbl(env) { await env.DB.prepare('CREATE TABLE IF NOT EXISTS shiurim(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, title TEXT NOT NULL, speaker TEXT, topic TEXT, audio_url TEXT, source_url TEXT, license TEXT NOT NULL, transcript TEXT, tr_by TEXT, status TEXT DEFAULT \'ok\', reports INTEGER DEFAULT 0, created INTEGER NOT NULL)').run();
  for (const c of ['rights_text TEXT', 'ip_hash TEXT', 'ua TEXT', 'segs TEXT', 'tags TEXT']) { try { await env.DB.prepare('ALTER TABLE shiurim ADD COLUMN ' + c).run(); } catch (e) { } }
}
const okUrl = x => { try { const t = new URL(x); return t.protocol === 'https:' ? t.href.slice(0, 500) : ''; } catch { return ''; } };
R('GET', '/api/shiurim', async ({ url, env }) => {
  await shTbl(env); const q = (url.searchParams.get('q') || '').trim().slice(0, 80);
  let r;
  if (q) { const like = likeOf(q); r = await env.DB.prepare("SELECT id,title,speaker,topic,audio_url,source_url,license,tr_by,created,substr(transcript,max(1,instr(transcript,?2)-80),240) AS snip, (transcript IS NOT NULL AND transcript!='') AS has_tr FROM shiurim WHERE status='ok' AND (title LIKE ?1 OR speaker LIKE ?1 OR topic LIKE ?1 OR tags LIKE ?1 OR transcript LIKE ?1) ORDER BY id DESC LIMIT 40").bind(like, q).all(); }
  else r = await env.DB.prepare("SELECT id,title,speaker,topic,audio_url,source_url,license,tr_by,created,'' AS snip,(transcript IS NOT NULL AND transcript!='') AS has_tr FROM shiurim WHERE status='ok' ORDER BY id DESC LIMIT 60").all();
  return json({ items: r.results || [] });
});
R('GET', '/api/shiurim/:id', async ({ env, params }) => {
  await shTbl(env); const r = await env.DB.prepare("SELECT s.*,u.name AS by FROM shiurim s JOIN users u ON u.id=s.user_id WHERE s.id=? AND s.status='ok'").bind(+params.id).first();
  if (!r) return err('Not found', 404); delete r.user_id; return json(r);
});
R('POST', '/api/shiurim', async ({ req, env, u }) => {
  if (!u) return err('Log in to add a shiur', 401); await shTbl(env);
  const b = await req.json().catch(() => ({}));
  const title = s(b.title, 200).trim(), license = LIC.includes(b.license) ? b.license : '';
  if (title.length < 3) return err('Please add a title'); if (!license || b.rights !== true) return err('Please confirm you have the right to share this shiur and choose a license');
  const audio = b.audio_url ? okUrl(b.audio_url) : '', src = b.source_url ? okUrl(b.source_url) : '';
  if (b.audio_url && !audio) return err('Audio link must be a valid https:// link'); if (!audio && !String(b.transcript || '').trim()) return err('Add an audio link or a transcript');
  const ipRaw = req.headers.get('cf-connecting-ip') || '', ipHash = [...new Uint8Array(await crypto.subtle.digest('SHA-256', enc.encode('tw-shiur|' + ipRaw)))].slice(0, 10).map(x => x.toString(16).padStart(2, '0')).join('');   // audit trail: who confirmed, when, from which (hashed) address, what exact wording
  const r = await env.DB.prepare('INSERT INTO shiurim(user_id,title,speaker,topic,audio_url,source_url,license,transcript,tr_by,created,rights_text,ip_hash,ua) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)')
    .bind(u.id, title, s(b.speaker, 120), s(b.topic, 120), audio, src, license, String(b.transcript || '').slice(0, 200000) || null, b.transcript ? 'author' : null, now(), RIGHTS_TEXT + ' [license chosen: ' + license + ']', ipHash, (req.headers.get('user-agent') || '').slice(0, 200)).run();
  return json({ id: r.meta.last_row_id });
});
R('POST', '/api/shiurim/:id/report', async ({ env, params, u }) => {
  if (!u) return err('Log in to report', 401); await shTbl(env);
  await env.DB.prepare("UPDATE shiurim SET reports=reports+1, status=CASE WHEN reports+1>=3 THEN 'hidden' ELSE status END WHERE id=?").bind(+params.id).run(); return json({ ok: true });
});
R('POST', '/api/shiurim/:id/transcribe', async ({ env, params, u }) => {
  if (!u) return err('Log in first', 401); await shTbl(env);
  const r = await env.DB.prepare("SELECT * FROM shiurim WHERE id=? AND status='ok'").bind(+params.id).first();
  if (!r) return err('Not found', 404); if (r.user_id !== u.id) return err('Only the person who added this shiur can transcribe it', 403);
  if (!r.audio_url) return err('No audio link on this shiur'); if (!env.AI) return err('AI transcription is not enabled on this site yet', 503);
  const head = await fetch(r.audio_url, { method: 'HEAD' }).catch(() => null); const len = head && +head.headers.get('content-length') || 0;
  if (len > 24e6) return err('Audio file is too large for automatic transcription (max ~24 MB). Paste a transcript instead.');
  const a = await fetch(r.audio_url); if (!a.ok) return err('Could not download the audio');
  const buf = new Uint8Array(await a.arrayBuffer()); if (buf.length > 24e6) return err('Audio file is too large (max ~24 MB)');
  let bin2 = ''; for (let i = 0; i < buf.length; i += 32768) bin2 += String.fromCharCode.apply(null, buf.subarray(i, i + 32768));
  let out; try { out = await env.AI.run('@cf/openai/whisper-large-v3-turbo', { audio: btoa(bin2), language: 'he' }); } catch (e) { return err('Transcription failed: ' + String(e.message || e).slice(0, 120), 502); }
  const text = String(out.text || '').trim(); if (!text) return err('No speech was recognized');
  let segs = (out.segments || []).map(x => [Math.round((+x.start || 0) * 10) / 10, String(x.text || '').trim()]).filter(x => x[1]);
  if (!segs.length && out.vtt) segs = [...String(out.vtt).matchAll(/(\d+):(\d+):?(\d*)\.?\d*\s*-->[^\n]*\n([^\n]+)/g)].map(m => [m[3] === '' ? (+m[1]) * 60 + (+m[2]) : (+m[1]) * 3600 + (+m[2]) * 60 + (+m[3]), m[4].trim()]);
  await env.DB.prepare("UPDATE shiurim SET transcript=?, tr_by='AI (Whisper) - may contain errors', segs=?, tags=? WHERE id=?").bind(text.slice(0, 200000), segs.length ? JSON.stringify(segs).slice(0, 900000) : null, autoTags(text).join(','), r.id).run();
  return json({ ok: true, chars: text.length });
});
R('GET', '/api/shiurim/:id/find', async ({ url, env, params }) => {   // locate where a word/phrase is said: [{t: seconds, text}]
  await shTbl(env); const q = (url.searchParams.get('q') || '').trim().slice(0, 60); if (q.length < 2) return json({ hits: [] });
  const r = await env.DB.prepare("SELECT segs FROM shiurim WHERE id=? AND status='ok'").bind(+params.id).first(); if (!r) return err('Not found', 404);
  const segs = r.segs ? JSON.parse(r.segs) : [], nq = q.toLowerCase().replace(/[\u0591-\u05c7]/g, '');
  return json({ hits: segs.filter(x => x[1].toLowerCase().replace(/[\u0591-\u05c7]/g, '').includes(nq)).slice(0, 50).map(x => ({ t: x[0], text: x[1] })) });
});
R('POST', '/api/shiurim/:id/segments', async ({ req, env, params }) => {   // for long audio transcribed offline by the agent: Authorization: Bearer HW_AGENT_TOKEN; body {segs:[[sec,text],...], by, tags}
  const tk = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, ''); if (!env.HW_AGENT_TOKEN || tk !== env.HW_AGENT_TOKEN) return err('agent token required', 401);
  await shTbl(env); const b = await req.json().catch(() => ({})); const segs = (Array.isArray(b.segs) ? b.segs : []).map(x => [Math.round((+x[0] || 0) * 10) / 10, s(x[1], 600)]).filter(x => x[1]);
  if (!segs.length) return err('no segments'); const text = segs.map(x => x[1]).join(' ');
  await env.DB.prepare('UPDATE shiurim SET transcript=?, segs=?, tags=?, tr_by=? WHERE id=?').bind(text.slice(0, 400000), JSON.stringify(segs).slice(0, 1900000), s(b.tags, 300) || autoTags(text).join(','), s(b.by, 100) || 'AI - may contain errors', +params.id).run(); return json({ ok: true, n: segs.length });
});
// ---- chavrusa
R('POST', '/api/notes/:id/report', async ({ req, env, u, params }) => {
  if (!u) return err('Log in to report', 401);
  const b = await req.json().catch(() => ({}));
  await env.DB.prepare('INSERT OR IGNORE INTO reports(note_id,user_id,reason,created) VALUES(?,?,?,?)').bind(+params.id, u.id, String(b.reason || '').slice(0, 300), Date.now()).run();
  return json({ ok: true });
});
R('GET', '/api/chavrusa', async ({ url, env }) => {
  const t = url.searchParams.get('topic');
  const w = ["c.status='open'"], b = []; if (t) { w.push('(c.topic LIKE ? OR c.ref_label LIKE ? OR c.details LIKE ?)'); b.push(...Array(3).fill(likeOf(s(t, 40)))); }
  const rows = await env.DB.prepare(`SELECT c.id,c.topic,c.ref_label,c.when_text,c.tz,c.lang,c.level_wanted,c.details,c.link,c.created,us.name author,us.level,(SELECT COUNT(*) FROM responses r WHERE r.chav_id=c.id) responses FROM chavrusa c JOIN users us ON us.id=c.user_id WHERE ${w.join(' AND ')} ORDER BY c.created DESC LIMIT 100`).bind(...b).all();
  return json({ posts: rows.results });
});
R('POST', '/api/chavrusa', async ({ req, env, u }) => {
  if (!u) return err('Login required', 401); const b = await req.json();
  const topic = s(b.topic, 100).trim(), when = s(b.when_text, 100).trim(); if (!topic || !when) return err('Topic and time required');
  const r = await env.DB.prepare('INSERT INTO chavrusa(user_id,topic,ref_label,when_text,tz,lang,level_wanted,details,link,created) VALUES(?,?,?,?,?,?,?,?,?,?)')
    .bind(u.id, topic, s(b.ref_label, 100), when, s(b.tz, 40), s(b.lang, 20), s(b.level_wanted, 20), s(b.details, 1000), '', now()).run();
  const id = r.meta.last_row_id;
  await env.DB.prepare('UPDATE chavrusa SET link=? WHERE id=?').bind('https://meet.jit.si/TorahWorld-' + id + '-' + rnd(3), id).run();
  return json({ id });
});
R('POST', '/api/chavrusa/:id/respond', async ({ req, env, u, params }) => {
  if (!u) return err('Login required', 401); const m = s((await req.json()).message, 500).trim(); if (!m) return err('Write a message');
  const c = await env.DB.prepare('SELECT user_id FROM chavrusa WHERE id=?').bind(int(params.id)).first(); if (!c) return err('missing', 404);
  if (c.user_id === u.id) return err("That's your own post");
  await env.DB.prepare('INSERT INTO responses(chav_id,user_id,message,created) VALUES(?,?,?,?)').bind(int(params.id), u.id, m, now()).run(); return json({ ok: 1 });
});
R('POST', '/api/chavrusa/:id/close', async ({ env, u, params }) => {
  if (!u) return err('Login required', 401);
  await env.DB.prepare("UPDATE chavrusa SET status='closed' WHERE id=? AND user_id=?").bind(int(params.id), u.id).run(); return json({ ok: 1 });
});
R('GET', '/api/inbox', async ({ env, u }) => {
  if (!u) return json({ mine: [], sent: [] });
  const mine = await env.DB.prepare('SELECT r.id,r.message,r.created,us.name,us.level,c.id chav_id,c.topic,c.link FROM responses r JOIN chavrusa c ON c.id=r.chav_id JOIN users us ON us.id=r.user_id WHERE c.user_id=? ORDER BY r.created DESC LIMIT 50').bind(u.id).all();
  const sent = await env.DB.prepare('SELECT r.id,r.message,r.created,c.id chav_id,c.topic,c.link FROM responses r JOIN chavrusa c ON c.id=r.chav_id WHERE r.user_id=? ORDER BY r.created DESC LIMIT 50').bind(u.id).all();
  return json({ mine: mine.results, sent: sent.results });
});

// Basic abuse protection: per-IP / per-user counters in D1 (fails open if D1 errors).
async function limited(req, env, path, u) {
  try {
    const ip = req.headers.get('cf-connecting-ip') || 'x';
    const auth = /^\/api\/(register|login)$/.test(path);
    const key = (auth ? 'a:' : 'w:') + (auth ? ip : (u ? 'u' + u.id : ip));
    const win = auth ? 600 : 60, max = auth ? 10 : 40, now = Math.floor(Date.now() / 1000);
    const bucket = key + ':' + Math.floor(now / win);
    const r = await env.DB.prepare('INSERT INTO ratelimit(k,n,exp) VALUES(?,1,?) ON CONFLICT(k) DO UPDATE SET n=n+1 RETURNING n').bind(bucket, now + win * 2).first();
    if (Math.random() < 0.02) await env.DB.prepare('DELETE FROM ratelimit WHERE exp<?').bind(now).run();
    return r && r.n > max;
  } catch (e) { return false; }
}
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname.startsWith('/img/')) { // page photos, our own copies in R2
      const key = url.pathname.slice(1); if (!IMG_KEY.test(key) || (req.method !== 'GET' && req.method !== 'HEAD')) return new Response('not found', { status: 404 });
      if ((await withdrawn(env)).has(key.split('/')[1])) return new Response('not found', { status: 404 });
      const o = await env.R2.get(key, { onlyIf: req.headers }); if (!o) return new Response('not found', { status: 404 });
      const hd = { 'content-type': 'image/webp', 'cache-control': 'public, max-age=2592000', etag: o.httpEtag, 'x-content-type-options': 'nosniff' };
      return o.body ? new Response(req.method === 'HEAD' ? null : o.body, { headers: hd }) : new Response(null, { status: 304, headers: hd });
    }
    if (url.pathname.startsWith('/offline/')) return offline(req, env, url.pathname.slice(9));
    if (!url.pathname.startsWith('/api/')) {
      const a = ASSETS[url.pathname] || ASSETS['/index.html'];
      const font = url.pathname.startsWith('/fonts/');
      let body = a.body;
      if (a.b64) { bin[url.pathname] = bin[url.pathname] || Uint8Array.from(atob(a.b64), c => c.charCodeAt(0)); body = bin[url.pathname]; }
      return new Response(body, { headers: { 'content-type': a.type, 'cache-control': font ? 'public, max-age=31536000, immutable' : 'no-cache' } });
    }
    try {
      const gone = await withdrawn(env); if (gone.has(url.searchParams.get('work'))) return err('not found', 404);
      const u = await me(req, env);
      if (url.pathname.startsWith('/api/topics')) { const namesOk = (o, ...x) => json(JSON.parse(JSON.stringify(o).replace(/\bGod\b/g, 'G-d').replace(/\bLORD\b/g, 'L-RD')), ...x); // owner's rule: holy names are never spelled out
        const tr = await topicsApi({ req, env, url, u, json: namesOk, err, limited }); if (tr) return tr; }
      if (url.pathname.startsWith('/api/phone')) { const pr = await phoneApi({ req, env, url }); if (pr) return pr; }
      if (url.pathname.startsWith('/api/hw')) { if (req.method === 'POST' && !url.pathname.startsWith('/api/hw/agent') && req.headers.get('origin') && new URL(req.headers.get('origin')).host !== url.host) return err('bad origin', 403); const hr = await hwApi({ req, env, url, u, json, err }); if (hr) return hr; }
      if (url.pathname.startsWith('/api/chav/')) {
        if (req.method === 'POST') { if (req.headers.get('origin') && new URL(req.headers.get('origin')).host !== url.host) return err('bad origin', 403); if (await limited(req, env, url.pathname, u)) return err('Too many requests - please wait a few minutes and try again.', 429); }
        return await chavApi({ req, env, url, u, json, err });
      }
      for (const [m, re, f] of routes) {
        if (m !== req.method) continue;
        const mt = re.exec(url.pathname);
        if (mt) {
          if (m === 'POST' && req.headers.get('origin') && new URL(req.headers.get('origin')).host !== url.host) return err('bad origin', 403);
          if (m === 'POST') { const rl = await limited(req, env, url.pathname, u); if (rl) return err('Too many requests - please wait a few minutes and try again.', 429); }
          return await f({ req, env, url, u, params: mt.groups || {} });
        }
      }
      return err('not found', 404);
    } catch (e) { return err('Server error: ' + (e.message || e), 500); }
  }
};
