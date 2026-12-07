// Handwriting -> text. Users upload photos of handwritten pages; a separate agent (Claude Code scheduled task) polls for jobs,
// reads the images, transcribes, re-checks unclear parts, and posts the text back. The site then shows it to the user.
//  User:   POST /api/hw (multipart: title, lang, hint, files)  ·  GET /api/hw (mine)  ·  GET /api/hw/:id  ·  GET /api/hw/:id/img/:n
//          POST /api/hw/:id/retry {hint}  ·  POST /api/hw/:id/note  ·  POST /api/hw/:id/delete
//  Agent:  Authorization: Bearer <HW_AGENT_TOKEN>  GET /api/hw/agent/pending  ·  POST /api/hw/agent/:id/claim  ·  GET /api/hw/agent/:id/img/:n  ·  POST /api/hw/agent/:id/result
// Images live in R2 under hw/<id>/<n> (private; only owner + agent can read). Deleted when the user deletes the job or 30 days after completion (cron not required: lazy purge on list).
const MAXF = 8e6, MAXN = 12, TYPES = { 'image/jpeg': 'jpg', 'image/png': 'png', 'image/webp': 'webp', 'image/heic': 'heic', 'image/heif': 'heic' };
const s = (v, n) => String(v ?? '').slice(0, n);
async function tbl(env) {
  await env.DB.prepare("CREATE TABLE IF NOT EXISTS hw_jobs(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, title TEXT, lang TEXT, hint TEXT, pages INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'queued', round INTEGER NOT NULL DEFAULT 0, text TEXT, unclear TEXT, agent_note TEXT, created INTEGER NOT NULL, updated INTEGER NOT NULL, claimed INTEGER, done INTEGER, exts TEXT)").run();
  try { await env.DB.prepare('ALTER TABLE hw_jobs ADD COLUMN train_ok INTEGER DEFAULT 0').run(); } catch (e) { }
  await env.DB.prepare('CREATE INDEX IF NOT EXISTS hw_status ON hw_jobs(status,created)').run();
}
const pub = r => ({ id: r.id, title: r.title, lang: r.lang, hint: r.hint, pages: r.pages, status: r.status, round: r.round, created: r.created, updated: r.updated, done: r.done });
async function purgeKeys(env, r) { const ex = (r.exts || '').split(','); for (let i = 0; i < r.pages; i++) await env.R2.delete(`hw/${r.id}/${i}.${ex[i] || 'jpg'}`).catch(() => { }); }
async function agentOk(req, env) {
  const t = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');
  if (!env.HW_AGENT_TOKEN || t.length < 20) return false;
  const a = new TextEncoder().encode(t), b = new TextEncoder().encode(env.HW_AGENT_TOKEN);
  if (a.length !== b.length) return false; let d = 0; for (let i = 0; i < a.length; i++) d |= a[i] ^ b[i]; return d === 0;
}
export async function hwApi({ req, env, url, u, json, err }) {
  const p = url.pathname, m = req.method;
  const mt = /^\/api\/hw(?:\/(agent))?(?:\/(pending|\d+))?(?:\/(img|claim|result|retry|note|delete))?(?:\/(\d+))?$/.exec(p);
  if (!mt) return null;
  const [, agent, idOrPending, act, n] = mt, id = /^\d+$/.test(idOrPending || '') ? +idOrPending : null;
  await tbl(env);
  const now = Math.floor(Date.now() / 1000);
  // ---------- agent side
  if (agent) {
    if (!(await agentOk(req, env))) return err('agent token required', 401);
    if (m === 'GET' && idOrPending === 'pending' && !act) {
      // jobs waiting, plus jobs claimed >40 min ago (agent died)
      const r = await env.DB.prepare("SELECT * FROM hw_jobs WHERE status='queued' OR (status='working' AND claimed<?) ORDER BY created LIMIT 10").bind(now - 2400).all();
      return json({ jobs: (r.results || []).map(x => ({ ...pub(x), exts: x.exts, train_ok: x.train_ok || 0, prior_text: x.text, prior_unclear: x.unclear ? JSON.parse(x.unclear) : null })) });
    }
    if (!id) return err('not found', 404);
    const j = await env.DB.prepare('SELECT * FROM hw_jobs WHERE id=?').bind(id).first(); if (!j) return err('not found', 404);
    if (m === 'GET' && act === 'img') { const ex = (j.exts || '').split(',')[+n] || 'jpg'; const o = await env.R2.get(`hw/${id}/${+n}.${ex}`); if (!o) return err('no image', 404); return new Response(o.body, { headers: { 'content-type': o.httpMetadata?.contentType || 'image/jpeg', 'cache-control': 'no-store' } }); }
    if (m === 'POST' && act === 'claim') { const r = await env.DB.prepare("UPDATE hw_jobs SET status='working', claimed=?, updated=? WHERE id=? AND (status='queued' OR (status='working' AND claimed<?))").bind(now, now, id, now - 2400).run(); return json({ ok: r.meta.changes > 0 }); }
    if (m === 'POST' && act === 'result') {
      const b = await req.json().catch(() => ({})); const text = s(b.text, 400000);
      const unclear = Array.isArray(b.unclear) ? b.unclear.slice(0, 200).map(x => ({ page: +x.page || 1, line: s(x.line, 20), text: s(x.text, 200), note: s(x.note, 300) })) : [];
      const st = b.status === 'failed' ? 'failed' : (unclear.length ? 'review' : 'done');
      await env.DB.prepare('UPDATE hw_jobs SET status=?, text=?, unclear=?, agent_note=?, round=round+1, updated=?, done=? WHERE id=?').bind(st, text, JSON.stringify(unclear), s(b.note, 600), now, now, id).run();
      return json({ ok: true, status: st });
    }
    return err('not found', 404);
  }
  // ---------- user side
  if (!u) return err('Log in first', 401);
  if (m === 'POST' && !idOrPending && !act) {
    const open = await env.DB.prepare("SELECT COUNT(*) c FROM hw_jobs WHERE user_id=? AND status IN ('queued','working')").bind(u.id).first();
    if (open.c >= 3) return err('You already have 3 pages-sets waiting. Please wait for one to finish.');
    const day = await env.DB.prepare('SELECT COUNT(*) c FROM hw_jobs WHERE user_id=? AND created>?').bind(u.id, now - 86400).first();
    if (day.c >= 10) return err('Daily limit reached (10 uploads). Try again tomorrow.');
    let fd; try { fd = await req.formData(); } catch { return err('Upload failed - send photos as a form'); }
    const files = fd.getAll('files').filter(f => f && typeof f !== 'string'); if (!files.length) return err('Add at least one photo'); if (files.length > MAXN) return err('Max ' + MAXN + ' pages per upload');
    for (const f of files) { if (!TYPES[f.type]) return err('Photos must be JPG, PNG, WebP or HEIC'); if (f.size > MAXF) return err('Each photo must be under 8 MB'); }
    if (String(fd.get('rights')) !== 'yes') return err('Please confirm the pages are yours or you may have them transcribed');
    const exts = files.map(f => TYPES[f.type]);
    const r = await env.DB.prepare('INSERT INTO hw_jobs(user_id,title,lang,hint,pages,status,created,updated,exts,train_ok) VALUES(?,?,?,?,?,?,?,?,?,?)').bind(u.id, s(fd.get('title'), 120) || 'Handwritten pages', s(fd.get('lang'), 20) || 'he', s(fd.get('hint'), 600), files.length, 'queued', now, now, exts.join(','), String(fd.get('train')) === 'yes' ? 1 : 0).run();
    const jid = r.meta.last_row_id;
    for (let i = 0; i < files.length; i++) await env.R2.put(`hw/${jid}/${i}.${exts[i]}`, await files[i].arrayBuffer(), { httpMetadata: { contentType: files[i].type } });
    return json({ id: jid });
  }
  if (m === 'GET' && !idOrPending) {
    const r = await env.DB.prepare('SELECT * FROM hw_jobs WHERE user_id=? ORDER BY id DESC LIMIT 50').bind(u.id).all();
    return json({ jobs: (r.results || []).map(pub), agent: !!env.HW_AGENT_TOKEN });
  }
  if (!id) return err('not found', 404);
  const j = await env.DB.prepare('SELECT * FROM hw_jobs WHERE id=? AND user_id=?').bind(id, u.id).first(); if (!j) return err('not found', 404);
  if (m === 'GET' && !act) return json({ ...pub(j), text: j.text, unclear: j.unclear ? JSON.parse(j.unclear) : [], agent_note: j.agent_note });
  if (m === 'GET' && act === 'img') { const ex = (j.exts || '').split(',')[+n] || 'jpg'; const o = await env.R2.get(`hw/${id}/${+n}.${ex}`); if (!o) return err('image deleted', 404); return new Response(o.body, { headers: { 'content-type': o.httpMetadata?.contentType || 'image/jpeg', 'cache-control': 'private, max-age=600' } }); }
  if (m === 'POST' && act === 'retry') {
    if (!['review', 'done', 'failed'].includes(j.status)) return err('Still being processed');
    const b = await req.json().catch(() => ({}));
    await env.DB.prepare("UPDATE hw_jobs SET status='queued', hint=?, updated=? WHERE id=?").bind(s((j.hint ? j.hint + '\n' : '') + 'User correction/request (round ' + (j.round + 1) + '): ' + s(b.hint, 600), 1500), now, id).run(); return json({ ok: true });
  }
  if (m === 'POST' && act === 'note') {   // save the result as a private note of the user (not anchored to a book unless ref is given)
    if (!j.text) return err('No text yet');
    const b = await req.json().catch(() => ({})); const work = /^[a-z]{3,14}-[a-z0-9-]{1,120}$/.test(b.work || '') ? b.work : 'personal', sec = work === 'personal' ? 'handwriting' : s(b.sec, 60), idx = work === 'personal' ? id : (+b.idx || 0);
    const r = await env.DB.prepare("INSERT INTO notes(user_id,work,sec,idx,kind,title,body,visibility,tags,level,created) VALUES(?,?,?,?,'note',?,?,'private',?,?,?)").bind(u.id, work, sec, idx, s(j.title, 120), j.text.slice(0, 100000), 'handwriting', u.level, now).run();
    return json({ ok: true, note: r.meta.last_row_id });
  }
  if (m === 'POST' && act === 'delete') { await purgeKeys(env, j); await env.DB.prepare('DELETE FROM hw_jobs WHERE id=?').bind(id).run(); return json({ ok: true }); }
  return err('not found', 404);
}
