// Phone line (Twilio-compatible voice webhooks, TwiML). Callers: 1 = listen to shiurim, 2 = ask a question (AI answer + source), 3 = hear a text read aloud.
// Setup: see docs/PHONE.md. Needs Worker secret TWILIO_AUTH_TOKEN (requests are signature-checked; without it the line is off). Shiurim played are only those marked ok with an https audio link (rights-attested).
import { searchText } from './search.js';
const x = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const V = 'voice="Google.he-IL-Standard-A" language="he-IL"';
const say = t => `<Say ${V}>${x(t).slice(0, 1500)}</Say>`;
const xml = b => new Response('<?xml version="1.0" encoding="UTF-8"?><Response>' + b + '</Response>', { headers: { 'content-type': 'text/xml; charset=utf-8' } });
async function valid(req, env, url, form) {
  if (!env.TWILIO_AUTH_TOKEN) return false;
  const sig = req.headers.get('x-twilio-signature') || ''; let data = url.origin + url.pathname + url.search;
  for (const k of [...form.keys()].sort()) data += k + form.get(k);
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(env.TWILIO_AUTH_TOKEN), { name: 'HMAC', hash: 'SHA-1' }, false, ['sign']);
  const mac = btoa(String.fromCharCode(...new Uint8Array(await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(data)))));
  return mac === sig;
}
const menu = () => `<Gather input="dtmf" numDigits="1" action="/api/phone/menu" timeout="6">${say('ברוכים הבאים לעולם התורה. לשמיעת שיעורים הקישו 1. לשאלה ותשובה הקישו 2. להקראת טקסט הקישו 3.')}</Gather>${say('לא התקבלה בחירה. להתראות.')}<Hangup/>`;
const ask = (action, p) => `<Gather input="speech" language="he-IL" speechTimeout="auto" action="${action}">${say(p)}</Gather>${say('לא שמענו. נסו שוב.')}<Redirect>/api/phone</Redirect>`;
async function top(env, q) {
  const u = new URL('https://x/api/search?limit=3&q=' + encodeURIComponent(q)); const r = await searchText(env, u).catch(() => null);
  return ((r && (r.text || r.hits)) || []).slice(0, 3);
}
const body = h => String(h.he || h.text || h.snip || h.plain || h.quote || '').replace(/<[^>]+>/g, '').trim();
export async function phoneApi({ req, env, url }) {
  if (!url.pathname.startsWith('/api/phone')) return null;
  const form = req.method === 'POST' ? await req.formData().catch(() => new FormData()) : new FormData();
  if (!(await valid(req, env, url, form))) return new Response('phone line not enabled', { status: 403 });
  const p = url.pathname, D = form.get('Digits'), S = String(form.get('SpeechResult') || '').slice(0, 200);
  if (p === '/api/phone') return xml(menu());
  if (p === '/api/phone/menu') {
    if (D === '1') {
      const r = await env.DB.prepare("SELECT id,title,speaker FROM shiurim WHERE status='ok' AND audio_url LIKE 'https://%' ORDER BY id DESC LIMIT 9").all().catch(() => ({ results: [] })), L = r.results || [];
      if (!L.length) return xml(say('אין כרגע שיעורים.') + '<Redirect>/api/phone</Redirect>');
      return xml(`<Gather input="dtmf" numDigits="1" action="/api/phone/shiur" timeout="8">${say('בחרו שיעור. ' + L.map((s, i) => `${i + 1}: ${s.title}${s.speaker ? ' מפי ' + s.speaker : ''}.`).join(' '))}</Gather><Redirect>/api/phone</Redirect>`);
    }
    if (D === '2') return xml(ask('/api/phone/ask', 'אחרי הצליל, שאלו שאלה בתורה.'));
    if (D === '3') return xml(ask('/api/phone/read', 'אחרי הצליל, אמרו את שם הספר או המקום, או מילים מהטקסט.'));
    return xml('<Redirect>/api/phone</Redirect>');
  }
  if (p === '/api/phone/shiur') {
    const r = await env.DB.prepare("SELECT audio_url FROM shiurim WHERE status='ok' AND audio_url LIKE 'https://%' ORDER BY id DESC LIMIT 1 OFFSET ?").bind(Math.max(0, (+D || 1) - 1)).first();
    return xml(r ? say('מתחיל.') + `<Play>${x(r.audio_url)}</Play>` + '<Redirect>/api/phone</Redirect>' : say('שיעור לא נמצא.') + '<Redirect>/api/phone</Redirect>');
  }
  if (p === '/api/phone/read') {
    const h = (await top(env, S))[0]; const t = h && body(h);
    return xml((t ? say('נמצא: ' + t.slice(0, 1200)) : say('לא נמצא טקסט מתאים.')) + '<Redirect>/api/phone</Redirect>');
  }
  if (p === '/api/phone/ask') {
    const hs = await top(env, S), ctx = hs.map(body).filter(Boolean).join('\n---\n').slice(0, 3000); let a = '';
    if (env.AI && ctx) { try { const o = await env.AI.run('@cf/meta/llama-3.3-70b-instruct-fp8-fast', { messages: [{ role: 'system', content: 'ענה בעברית, קצר (עד 4 משפטים), רק על סמך המקורות. אם אין תשובה במקורות אמור זאת. ציין שזו תשובה אוטומטית ויש לשאול רב להלכה למעשה.' }, { role: 'user', content: 'שאלה: ' + S + '\n\nמקורות:\n' + ctx }], max_tokens: 300 }); a = String(o.response || '').trim(); } catch (e) { } }
    return xml(say(a || (ctx ? 'המקור הקרוב ביותר: ' + ctx.slice(0, 600) : 'לא מצאתי תשובה.')) + '<Redirect>/api/phone</Redirect>');
  }
  return null;
}
