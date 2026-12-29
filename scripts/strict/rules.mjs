// The books and mefarshim that the strict address leaves out: the lists of the version "Haredi · strict" in public/versions.js, plus books that are only photos and leaflets whose first view is a photo.
import fs from 'node:fs'; import path from 'node:path';
const s = fs.readFileSync(path.resolve(import.meta.dirname, '../../public/versions.js'), 'utf8'), a = s.indexOf('const VERSIONS'), z = s.indexOf('const PROFILE');
if (a < 0 || z < a) throw new Error('versions.js changed');
const V = new Function(s.slice(a, z) + ';return VERSIONS')(), R = V.MODES.strict.out.map(t => V.RULES[t]).filter(Boolean), who = new Set(R.flatMap(r => r.who || []));
if (V.MODES.strict.out.filter(t => ['steinsaltz', 'disputed', 'nontorah', 'newkabbalah'].includes(t)).length !== 4) throw new Error('the strict version leaves out less than before');
// Only for this address: books and mefarshim of the same kind that the lists in versions.js do not name (found on 29 December 2026). A draft made by software; the owner and his rav decide.
const MORE = /introductions?-to-the-babylonian-talmud|hahalakhah-kochah|tenai-benissuin|torat-hahiggayon-bahalakhah|chibbah-yeteirah|badei-haaron|sifrei-zuta-midrashah|mishnat-eretz-yisrael|sefer-puah|care-of-the-critically/;
for (const w of ['Mishnat Eretz Yisrael', 'A New Israeli Commentary', 'Reshimot Shiurim', 'Tosefta Kifshutah', 'MeAvur HaAretz;', 'Ish Leshivto;']) who.add(w);
export const ruleOut = b => !!(b.photo || b.orig || MORE.test(b.id) || R.some(r => (r.ids || []).some(x => x.test(b.id)))); ruleOut.who = w => who.has(w);
export const WHO = [...who];
export const ST = V.RULES.steinsaltz.src;
