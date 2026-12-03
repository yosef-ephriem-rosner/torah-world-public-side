// Query -> topic evaluation of worker/topics.js (words + meaning) against a shard dir: node tests/topics_eval.mjs <shardDir> [queries.json] [--words]
import fs from 'node:fs'; import { prepare, searchTopics, findTopics } from '../worker/topics.js';
const dir = process.argv[2], file = process.argv[3] && !process.argv[3].startsWith('--') ? process.argv[3] : './topics_eval.json', wordsOnly = process.argv.includes('--words');
const idx = JSON.parse(fs.readFileSync(dir + '/topics/index.json', 'utf8')); const S = prepare(idx);
let ACCT = null;
const env = wordsOnly ? {} : { R2: { async get(k) { const f = dir + '/' + k; if (!fs.existsSync(f)) return null; const b = fs.readFileSync(f); return { async json() { return JSON.parse(b.toString()); } }; } },
  AI: { async run(model, body) { ACCT = ACCT || (await (await fetch('https://api.cloudflare.com/client/v4/accounts', { headers: { authorization: 'Bearer dummy' } })).json()).result[0].id; const r = await fetch(`https://api.cloudflare.com/client/v4/accounts/${ACCT}/ai/run/${model}`, { method: 'POST', headers: { authorization: 'Bearer dummy', 'content-type': 'application/json' }, body: JSON.stringify(body) }); return (await r.json()).result; } } };
const cases = JSON.parse(fs.readFileSync(new URL(file, import.meta.url), 'utf8')); let h1 = 0, h3 = 0, miss = [], via = {};
for (const [q, want] of cases) {
  const r = (wordsOnly ? searchTopics(S, q, 5) : await findTopics(env, S, q, 5)).filter(x => x.score >= 0.6), ids = r.map(x => x.id);
  if (r[0]) via[r[0].how || 'words'] = (via[r[0].how || 'words'] || 0) + 1;
  if (ids[0] === want) h1++; if (ids.slice(0, 3).includes(want)) h3++; else miss.push(`${q} -> want ${want}, got ${ids.slice(0, 3).join(',') || '-'}`);
}
console.log(`${file} queries ${cases.length}  hit@1 ${(h1 / cases.length * 100).toFixed(0)}%  hit@3 ${(h3 / cases.length * 100).toFixed(0)}%  top-by ${JSON.stringify(via)}`); console.log(miss.join('\n'));
