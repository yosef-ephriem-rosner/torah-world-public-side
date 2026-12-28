// The votes on the visuals, against the REAL worker with a real SQLite in memory (node:sqlite) in place of D1. Usage: node --experimental-sqlite tests/visual_votes.mjs
import fs from 'node:fs'; import assert from 'node:assert'; import { DatabaseSync } from 'node:sqlite'; import worker from '../worker/index.js';
const make = tables => { const d = new DatabaseSync(':memory:'); for (const q of fs.readFileSync('schema.sql', 'utf8').split('\n').filter(l => (tables && /visual_votes/.test(l)) || /ratelimit\(k/.test(l))) d.exec(q);
  const p = q => { let a = []; const o = { bind: (...x) => (a = x, o), all: async () => ({ results: d.prepare(q).all(...a) }), first: async () => d.prepare(q).get(...a) ?? null, run: async () => ({ meta: d.prepare(q).run(...a) }) }; return o; }; return { raw: d, prepare: p, batch: async l => Promise.all(l.map(x => x.all())) }; };
const cat = JSON.stringify({ books: [{ id: 'tanakh-exodus', title: 'x', he: 'x', secs: ['7'] }] }), R2 = { async get(k) { return /catalog/.test(k) ? { body: cat, async json() { return JSON.parse(cat); }, async text() { return cat; } } : null; }, async list() { return { objects: [{ key: 'catalog.json', etag: 'a', size: 1 }] }; } };
const call = async (DB, m, path, body, ip = '1.1.1.1') => { const r = await worker.fetch(new Request('https://x.test' + path, { method: m, headers: { 'content-type': 'application/json', 'cf-connecting-ip': ip }, body: body && JSON.stringify(body) }), { DB, R2 }); return [r.status, await r.json()]; };
const DB = make(true), A = 'a'.repeat(32), B = 'b'.repeat(32), v = (voter, on) => ({ work: 'tanakh-exodus', visual: 'ex-makkos', voter, on }), P = '/api/visual-vote', G = '/api/visual-votes?work=tanakh-exodus';
assert.deepEqual((await call(DB, 'GET', G)), [200, { counts: {} }]);
assert.equal((await call(DB, 'POST', P, v(A)))[1].count, 1); assert.equal((await call(DB, 'POST', P, v(A)))[1].count, 1, 'one browser counts once'); assert.equal((await call(DB, 'POST', P, v(B)))[1].count, 2);
assert.equal((await call(DB, 'GET', G))[1].counts['ex-makkos'], 2); assert.equal((await call(DB, 'POST', P, v(A, false)))[1].count, 1, 'taken back');
for (const bad of [{ ...v(A), visual: 'X"; DROP' }, { ...v(A), voter: 'me' }, { ...v(A), work: 'nothing' }, {}]) assert.equal((await call(DB, 'POST', P, bad))[0], 400);
const rows = DB.raw.prepare('SELECT * FROM visual_votes').all(); assert.ok(!JSON.stringify(rows).includes(B), 'the number of the browser is not kept');
const E = make(false); assert.deepEqual(await call(E, 'GET', G), [200, { counts: {} }], 'no table yet: no votes'); assert.equal((await call(E, 'POST', P, v(A)))[1].count, 1, 'the first vote makes the table'); assert.equal((await call(E, 'GET', G))[1].counts['ex-makkos'], 1);
let last; for (let i = 0; i < 45; i++) last = (await call(DB, 'POST', P, v(A), '9.9.9.9'))[0]; assert.equal(last, 429, 'rate limit');
console.log('votes: all passed');
