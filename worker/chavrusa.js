// Chavrusa finder: profile + weekly times, instant match, set times, invite links, and the room (messages + call set-up between exactly two people).
// Tables are made on first use. A match with a stranger is always man with man, woman with woman; a personal invite link has no such limit (the two know each other).
const now = () => Math.floor(Date.now() / 1000), s = (v, n) => String(v ?? '').trim().slice(0, n), WAIT = 25;
const CATS = ['gemara', 'dafyomi', 'mishna', 'chumash', 'halacha', 'mussar', 'chassidus', 'any'], LANGS = ['he', 'en', 'yi'], LENS = [15, 30, 45, 60, 90, 120];
const pick = (v, all, max = 9) => [...new Set((Array.isArray(v) ? v : String(v || '').split(',')).map(String))].filter(x => all.includes(x)).slice(0, max);
const code = n => [...crypto.getRandomValues(new Uint8Array(n))].map(b => 'abcdefghjkmnpqrstuvwxyz23456789'[b % 31]).join('');
const work = v => (/^[a-z]{3,14}-[a-z0-9-]{1,120}$/.test(v || '') ? v : ''), sect = v => (/^[0-9A-Za-z._ -]{1,40}$/.test(v || '') ? v : '');
const tzOk = z => { try { new Intl.DateTimeFormat('en', { timeZone: z }); return z; } catch { return 'UTC'; } };
let made = false;
async function tables(env) {
  if (made) return;
  await env.DB.batch([
    'CREATE TABLE IF NOT EXISTS chav_profile(user_id INTEGER PRIMARY KEY, g TEXT NOT NULL, cats TEXT NOT NULL, langs TEXT NOT NULL, tz TEXT NOT NULL, avail TEXT NOT NULL, len INTEGER NOT NULL, about TEXT, shown INTEGER NOT NULL DEFAULT 1, updated INTEGER NOT NULL)',
    'CREATE TABLE IF NOT EXISTS chav_live(user_id INTEGER PRIMARY KEY, g TEXT NOT NULL, cats TEXT NOT NULL, langs TEXT NOT NULL, topic TEXT, work TEXT, sec TEXT, len INTEGER NOT NULL, since INTEGER NOT NULL, seen INTEGER NOT NULL, sess INTEGER)',
    "CREATE TABLE IF NOT EXISTS chav_session(id INTEGER PRIMARY KEY, a INTEGER NOT NULL, b INTEGER, kind TEXT NOT NULL, topic TEXT, work TEXT, sec TEXT, start INTEGER, len INTEGER, weekly INTEGER NOT NULL DEFAULT 0, tz TEXT, status TEXT NOT NULL, turn INTEGER, code TEXT UNIQUE, room TEXT NOT NULL, created INTEGER NOT NULL, updated INTEGER NOT NULL, seen_a INTEGER, seen_b INTEGER)",
    'CREATE INDEX IF NOT EXISTS chs_a ON chav_session(a,updated)', 'CREATE INDEX IF NOT EXISTS chs_b ON chav_session(b,updated)',
    'CREATE TABLE IF NOT EXISTS chav_msg(id INTEGER PRIMARY KEY, sess INTEGER NOT NULL, user_id INTEGER NOT NULL, kind TEXT NOT NULL, body TEXT NOT NULL, created INTEGER NOT NULL)', 'CREATE INDEX IF NOT EXISTS chm_s ON chav_msg(sess,id)',
    'CREATE TABLE IF NOT EXISTS chav_block(user_id INTEGER NOT NULL, other INTEGER NOT NULL, reason TEXT, created INTEGER NOT NULL, PRIMARY KEY(user_id,other))'
  ].map(q => env.DB.prepare(q)));
  made = true;
}
// ---- weekly times: [{d:[0-6], f:'20:00', t:'21:30'}] in the person's own time zone -> [start,end] minutes of the week in UTC
const offs = {};
export function offset(tz, at = Date.now()) {
  at = Math.floor(at / 60000) * 60000;   // whole minutes, or the seconds of now would shift every time by one minute
  const k = tz + Math.floor(at / 3.6e6); if (k in offs) return offs[k];
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-US', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric' }).formatToParts(new Date(at)).map(x => [x.type, x.value]));
  return offs[k] = Math.round((Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute) - at) / 60000);
}
export function cleanAvail(v) {
  return (Array.isArray(v) ? v : []).slice(0, 12).map(x => ({ d: [...new Set((x.d || []).map(Number))].filter(n => n >= 0 && n <= 6).sort(), f: s(x.f, 5), t: s(x.t, 5) })).filter(x => x.d.length && /^([01]\d|2[0-3]):[0-5]\d$/.test(x.f) && /^([01]\d|2[0-3]):[0-5]\d$/.test(x.t) && x.f !== x.t);
}
const WEEK = 10080, mins = x => +x.slice(0, 2) * 60 + +x.slice(3);
export function weekly(avail, tz, at = Date.now()) {
  const o = offset(tz, at), out = [];
  for (const x of avail) for (const d of x.d) {
    let a = d * 1440 + mins(x.f) - o, len = mins(x.t) - mins(x.f); if (len < 0) len += 1440; a = ((a % WEEK) + WEEK) % WEEK;
    if (a + len <= WEEK) out.push([a, a + len]); else out.push([a, WEEK], [0, a + len - WEEK]);
  }
  return out;
}
// shared times of at least `len` minutes, as the next real start times. Friday afternoon to Saturday night (by either person's clock) is never offered.
export function overlaps(A, tzA, B, tzB, len, at = Date.now()) {
  const wa = weekly(A, tzA, at), wb = weekly(B, tzB, at), d0 = new Date(at), sunday = Date.UTC(d0.getUTCFullYear(), d0.getUTCMonth(), d0.getUTCDate() - d0.getUTCDay()), out = [];
  const shabbat = (t, tz) => { const l = new Date(t + offset(tz, t) * 60000), m = l.getUTCHours() * 60 + l.getUTCMinutes(), d = l.getUTCDay(); return (d === 5 && m >= 900) || (d === 6 && m < 1230); };
  for (const [a, b] of wa) for (const [c, d] of wb) {
    const f = Math.max(a, c), e = Math.min(b, d); if (e - f < len) continue;
    let t = sunday + f * 60000; while (t < at + 600000) t += WEEK * 60000; t += (offset(tzA, at) - offset(tzA, t)) * 60000;   // the clock may change during the coming week
    if ([t, t + len * 60000].some(x => shabbat(x, tzA) || shabbat(x, tzB))) continue;
    out.push(Math.floor(t / 1000));
  }
  return [...new Set(out)].sort((x, y) => x - y).slice(0, 7);
}
const share = (a, b) => a.some(x => b.includes(x)), split = x => String(x || '').split(',').filter(Boolean);
const catsMeet = (a, b) => share(a, b) || a.includes('any') || b.includes('any');

const SESS = `SELECT x.*, ua.name an, ua.level al, ub.name bn, ub.level bl FROM chav_session x JOIN users ua ON ua.id=x.a LEFT JOIN users ub ON ub.id=x.b `;
function view(r, u) {   // a session as one of its two people sees it
  const mine = r.a === u.id, seen = mine ? r.seen_b : r.seen_a;
  return { id: r.id, kind: r.kind, topic: r.topic, work: r.work, sec: r.sec, start: r.start, len: r.len, weekly: !!r.weekly, tz: r.tz, status: r.status, myturn: r.status === 'ask' && r.turn === u.id, first: mine, code: mine && !r.b ? r.code : null, room: r.room,
    partner: r.b ? { name: mine ? r.bn : r.an, level: mine ? r.bl : r.al } : null, here: !!seen && now() - seen < 20, created: r.created, last: r.last || null, lastmine: r.lastby === u.id };
}
const mineOnly = async (env, u, id) => await env.DB.prepare(SESS + 'WHERE x.id=? AND (x.a=? OR x.b=?)').bind(+id || 0, u.id, u.id).first();
const blocked = async (env, a, b) => !!await env.DB.prepare('SELECT 1 FROM chav_block WHERE (user_id=? AND other=?) OR (user_id=? AND other=?)').bind(a, b, b, a).first();
async function newSession(env, o) {
  const r = await env.DB.prepare('INSERT INTO chav_session(a,b,kind,topic,work,sec,start,len,weekly,tz,status,turn,code,room,created,updated) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)')
    .bind(o.a, o.b ?? null, o.kind, s(o.topic, 120), work(o.work), sect(o.sec), o.start || null, LENS.includes(+o.len) ? +o.len : 45, o.weekly ? 1 : 0, tzOk(o.tz || 'UTC'), o.status, o.turn ?? null, o.code ?? null, 'TorahWorld-' + code(14), now(), now()).run();
  return r.meta.last_row_id;
}
const say = (env, id, uid, kind, body) => env.DB.prepare('INSERT INTO chav_msg(sess,user_id,kind,body,created) VALUES(?,?,?,?,?)').bind(id, uid, kind, body, now()).run();
const when = v => { const t = Math.floor(+v); return t > now() - 300 && t < now() + 86400 * 120 ? t : null; };

async function tryMatch(env, u, me) {
  const rows = (await env.DB.prepare('SELECT l.* FROM chav_live l WHERE l.user_id<>? AND l.g=? AND l.sess IS NULL AND l.seen>? AND NOT EXISTS(SELECT 1 FROM chav_block b WHERE (b.user_id=? AND b.other=l.user_id) OR (b.user_id=l.user_id AND b.other=?)) ORDER BY l.since LIMIT 60').bind(u.id, me.g, now() - WAIT, u.id, u.id).all()).results;
  const mc = split(me.cats), ml = split(me.langs);
  const fit = rows.filter(r => share(ml, split(r.langs)) && catsMeet(mc, split(r.cats))).map(r => ({ r, n: (r.work && r.work === me.work ? 6 : 0) + mc.filter(c => c !== 'any' && split(r.cats).includes(c)).length * 2 - Math.abs(r.len - me.len) / 60 })).sort((x, y) => y.n - x.n);
  for (const { r } of fit) {
    const src = me.work ? me : r.work ? r : me, id = await newSession(env, { a: r.user_id, b: u.id, kind: 'live', topic: me.topic || r.topic, work: src.work, sec: src.sec, start: now(), len: Math.min(me.len, r.len), status: 'ok' });
    // take the other person, then myself; whoever is already taken loses the race and the session is dropped
    const t1 = await env.DB.prepare('UPDATE chav_live SET sess=? WHERE user_id=? AND sess IS NULL').bind(id, r.user_id).run();
    if (!t1.meta.changes) { await env.DB.prepare('DELETE FROM chav_session WHERE id=?').bind(id).run(); continue; }
    const t2 = await env.DB.prepare('UPDATE chav_live SET sess=? WHERE user_id=? AND sess IS NULL').bind(id, u.id).run();
    if (!t2.meta.changes) { await env.DB.batch([env.DB.prepare('UPDATE chav_live SET sess=NULL WHERE user_id=? AND sess=?').bind(r.user_id, id), env.DB.prepare('DELETE FROM chav_session WHERE id=?').bind(id)]); return; }
    return;
  }
}
async function liveState(env, u, beat) {
  const n = (await env.DB.prepare('SELECT COUNT(*) n FROM chav_live WHERE seen>? AND sess IS NULL AND user_id<>?').bind(now() - WAIT, u ? u.id : 0).first()).n;
  if (!u) return { waiting: false, others: n };
  let me = await env.DB.prepare('SELECT * FROM chav_live WHERE user_id=?').bind(u.id).first(); if (!me) return { waiting: false, others: n };
  if (beat && !me.sess) { await env.DB.prepare('UPDATE chav_live SET seen=? WHERE user_id=?').bind(now(), u.id).run(); await tryMatch(env, u, me); me = await env.DB.prepare('SELECT * FROM chav_live WHERE user_id=?').bind(u.id).first() || me; }
  if (me.sess) { const x = await mineOnly(env, u, me.sess); if (x && x.status === 'ok') return { waiting: false, others: n, found: view(x, u) }; await env.DB.prepare('DELETE FROM chav_live WHERE user_id=?').bind(u.id).run(); return { waiting: false, others: n, gone: true }; }
  if (!beat && now() - me.seen > WAIT) return { waiting: false, others: n };
  return { waiting: true, since: me.since, others: n, topic: me.topic };
}

export async function chavApi({ req, env, url, u, json, err }) {
  const p = url.pathname.replace(/^\/api\/chav\/?/, '').split('/'), post = req.method === 'POST', b = post ? await req.json().catch(() => ({})) : {}; await tables(env);
  if (p[0] === 'live' && !post && !u) return json(await liveState(env, null));
  if (!u) return err('Login required', 401);
  if (p[0] === 'state') {
    const prof = await env.DB.prepare('SELECT g,cats,langs,tz,avail,len,about,shown FROM chav_profile WHERE user_id=?').bind(u.id).first();
    const rows = (await env.DB.prepare(`SELECT x.*, ua.name an, ua.level al, ub.name bn, ub.level bl, (SELECT m.body FROM chav_msg m WHERE m.sess=x.id AND m.kind='t' ORDER BY m.id DESC LIMIT 1) last, (SELECT m.user_id FROM chav_msg m WHERE m.sess=x.id AND m.kind='t' ORDER BY m.id DESC LIMIT 1) lastby FROM chav_session x JOIN users ua ON ua.id=x.a LEFT JOIN users ub ON ub.id=x.b WHERE (x.a=? OR x.b=?) AND x.status IN ('ask','ok') AND NOT (x.kind='live' AND x.created<?) AND NOT (x.weekly=0 AND x.start IS NOT NULL AND x.start<?) ORDER BY x.updated DESC LIMIT 40`).bind(u.id, u.id, now() - 10800, now() - 14400).all()).results;
    return json({ profile: prof ? { ...prof, cats: split(prof.cats), langs: split(prof.langs), avail: JSON.parse(prof.avail), shown: !!prof.shown } : null, sessions: rows.map(r => view(r, u)), live: await liveState(env, u, false) });
  }
  if (p[0] === 'profile' && post) {
    const g = ['m', 'f'].includes(b.g) ? b.g : null, cats = pick(b.cats, CATS), langs = pick(b.langs, LANGS), avail = cleanAvail(b.avail);
    if (!b.adult) return err('Please confirm the line about age.'); if (!g) return err('Choose: man or woman. Matches are always man with man, woman with woman.'); if (!cats.length) return err('Choose what you want to learn.'); if (!langs.length) return err('Choose a language.');
    await env.DB.prepare('INSERT INTO chav_profile(user_id,g,cats,langs,tz,avail,len,about,shown,updated) VALUES(?,?,?,?,?,?,?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET g=excluded.g,cats=excluded.cats,langs=excluded.langs,tz=excluded.tz,avail=excluded.avail,len=excluded.len,about=excluded.about,shown=excluded.shown,updated=excluded.updated')
      .bind(u.id, g, cats.join(','), langs.join(','), tzOk(s(b.tz, 50)), JSON.stringify(avail), LENS.includes(+b.len) ? +b.len : 45, s(b.about, 400), b.shown === false ? 0 : 1, now()).run();
    return json({ ok: 1 });
  }
  if (p[0] === 'matches') {
    const me = await env.DB.prepare('SELECT * FROM chav_profile WHERE user_id=?').bind(u.id).first(); if (!me) return json({ need: 'profile', people: [] });
    const rows = (await env.DB.prepare('SELECT c.*,us.name,us.level FROM chav_profile c JOIN users us ON us.id=c.user_id WHERE c.user_id<>? AND c.g=? AND c.shown=1 AND c.updated>? AND NOT EXISTS(SELECT 1 FROM chav_block b WHERE (b.user_id=? AND b.other=c.user_id) OR (b.user_id=c.user_id AND b.other=?)) ORDER BY c.updated DESC LIMIT 200').bind(u.id, me.g, now() - 86400 * 180, u.id, u.id).all()).results;
    const mc = split(me.cats), ml = split(me.langs), ma = JSON.parse(me.avail);
    const people = rows.map(r => { const c = split(r.cats), l = split(r.langs); if (!share(ml, l) || !catsMeet(mc, c)) return null; const len = Math.min(me.len, r.len), times = overlaps(ma, me.tz, JSON.parse(r.avail), r.tz, len);
      return { id: r.user_id, name: r.name, level: r.level, cats: c, langs: l, tz: r.tz, about: r.about, len, times, n: times.length * 2 + mc.filter(x => x !== 'any' && c.includes(x)).length * 3 }; }).filter(Boolean).sort((x, y) => (y.times.length > 0) - (x.times.length > 0) || y.n - x.n).slice(0, 40);
    return json({ people });
  }
  if (p[0] === 'live') {
    if (!post) return json(await liveState(env, u, true));
    if (p[1] === 'stop') { await env.DB.prepare('DELETE FROM chav_live WHERE user_id=?').bind(u.id).run(); return json({ ok: 1 }); }
    const g = ['m', 'f'].includes(b.g) ? b.g : null, cats = pick(b.cats, CATS), langs = pick(b.langs, LANGS);
    if (!b.adult) return err('Please confirm the line about age.'); if (!g) return err('Choose: man or woman. Matches are always man with man, woman with woman.'); if (!langs.length) return err('Choose a language.');
    await env.DB.prepare('INSERT INTO chav_live(user_id,g,cats,langs,topic,work,sec,len,since,seen,sess) VALUES(?,?,?,?,?,?,?,?,?,?,NULL) ON CONFLICT(user_id) DO UPDATE SET g=excluded.g,cats=excluded.cats,langs=excluded.langs,topic=excluded.topic,work=excluded.work,sec=excluded.sec,len=excluded.len,since=excluded.since,seen=excluded.seen,sess=NULL')
      .bind(u.id, g, (cats.length ? cats : ['any']).join(','), langs.join(','), s(b.topic, 120), work(b.work), sect(b.sec), LENS.includes(+b.len) ? +b.len : 45, now(), now()).run();
    return json(await liveState(env, u, true));
  }
  if (p[0] === 'propose' && post) {
    let to = +b.to || 0, topic = s(b.topic, 120), kind = 'set';
    if (b.post) { const c = await env.DB.prepare("SELECT user_id,topic FROM chavrusa WHERE id=? AND status='open'").bind(+b.post || 0).first(); if (!c) return err('This request was closed.', 404); to = c.user_id; topic = c.topic; }
    else { const both = await env.DB.prepare('SELECT COUNT(*) n, COUNT(DISTINCT g) g FROM chav_profile WHERE user_id IN (?,?) AND (shown=1 OR user_id=?)').bind(u.id, to, u.id).first(); if (both.n !== 2 || both.g !== 1) return err('This person is not available.', 404); }
    if (to === u.id) return err("That's your own post"); if (await blocked(env, u.id, to)) return err('This person is not available.', 404);
    const open = (await env.DB.prepare("SELECT COUNT(*) n FROM chav_session WHERE a=? AND status='ask' AND created>?").bind(u.id, now() - 86400).first()).n; if (open >= 15) return err('You already sent 15 requests today. Wait for answers first.', 429);
    const id = await newSession(env, { a: u.id, b: to, kind, topic, work: b.work, sec: b.sec, start: when(b.start), len: b.len, weekly: b.weekly, tz: s(b.tz, 50), status: 'ask', turn: to }), m = s(b.msg, 500); if (m) await say(env, id, u.id, 't', m);
    return json({ id });
  }
  if (p[0] === 'invite' && post) { const c = code(10), id = await newSession(env, { a: u.id, kind: 'invite', topic: b.topic, work: b.work, sec: b.sec, start: when(b.start), len: b.len, weekly: b.weekly, tz: s(b.tz, 50), status: 'ok', code: c }); return json({ id, code: c }); }
  if (p[0] === 'join' && post) {
    const x = await env.DB.prepare('SELECT * FROM chav_session WHERE code=?').bind(s(b.code, 20)).first(); if (!x || x.status !== 'ok') return err('This invitation no longer works. Ask for a new link.', 404);
    if (x.a === u.id || x.b === u.id) return json({ id: x.id }); if (x.b) return err('Someone already joined with this link. Ask for a new one.', 409); if (await blocked(env, u.id, x.a)) return err('This invitation no longer works. Ask for a new link.', 404);
    const r = await env.DB.prepare('UPDATE chav_session SET b=?, updated=? WHERE id=? AND b IS NULL').bind(u.id, now(), x.id).run(); if (!r.meta.changes) return err('Someone already joined with this link. Ask for a new one.', 409); return json({ id: x.id });
  }
  if (p[0] === 'session' && post) {
    const x = await mineOnly(env, u, p[1]); if (!x) return err('missing', 404); const other = x.a === u.id ? x.b : x.a, set = (q, ...v) => env.DB.prepare(`UPDATE chav_session SET ${q}, updated=? WHERE id=?`).bind(...v, now(), x.id).run();
    if (b.act === 'accept') { if (x.status !== 'ask' || x.turn !== u.id) return err('Nothing to accept.'); await set("status='ok', turn=NULL"); }
    else if (b.act === 'time') { const t = when(b.start); if (!t) return err('Choose a time in the coming months.'); if (!['ask', 'ok'].includes(x.status) || !other) return err('missing', 404); await set("status='ask', turn=?, start=?, weekly=?, tz=?", other, t, b.weekly ? 1 : 0, tzOk(s(b.tz, 50) || 'UTC')); }
    else if (b.act === 'off') { await set("status='off'"); await env.DB.prepare('DELETE FROM chav_live WHERE sess=?').bind(x.id).run(); }
    else if (b.act === 'block') { if (!other) return err('missing', 404); await env.DB.batch([env.DB.prepare('INSERT OR REPLACE INTO chav_block(user_id,other,reason,created) VALUES(?,?,?,?)').bind(u.id, other, s(b.reason, 400), now()), env.DB.prepare("UPDATE chav_session SET status='off', updated=? WHERE status<>'off' AND ((a=? AND b=?) OR (a=? AND b=?))").bind(now(), u.id, other, other, u.id), env.DB.prepare('DELETE FROM chav_live WHERE sess=?').bind(x.id)]); }
    else return err('?'); return json({ ok: 1 });
  }
  if (p[0] === 'room') {
    const x = await mineOnly(env, u, p[1]); if (!x) return err('missing', 404); if (!['ok', 'ask'].includes(x.status)) return json({ over: true, session: view(x, u) });
    if (post) {
      if (b.msg) { const m = s(b.msg, 1000); if (!m) return err('Write a message'); await say(env, x.id, u.id, 't', m); await env.DB.prepare('UPDATE chav_session SET updated=? WHERE id=?').bind(now(), x.id).run(); }
      else if (b.sig) { const m = JSON.stringify(b.sig); if (m.length > 20000) return err('too long'); await say(env, x.id, u.id, 's', m); }
      else if (b.here === false) { await env.DB.prepare(`UPDATE chav_session SET ${x.a === u.id ? 'seen_a' : 'seen_b'}=0 WHERE id=?`).bind(x.id).run(); await env.DB.prepare('DELETE FROM chav_live WHERE user_id=? AND sess=?').bind(u.id, x.id).run(); }
      return json({ ok: 1 });
    }
    const after = +url.searchParams.get('after') || 0, joined = url.searchParams.get('in') === '1', col = x.a === u.id ? 'seen_a' : 'seen_b';
    if (joined && now() - (x[col] || 0) >= 5) await env.DB.prepare(`UPDATE chav_session SET ${col}=? WHERE id=?`).bind(now(), x.id).run();
    if (joined && Math.random() < .03) await env.DB.prepare("DELETE FROM chav_msg WHERE kind='s' AND created<?").bind(now() - 600).run();   // call set-up lines are thrown away after ten minutes
    const ms = (await env.DB.prepare("SELECT id,user_id,kind,body,created FROM chav_msg WHERE sess=? AND id>? AND (kind='t' OR (user_id<>? AND created>?)) ORDER BY id LIMIT 200").bind(x.id, after, u.id, now() - 60).all()).results;
    return json({ session: view(x, u), last: ms.length ? ms[ms.length - 1].id : after, msgs: ms.filter(m => m.kind === 't').map(m => ({ id: m.id, me: m.user_id === u.id, t: m.body, at: m.created })), sigs: ms.filter(m => m.kind === 's').map(m => ({ id: m.id, d: JSON.parse(m.body) })) });
  }
  return err('not found', 404);
}
