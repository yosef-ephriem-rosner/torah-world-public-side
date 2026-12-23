// The site's own database schema in SQLite (sql.js), kept in this browser (IndexedDB). Notes, Q&A, shiurim etc. of this computer only.
import initSqlJs from 'sql.js/dist/sql-wasm-inline.js';
import SCHEMA from '../../schema.sql';
let db = null, ready = null, tm = 0; const NAME = 'torah-world-offline';
const idb = (mode, f) => new Promise((ok, bad) => { const o = indexedDB.open(NAME, 1); o.onupgradeneeded = () => o.result.createObjectStore('f'); o.onerror = () => bad(o.error); o.onsuccess = () => { const t = o.result.transaction('f', mode), r = f(t.objectStore('f')); t.oncomplete = () => { o.result.close(); ok(r && r.result); }; t.onerror = () => bad(t.error); }; });
const save = () => { clearTimeout(tm); tm = setTimeout(flush, 250); };
export async function flush() { clearTimeout(tm); if (db) try { await idb('readwrite', s => s.put(db.export(), 'db')); } catch (e) { console.warn('notes could not be saved', e); window.toast && window.toast('Notes could not be saved in this browser: ' + e.message); } }
function setup() { db.run(SCHEMA); const n = db.exec('SELECT COUNT(*) FROM users')[0].values[0][0]; if (!n) db.run("INSERT INTO users(id,name,level,salt,hash,created) VALUES(1,'אני · Me','student','-','-',0)"); }
export function open() {
  return ready = ready || (async () => { const SQL = await initSqlJs({}); let old = null; try { old = await idb('readonly', s => s.get('db')); } catch { } db = old ? new SQL.Database(old) : new SQL.Database(); open.SQL = SQL; setup(); })();
}
addEventListener('pagehide', () => { if (tm) flush(); });
export async function exportFile() { await open(); return db.export(); }
export async function importFile(u8) { await open(); const n = new open.SQL.Database(u8); n.exec('SELECT id,body FROM notes LIMIT 1'); n.exec('SELECT name FROM users WHERE id=1'); db.close(); db = n; setup(); await flush(); }
const val = v => v === undefined ? null : typeof v === 'boolean' ? +v : v;
class St {
  constructor(sql, b = []) { this.sql = sql; this.b = b; }
  bind(...b) { return new St(this.sql, b.map(val)); }
  async all() {
    await open(); const s = db.prepare(this.sql), out = []; try { s.bind(this.b); while (s.step()) out.push(s.getAsObject()); } finally { s.free(); }
    const w = /^\s*(insert|update|delete|create|replace)/i.test(this.sql); if (w) save();
    return { results: out, success: true, meta: { last_row_id: w ? db.exec('SELECT last_insert_rowid()')[0].values[0][0] : 0, changes: w ? db.getRowsModified() : 0 } };
  }
  async first(col) { const r = (await this.all()).results[0]; return r ? (col ? r[col] : r) : null; }
  run() { return this.all(); }
}
export const DB = { prepare: q => new St(q), async batch(l) { const o = []; for (const s of l) o.push(await s.all()); return o; } };
