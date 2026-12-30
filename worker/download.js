// GET /offline/<file>: the files of the offline version, from R2 (prefix offline/). Range requests, so that a broken download can go on.
export async function offline(req, env, name) {
  const no = () => new Response('not found', { status: 404 });
  if ((req.method !== 'GET' && req.method !== 'HEAD') || !/^[A-Za-z0-9._-]+\.(zip|json)$/.test(name)) return no();
  const m = /^bytes=(\d+)-(\d*)$/.exec(req.headers.get('range') || ''), range = m && { offset: +m[1], ...(m[2] && { length: +m[2] - +m[1] + 1 }) };
  const o = await env.R2.get('offline/' + name, range ? { range } : undefined); if (!o) return no();
  const h = { 'content-type': name.endsWith('.zip') ? 'application/zip' : 'application/json; charset=utf-8', 'cache-control': 'no-cache', 'accept-ranges': 'bytes', etag: o.httpEtag, 'x-content-type-options': 'nosniff', 'content-length': String(o.size) };
  if (range) { const end = m[2] ? Math.min(+m[2], o.size - 1) : o.size - 1; h['content-range'] = `bytes ${+m[1]}-${end}/${o.size}`; h['content-length'] = String(end - +m[1] + 1); }
  return new Response(req.method === 'HEAD' ? null : o.body, { status: range ? 206 : 200, headers: h });
}
