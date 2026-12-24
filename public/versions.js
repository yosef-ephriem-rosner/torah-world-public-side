/* Which version of the library a reader sees. General (default) · Haredi · Haredi strict, plus "Lean" (main seforim only) and "without Steinsaltz".
   Filtering only: nothing is deleted, every version reads the same library.
   THE LISTS BELOW ARE A DRAFT made by software, not a ruling. The site owner and the rav he asks decide what belongs in them.
   To change a version: edit RULES (what a tag covers) or MODES (which tags a version leaves out). */
const VERSIONS = {
  MODES: {
    general: { en: 'General', he: 'כללי', d: 'The whole library.', dh: 'כל הספרייה.', out: [] },
    haredi: { en: 'Haredi', he: 'חרדי', d: 'Without Steinsaltz, without Mizrahi and disputed books, and without books that are not Torah.', dh: 'ללא שטיינזלץ, ללא ספרי המזרחי וספרים שנויים במחלוקת, וללא ספרים שאינם ספרי תורה.', out: ['steinsaltz', 'disputed', 'nontorah', 'weblinks'] },
    strict: { en: 'Haredi · strict', he: 'חרדי · מחמיר', d: 'Also without newer kabbalah books, shiurim and every link to an outside site.', dh: 'גם ללא ספרי קבלה חדשים, שיעורים וכל קישור לאתר חיצוני.', out: ['steinsaltz', 'disputed', 'nontorah', 'weblinks', 'newkabbalah', 'alllinks'] }
  },
  // book ids, commentators (exact names as on the site), outside sites (host names)
  RULES: {
    steinsaltz: { ids: [/steinsaltz/, /koren/], who: ['Steinsaltz', 'Steinsaltz Introductions'], src: /davidson|steinsaltz|koren/i },
    // 1. Mizrahi and disputed: authors of the Mizrahi / modern-Orthodox world and people whom rabbanim have spoken against
    disputed: { ids: [/^jewishthought-(celebrating-life|ceremony-and-celebration|future-tense|morality|not-in-god|radical-then|ten-paths|the-dignity|the-great-partnership|the-home-we-build|to-heal|kol-dodi-dofek|panekha|zakhor-veshamor|adam-min|al-kapot|pur-hu|talmud-series|zikaron|penei-sheviit|justice-in-the|hegyonot|darkah|lenevukhei|sermons-unto|darkhei-moshe-amiel|hamiddot|sefer-yesodei)/, /^tanakh-(covenant-and|i-believe|judaism-s-life|lessons-in|karati|ish-kilvavo)/, /she-is-life/, /nishmat-habayit/, /benei-banim/, /mareh-habazak/, /peninei-halakhah/, /mishpetei-uziel/, /ahevukha-ad-mavet/, /shuvi-shuvi/, /lakelal-velaperat/, /^jewishthought-orot(-|$)/, /ein-ayah/, /middot-hara-ayah/, /midbar-shur/, /ma-amar-hador/, /shabbat-haaretz/, /musar-avikha/, /^chasidut-.*kook/, /dirshuni/, /moreh-nevukhei-hazeman/, /words-of-peace-and-truth/, /ohev-ger/, /reggio/, /em-lamikra/], who: ['Ein Ayah', 'Shadal', 'Reggio'] },
    // 2. Not Torah books: history, apocrypha, outside philosophy and logic, academic editions. Works of the Geonim, Rishonim and gedolei Acharonim always stay, also on philosophy and logic (Moreh Nevukhim, Kuzari, Milot HaHigayon, Ramchal ...)
    nontorah: { ids: [/^secondtemple-(?!megillat)/, /learning-to-read-midrash/, /^jewishthought-what-is-the-talmud/], who: ['Cassuto', 'JPS 1985 Footnotes'] },
    newkabbalah: { ids: [/talmud-eser-hasefirot/, /ohr-penimi/, /^kabbalah-giving/, /beur-eser-sefirot-ashlag/], who: [] }
  },
  SITES_OUT: ['mechonhadar.org', 'yctorah.org', 'webyeshiva.org', 'hadran.org.il', 'myjewishlearning.com', 'thetorah.com', 'rabbisacks.org', 'opensiddur.org', 'wikisource.org', 'bible.ort.org', 'yutorah.org', 'aish.com'],
  // Lean: main seforim with their mefarshim, and a short shelf of basic seforim
  LEAN: [/^tanakh-(genesis|exodus|leviticus|numbers|deuteronomy|joshua|judges|i{1,2}-(samuel|kings|chronicles)|isaiah|jeremiah|ezekiel|hosea|joel|amos|obadiah|jonah|micah|nahum|habakkuk|zephaniah|haggai|zechariah|malachi|psalms|proverbs|job|song-of-songs|ruth|lamentations|ecclesiastes|esther|daniel|ezra|nehemiah)$/,
    /^mishnah-(?!.*-on-)/, /^yerushalmi-/, /^tosefta-/, /^midrash-(bereshit|shemot|vayikra|bamidbar|devarim|shir-hashirim|ruth|esther|kohelet|eikhah|eicha)-rabbah$/, /^midrash-(midrash-tanchuma|mekhilta-derabbi-yishmael|sifra|sifrei-bamidbar|sifrei-devarim|pirkei-derabbi-eliezer|avot-derabbi-natan|midrash-tehillim|yalkut-shimoni-on-torah)$/,
    /^halakhah-(rif|rosh-on|mishneh-torah|tur|shulchan-arukh)-/, /^halakhah-(beit-yosef|bach|darkhei-moshe|magen-avraham|mishnah-berurah|beit-shmuel|chelkat-mechokek|siftei-kohen-on-.*|kitzur-shulchan-arukh|chayyei-adam|chafetz-chaim|arukh-hashulchan|ben-ish-hai)$/,
    /^musar-(mesillat-yesharim|sha-arei-teshuvah|orchot-tzadikim|menorat-hamaor|pele-yoetz|iggeret-haramban|tomer-devorah)$/, /^jewishthought-(duties-of-the-heart|kuzari|derekh-hashem|nefesh-hachayim|eight-chapters)$/, /^liturgy-(siddur-(ashkenaz|sefard|edot-hamizrach)|pesach-haggadah|birkat-hamazon)$/]
};
const PROFILE = (() => {
  const ls = (k, d) => { try { return localStorage.getItem(k) ?? d; } catch { return d; } }, set = (k, v) => { try { localStorage.setItem(k, v); } catch { } };
  try { // a link such as ?version=strict&lean=1 opens the site in that version (for schools, shuls, filters)
    const q = new URLSearchParams(location.search), v = q.get('version'); if (v && VERSIONS.MODES[v]) set('ver', v);
    if (q.has('lean')) set('verLean', q.get('lean') === '0' ? '0' : '1'); if (q.has('steinsaltz')) set('verNoSt', q.get('steinsaltz') === '0' ? '1' : '0');
  } catch { }
  const mode = VERSIONS.MODES[ls('ver', 'general')] ? ls('ver', 'general') : 'general', lean = ls('verLean', '0') === '1';
  const out = new Set(VERSIONS.MODES[mode].out); for (const [k, t] of [['verNoSt', 'steinsaltz'], ['verNoDis', 'disputed'], ['verNoNon', 'nontorah']]) if (ls(k, '0') === '1') out.add(t);
  const rules = [...out].map(t => VERSIONS.RULES[t]).filter(Boolean), who = new Set(rules.flatMap(r => r.who || []));
  const noSt = out.has('steinsaltz'), ST = VERSIONS.RULES.steinsaltz.src;
  const bookOut = id => rules.some(r => r.ids.some(re => re.test(id)));
  const inLean = b => !lean || b.type === 'daf' || VERSIONS.LEAN.some(re => re.test(b.id));
  const whoOut = w => who.has(w), host = u => { try { return new URL(u).hostname.replace(/^www\./, ''); } catch { return ''; } };
  const siteOut = u => out.has('alllinks') || (out.has('weblinks') && VERSIONS.SITES_OUT.some(d => host(u) === d || host(u).endsWith('.' + d)));
  const E = document.documentElement; E.dataset.version = mode; E.dataset.lean = lean ? '1' : '0';
  // section text: take out the mefarshim of this version; swap the Gemara text when the site's edition is a Steinsaltz one
  async function section(work, sec, data) {
    if (!out.size) return data;
    data.comments = data.comments.filter(c => !whoOut(c.who) && !(c.from && bookOut(c.from)));
    if (data.sources) data.sources.commentary = data.sources.commentary.filter(c => !whoOut(c.who) && !(noSt && ST.test(c.version || '')));
    if (noSt && data.sources && ST.test(data.sources.text.version || '')) {
      const r = await fetch(`/api/altbase?work=${work}&sec=${encodeURIComponent(sec)}`).catch(() => null), a = r && r.ok ? await r.json().catch(() => null) : null;
      data.clauses = null; data.alt = true;
      if (a && a.segments && a.segments.length === data.segments.reduce((m, s) => Math.max(m, s.idx), 0)) { data.segments = data.segments.map(s => ({ idx: s.idx, he: a.segments[s.idx - 1] })).filter(s => s.he); data.sources.text = { version: a.version, license: a.license, source: a.source }; }
      else { data.segments = []; data.noAlt = true; data.sources.text = { version: '—', license: '', source: '' }; }
    }
    return data;
  }
  const english = v => noSt ? v.filter(x => !ST.test(x.title)) : v;
  function links(L) { const ok = t => !t || !t.work || !bookOut(t.work); return { links: (L.links || []).filter(l => ok(l.to) && !(l.to && whoOut(l.to.who))), incoming: (L.incoming || []).filter(l => ok(l.from) && !(l.from && whoOut(l.from.who))) }; }
  const hits = l => l.filter(x => !bookOut(x.work) && !whoOut(x.who) && (!lean || (WORKS[x.work] && !WORKS[x.work].hid)));
  const pageOut = p => (out.has('alllinks') && ['links', 'shiurim', 'shiur'].includes(p)) || (lean && ['links', 'shiurim', 'shiur', 'topics', 'handwriting'].includes(p));
  const GROUPS = [['verNoSt', 'steinsaltz', 'Without Steinsaltz (text, commentary and English)', 'ללא שטיינזלץ (נוסח, ביאור ותרגום)'], ['verNoDis', 'disputed', 'Without Mizrahi and disputed books', 'ללא ספרי המזרחי וספרים שנויים במחלוקת'], ['verNoNon', 'nontorah', 'Without books that are not Torah (history, apocrypha, academic)', 'ללא ספרים שאינם ספרי תורה (היסטוריה, ספרים חיצוניים, מחקר)']];
  function open() {
    const he = lang === 'he', T = (a, b) => he ? b : a;
    const m = modal(`<h2>${T('Choose your version', 'בחירת גרסה')}</h2><p class="mut">${T('The same library, shown with or without certain books. Saved on this device.', 'אותה ספרייה, עם או בלי ספרים מסוימים. נשמר במכשיר זה.')}</p>
      <div class="vers">${Object.entries(VERSIONS.MODES).map(([k, x]) => `<label class="verc"><input type="radio" name="ver" value="${k}" ${k === mode ? 'checked' : ''}><span><b>${T(x.en, x.he)}</b><small>${T(x.d, x.dh)}</small></span></label>`).join('')}</div>
      <label class="chk"><input type="checkbox" id="vLean" ${lean ? 'checked' : ''}> <span><b>${T('Lean', 'רזה')}</b> · ${T('main seforim, their mefarshim and basic seforim only', 'ספרי היסוד, מפרשיהם וספרים בסיסיים בלבד')}</span></label>
      ${GROUPS.map(([k, t, en, h]) => `<label class="chk"><input type="checkbox" data-g="${k}" data-t="${t}" ${out.has(t) ? 'checked' : ''} ${VERSIONS.MODES[mode].out.includes(t) ? 'disabled' : ''}> <span>${T(en, h)}</span></label>`).join('')}
      <div class="row" style="margin-top:14px"><button id="vGo">${T('Save', 'שמירה')}</button></div>`);
    const root = document.getElementById('modal');
    const sync = () => { const v = root.querySelector('[name=ver]:checked').value; root.querySelectorAll('[data-g]').forEach(s => { if (VERSIONS.MODES[v].out.includes(s.dataset.t)) { s.checked = true; s.disabled = true; } else if (s.disabled) { s.disabled = false; s.checked = ls(s.dataset.g, '0') === '1'; } }); };
    root.querySelectorAll('[name=ver]').forEach(r => r.onchange = sync);
    root.querySelector('#vGo').onclick = () => { const v = root.querySelector('[name=ver]:checked').value; set('ver', v); set('verLean', root.querySelector('#vLean').checked ? '1' : '0'); root.querySelectorAll('[data-g]:not(:disabled)').forEach(s => set(s.dataset.g, s.checked ? '1' : '0')); location.search ? location.replace(location.pathname + location.hash) : location.reload(); };
    return m;
  }
  document.addEventListener('click', e => { const a = e.target.closest('a[target=_blank],a[href^="http"]'); if (a && host(a.href) !== location.hostname && siteOut(a.href)) { e.preventDefault(); toast(lang === 'he' ? 'קישור חיצוני אינו זמין בגרסה זו' : 'Outside links are off in this version'); } }, true);
  return { mode, lean, noSt, bookOut, inLean, whoOut, siteOut, section, english, links, hits, pageOut, open, active: () => mode !== 'general' || lean || out.size > 0, name: () => VERSIONS.MODES[mode][lang === 'he' ? 'he' : 'en'] + (lean ? (lang === 'he' ? ' · רזה' : ' · Lean') : '') };
})();
