// Shared-time logic of the chavrusa finder. Usage: node tests/chavrusa_times.mjs
import assert from 'node:assert'; import { overlaps, cleanAvail, offset } from '../worker/chavrusa.js';
const loc = (t, tz) => new Date(t * 1000).toLocaleString('en-GB', { timeZone: tz, weekday: 'short', hour: '2-digit', minute: '2-digit' }), IL = 'Asia/Jerusalem', NY = 'America/New_York';
for (const now of ['2026-12-25T00:10:05Z', '2026-12-25T00:10:45Z', '2026-07-01T10:59:59Z']) {
  const at = Date.parse(now), wk = [0, 1, 2, 3, 4], r = overlaps([{ d: wk, f: '20:00', t: '22:00' }], IL, [{ d: wk, f: '12:30', t: '15:00' }], NY, 45, at);
  assert.equal(r.length, 5); for (const t of r) { assert.match(loc(t, IL), /20:00$/); assert.match(loc(t, NY), /13:00$/); assert.ok(t * 1000 > at); }
}
const at = Date.parse('2026-12-25T00:10:45Z'), all = [{ d: [0, 1, 2, 3, 4, 5, 6], f: '16:00', t: '17:30' }];
assert.ok(overlaps(all, IL, all, IL, 60, at).every(t => !/^(Fri|Sat)/.test(loc(t, IL))), 'never on Shabbat');
assert.equal(overlaps([{ d: [6], f: '23:30', t: '01:30' }], IL, [{ d: [6], f: '23:00', t: '01:00' }], IL, 60, at).length, 1, 'over midnight at the end of the week');
assert.equal(overlaps([{ d: [1], f: '08:00', t: '09:00' }], IL, [{ d: [1], f: '09:00', t: '10:00' }], IL, 15, at).length, 0);
assert.deepEqual(cleanAvail([{ d: [1, 1, 9], f: '25:00', t: '26:00' }, { d: [2], f: '08:00', t: '09:00' }, 'x']), [{ d: [2], f: '08:00', t: '09:00' }]); assert.equal(offset(NY, at), -300);
console.log('chavrusa times: all passed');
