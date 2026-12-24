// Lists what each version leaves out -> docs/VERSIONS.md (for the owner and his rav to review). Usage: node scripts/version_report.mjs <catalog.json>
import fs from 'node:fs'; import vm from 'node:vm';
const src = fs.readFileSync('public/versions.js', 'utf8').split('const PROFILE')[0]; const V = vm.runInNewContext(src + ';VERSIONS');
const B = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')).books; let o = '# What each version leaves out\n\nDRAFT made by software. Not a ruling: the owner and the rav he asks decide. Change it in `public/versions.js`, then run `node scripts/version_report.mjs <catalog.json>`.\n\n';
for (const [k, m] of Object.entries(V.MODES)) o += `* **${m.en}** (${m.he}): leaves out ${m.out.length ? m.out.join(', ') : 'nothing'}\n`;
for (const [t, r] of Object.entries(V.RULES)) { const h = B.filter(b => r.ids.some(x => x.test(b.id))); o += `\n## ${t} (${h.length} books)\n\n${r.who.length ? 'Mefarshim inside other books: ' + r.who.join(', ') + '\n\n' : ''}${h.map(b => `* ${b.he} · ${b.title}`).join('\n')}\n`; }
o += `\n## Outside sites left out of the Haredi version\n\n${V.SITES_OUT.join(', ')}\n\nThe strict version has no links to outside sites at all.\n\n## Lean\n\n${B.filter(b => b.type === 'daf' || V.LEAN.some(x => x.test(b.id))).length} of ${B.length} books.\n`;
fs.writeFileSync('docs/VERSIONS.md', o); console.log(o.split('\n').filter(l => l.startsWith('##') || l.startsWith('* **')).join('\n'));
