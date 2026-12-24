// No version may ever hide a base sefer or its classic mefarshim. Usage: node tests/versions.mjs <catalog.json>
import fs from 'node:fs'; import vm from 'node:vm';
const V = vm.runInNewContext(fs.readFileSync('public/versions.js', 'utf8').split('const PROFILE')[0] + ';VERSIONS'), B = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')).books;
const core = b => b.type === 'daf' || b.type === 'chumash' || /^(yerushalmi|tosefta)-/.test(b.id) || (b.cat === 'Mishnah' && /^Seder/.test(b.group)) || b.group === 'Midrash Rabbah' && !/lerner/.test(b.id) || /^halakhah-(rif|rosh-on|tur|shulchan-arukh|beit-yosef|bach|magen-avraham|mishnah-berurah)(-|$)/.test(b.id) || (/^halakhah-mishneh-torah/.test(b.id) && b.group === 'Mishneh Torah');
const KEEP = /^(tanakh-tafsir-rasag|jewishthought-(guide-for-the-perplexed|kuzari|haemunot|treatise-on-logic|sefer-hahiggayon|derekh-hashem|nefesh)|responsa-teshuvot-hageonim|midrash-(midrash-tannaim|ruth-rabbah))/;
const RISH = ['Rashi', 'Tosafot', 'Ramban', 'Ibn Ezra', 'Rashba', 'Ritva', 'Bartenura', 'Maggid Mishneh', 'Kessef Mishneh', 'Turei Zahav', 'Siftei Kohen', 'Magen Avraham', 'Onkelos'];
let bad = 0; const n = B.filter(core).length; if (n < 380) { console.log('core list too small', n); bad++; }
for (const [m, x] of Object.entries(V.MODES)) for (const t of x.out) { const r = V.RULES[t]; if (!r) continue; for (const b of B.filter(b => core(b) || KEEP.test(b.id))) if (r.ids.some(re => re.test(b.id))) { console.log(m, t, 'hides', b.id); bad++; } for (const w of r.who) if (RISH.includes(w)) { console.log(m, 'hides', w); bad++; } }
for (const b of B.filter(b => b.type === 'daf' || b.type === 'chumash' || (b.cat === 'Mishnah' && /^Seder/.test(b.group)))) if (b.type !== 'daf' && !V.LEAN.some(re => re.test(b.id))) { console.log('lean drops', b.id); bad++; }
console.log(bad ? bad + ' PROBLEMS' : 'ok: ' + n + ' base seforim stay in every version'); process.exit(bad ? 1 : 0);
