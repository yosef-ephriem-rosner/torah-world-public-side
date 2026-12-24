/* Which version of the library a reader sees. General (default) · Haredi · Haredi strict, plus "Lean" (main seforim only) and "without Steinsaltz".
   Filtering only: nothing is deleted, every version reads the same library.
   THE LISTS BELOW ARE A DRAFT made by software, not a ruling. The site owner and the rav he asks decide what belongs in them.
   To change a version: edit RULES (what a tag covers) or MODES (which tags a version leaves out). */
const VERSIONS = {
  MODES: {
    general: { en: 'General', he: 'כללי', d: 'The whole library.', dh: 'כל הספרייה.', out: [] },
    haredi: { en: 'Haredi', he: 'חרדי', d: 'Leaves out Steinsaltz material, academic and modern-thought books, and outside sites that are not Torah sites.', dh: 'ללא חומרי שטיינזלץ, ספרי מחקר והגות מודרנית ואתרים חיצוניים שאינם תורניים.', out: ['steinsaltz', 'modern', 'academic', 'outside', 'weblinks'] },
    strict: { en: 'Haredi · strict', he: 'חרדי · מחמיר', d: 'Also leaves out Rav Kook, newer kabbalah books, shiurim and every link to an outside site.', dh: 'גם ללא ספרי הראי״ה, ספרי קבלה חדשים, שיעורים וכל קישור לאתר חיצוני.', out: ['steinsaltz', 'modern', 'academic', 'outside', 'weblinks', 'kook', 'ashlag', 'alllinks'] }
  },
  // book ids, commentators (exact names as on the site), outside sites (host names)
  RULES: {
    steinsaltz: { ids: [/steinsaltz/, /koren/], who: ['Steinsaltz', 'Steinsaltz Introductions'], src: /davidson|steinsaltz|koren/i },
    modern: { ids: [/^jewishthought-(celebrating-life|ceremony-and-celebration|future-tense|morality|not-in-god|radical-then|ten-paths|the-dignity|the-great-partnership|the-home-we-build|to-heal|kol-dodi-dofek|panekha|zakhor-veshamor|adam-min|al-kapot|pur-hu|talmud-series|zikaron|penei-sheviit|justice-in-the|hegyonot|darkah|lenevukhei|sermons-unto|darkhei-moshe-amiel|hamiddot|what-is-the-talmud|sefer-yesodei)/, /^tanakh-(covenant-and|i-believe|judaism-s-life|lessons-in|karati|ish-kilvavo)/, /she-is-life/, /nishmat-habayit/, /benei-banim/, /mareh-habazak/, /peninei-halakhah/, /mishpetei-uziel/, /ahevukha-ad-mavet/, /shuvi-shuvi/, /lakelal-velaperat/], who: [] },
    academic: { ids: [/dirshuni/, /learning-to-read-midrash/, /moreh-nevukhei-hazeman/, /words-of-peace-and-truth/, /reggio/, /ohev-ger/, /em-lamikra/, /^tanakh-tafsir/, /harkavy/, /midrash-tannaim/, /rut-rabbah-lerner/, /ruth-rabbah-lerner/, /sifrei-zuta-midrashah/], who: ['Shadal', 'Reggio', 'Cassuto', 'JPS 1985 Footnotes'] },
    outside: { ids: [/^secondtemple-(?!megillat)/], who: [] },
    kook: { ids: [/^jewishthought-orot(-|$)/, /ein-ayah/, /middot-hara-ayah/, /midbar-shur/, /ma-amar-hador/, /shabbat-haaretz/, /musar-avikha/, /^chasidut-.*kook/], who: ['Ein Ayah'] },
    ashlag: { ids: [/talmud-eser-hasefirot/, /ohr-penimi/, /^kabbalah-giving/, /beur-eser-sefirot-ashlag/], who: [] }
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
  const out = new Set(VERSIONS.MODES[mode].out); if (ls('verNoSt', '0') === '1') out.add('steinsaltz');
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
  function open() {
    const he = lang === 'he', T = (a, b) => he ? b : a, st = VERSIONS.MODES[mode].out.includes('steinsaltz');
    const m = modal(`<h2>${T('Choose your version', 'בחירת גרסה')}</h2><p class="mut">${T('The same library, shown with or without certain books. Saved on this device.', 'אותה ספרייה, עם או בלי ספרים מסוימים. נשמר במכשיר זה.')}</p>
      <div class="vers">${Object.entries(VERSIONS.MODES).map(([k, x]) => `<label class="verc"><input type="radio" name="ver" value="${k}" ${k === mode ? 'checked' : ''}><span><b>${T(x.en, x.he)}</b><small>${T(x.d, x.dh)}</small></span></label>`).join('')}</div>
      <label class="chk"><input type="checkbox" id="vLean" ${lean ? 'checked' : ''}> <span><b>${T('Lean', 'רזה')}</b> · ${T('main seforim, their mefarshim and basic seforim only', 'ספרי היסוד, מפרשיהם וספרים בסיסיים בלבד')}</span></label>
      <label class="chk"><input type="checkbox" id="vSt" ${noSt ? 'checked' : ''} ${st ? 'disabled' : ''}> <span>${T('Without Steinsaltz (text, commentary and English)', 'ללא שטיינזלץ (נוסח, ביאור ותרגום)')}</span></label>
      <div class="row" style="margin-top:14px"><button id="vGo">${T('Save', 'שמירה')}</button></div>`);
    const root = document.getElementById('modal');
    const sync = () => { const v = root.querySelector('[name=ver]:checked').value, f = VERSIONS.MODES[v].out.includes('steinsaltz'), s = root.querySelector('#vSt'); if (f) { s.checked = true; s.disabled = true; } else if (s.disabled) { s.disabled = false; s.checked = ls('verNoSt', '0') === '1'; } };
    root.querySelectorAll('[name=ver]').forEach(r => r.onchange = sync);
    root.querySelector('#vGo').onclick = () => { const v = root.querySelector('[name=ver]:checked').value; set('ver', v); set('verLean', root.querySelector('#vLean').checked ? '1' : '0'); if (!root.querySelector('#vSt').disabled) set('verNoSt', root.querySelector('#vSt').checked ? '1' : '0'); location.search ? location.replace(location.pathname + location.hash) : location.reload(); };
    return m;
  }
  document.addEventListener('click', e => { const a = e.target.closest('a[target=_blank],a[href^="http"]'); if (a && host(a.href) !== location.hostname && siteOut(a.href)) { e.preventDefault(); toast(lang === 'he' ? 'קישור חיצוני אינו זמין בגרסה זו' : 'Outside links are off in this version'); } }, true);
  return { mode, lean, noSt, bookOut, inLean, whoOut, siteOut, section, english, links, hits, pageOut, open, active: () => mode !== 'general' || lean || noSt, name: () => VERSIONS.MODES[mode][lang === 'he' ? 'he' : 'en'] + (lean ? (lang === 'he' ? ' · רזה' : ' · Lean') : '') };
})();
