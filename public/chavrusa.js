// Chavrusa: find one now, set a time, or invite a friend; then learn together with a voice / video call and the same page on both screens.
// The call goes straight from browser to browser (WebRTC). The site only passes the few lines that set it up; it never carries or keeps the talk.
const CHAV = (() => {
  const L = (en, he) => (lang === 'he' ? he : en), get = p => api('/chav/' + p), post = (p, body) => api('/chav/' + p, { body });
  const CATS = { gemara: ['Gemara', 'גמרא'], dafyomi: ['Daf Yomi', 'דף יומי'], mishna: ['Mishnah', 'משנה'], chumash: ['Chumash / Tanach', 'חומש / תנ״ך'], halacha: ['Halachah', 'הלכה'], mussar: ['Mussar', 'מוסר'], chassidus: ['Chassidus', 'חסידות'], any: ['Anything', 'כל נושא'] };
  const LANGS = { he: ['Hebrew', 'עברית'], en: ['English', 'אנגלית'], yi: ['Yiddish', 'יידיש'] }, LENS = [15, 30, 45, 60, 90, 120], ICE = [{ urls: 'stun:stun.cloudflare.com:3478' }, { urls: 'stun:stun.l.google.com:19302' }];
  const TZ = Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC', nm = (m, k) => (m[k] ? L(...m[k]) : k), lev = k => L(LEVELS[k] || k || '', { student: 'תלמיד', working_man: 'בעל הבית', avreich: 'אברך / כולל', talmid_chacham: 'תלמיד חכם', rav: 'רב / פוסק', rosh_yeshiva: 'ראש ישיבה' }[k] || k || '');
  const save = (k, v) => { try { localStorage['chav:' + k] = JSON.stringify(v); } catch { } }, load = (k, d) => { try { return JSON.parse(localStorage['chav:' + k]) ?? d; } catch { return d; } };
  const loc = () => (lang === 'he' ? 'he-IL' : undefined), day = (d, w = 'short') => new Date(Date.UTC(2024, 8, 1 + d)).toLocaleDateString(loc(), { weekday: w, timeZone: 'UTC' });   // 1 Sept 2024 was a Sunday
  const at = ts => new Date(ts * 1000).toLocaleString(loc(), { weekday: 'long', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
  const errs = { 'Login required': 'צריך להתחבר', 'Please confirm the line about age.': 'סמנו את השורה על הגיל.', 'Choose: man or woman. Matches are always man with man, woman with woman.': 'בחרו: גבר או אישה. ההתאמה תמיד גברים עם גברים ונשים עם נשים.', 'Choose what you want to learn.': 'בחרו מה ללמוד.', 'Choose a language.': 'בחרו שפה.', 'This invitation no longer works. Ask for a new link.': 'ההזמנה כבר לא פעילה. בקשו קישור חדש.', 'Someone already joined with this link. Ask for a new one.': 'מישהו כבר הצטרף בקישור הזה. בקשו קישור חדש.', 'This person is not available.': 'לא ניתן לפנות לאדם זה.', 'Choose a time in the coming months.': 'בחרו זמן בחודשים הקרובים.', 'This request was closed.': 'הבקשה נסגרה.', "That's your own post": 'זו הבקשה שלכם' };
  const bad = e => toast(L(e.message, errs[e.message] || e.message));
  // next real time of a session; a weekly one keeps the same clock time in the zone it was set in
  const off = (tz, t) => { t = Math.floor(t / 60) * 60; const p = Object.fromEntries(new Intl.DateTimeFormat('en-US', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric' }).formatToParts(new Date(t * 1000)).map(x => [x.type, x.value])); return Math.round(Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute) / 1000 - t); };
  function next(x) { if (!x.start || !x.weekly) return x.start; let t = x.start; const end = Date.now() / 1000 - x.len * 60; if (t < end) t += Math.ceil((end - t) / 604800) * 604800; try { t += off(x.tz || 'UTC', x.start) - off(x.tz || 'UTC', t); } catch { } return t; }

  // ---------- page
  let DATA = null, waitT = null;
  const chips = (name, map, on, type = 'checkbox') => `<div class="chopts" role="group">${Object.keys(map).map(k => `<label class="chopt"><input type="${type}" name="${name}" value="${k}" ${on.includes(k) ? 'checked' : ''}><span>${esc(nm(map, k))}</span></label>`).join('')}</div>`;
  const vals = (r, name) => $$(`[name="${name}"]:checked`, r).map(x => x.value), G = { m: ['Man', 'גבר'], f: ['Woman', 'אישה'] };
  const adult = on => `<label class="chk"><input type="checkbox" data-adult ${on ? 'checked' : ''}> ${L('I am 18 or older, or my parents know and agree.', 'אני בן/בת 18 ומעלה, או שההורים שלי יודעים ומסכימים.')}</label>`;
  const lenSel = (v, id) => `<select data-len ${id ? `id="${id}"` : ''} aria-label="${L('How long', 'כמה זמן')}">${LENS.map(n => `<option value="${n}" ${n === v ? 'selected' : ''}>${n} ${L('minutes', 'דקות')}</option>`).join('')}</select>`;
  const pageName = x => (x && x.work && WORKS[x.work] ? secLabel(x.work, x.sec) : ''), here = () => { const m = /^#\/read\/([a-z0-9-]+)\/([^/?]+)/.exec(load('from', '') || ''); return m && WORKS[m[1]] ? { work: m[1], sec: decodeURIComponent(m[2]) } : null; };
  const catOf = w => ({ Talmud: 'gemara', Yerushalmi: 'gemara', Mishnah: 'mishna', Tosefta: 'mishna', Tanakh: 'chumash', Halakhah: 'halacha', Musar: 'mussar', Chasidut: 'chassidus' }[(WORKS[w] || {}).cat]);

  async function page(sub, arg) {
    if (sub === 'join') return joinPage(arg);
    clearInterval(waitT); const P = load('me', {}), pg = here();
    app.innerHTML = `<div class="chav"><h1>${L('Find a chavrusa', 'מצאו חברותא')}</h1><p class="mut">${L('Learn with someone by voice or video, with the same page on both screens. Free, no other program needed.', 'לומדים יחד בקול או בווידאו, ואותו הדף פתוח אצל שניכם. חינם, בלי תוכנה נוספת.')}</p>
      <div id="chmine"></div>
      <div class="chgrid"><section class="card"><h2>${L('Learn now', 'ללמוד עכשיו')}</h2><div id="chnow"></div></section>
      <section class="card"><h2>${L('Invite someone you know', 'להזמין מישהו שאתם מכירים')}</h2><p class="mut">${L('Get a link and send it any way you like. Only one person can join with it.', 'מקבלים קישור ושולחים בכל דרך שנוח. רק אדם אחד יכול להצטרף דרכו.')}</p>
        <div class="row"><label for="chiw">${L('When (leave empty for now)', 'מתי (ריק = עכשיו)')}</label><input id="chiw" type="datetime-local"></div><label class="chk"><input type="checkbox" id="chiwk"> ${L('Every week at this time', 'כל שבוע בשעה הזאת')}</label>
        <div class="row"><button id="chinv">${L('Make a link', 'יצירת קישור')}</button></div><div id="chinvout"></div></section></div>
      <section class="card"><h2>${L('A steady chavrusa, by your free times', 'חברותא קבועה, לפי הזמנים שלכם')}</h2><div id="chprof"></div><div id="chppl"></div></section>
      <section class="card"><h2>${L('Request board', 'לוח בקשות')}</h2><p class="mut">${L('Write what you are looking for in your own words. Everyone can see it.', 'כתבו במילים שלכם מה אתם מחפשים. כולם רואים.')}</p><div id="chboard"></div></section></div>`;
    nowBox(P, pg); $('#chinv').onclick = () => invite(pg); board();
    if (!ME) { $('#chprof').innerHTML = `<p>${L('Log in to set your times and see who fits. An account is a name and a passcode, no email.', 'התחברו כדי לקבוע זמנים ולראות מי מתאים. חשבון הוא שם וקוד, בלי אימייל.')}</p><button id="chli">${L('Log in / register', 'התחברות / הרשמה')}</button>`; $('#chli').onclick = () => authModal(); return; }
    await refresh(); if (!$('#chprof')) return; if (DATA && DATA.profile) { save('me', { ...P, g: DATA.profile.g, langs: DATA.profile.langs, adult: true }); if (!P.g) nowBox(load('me', {}), pg); profView(); people(); } else profEdit();
  }
  async function refresh() { if (!ME) return; try { DATA = await get('state'); badge(); if ($('#chmine')) mine(); } catch { } }

  // ---- learn now
  function nowBox(P, pg) {
    const box = $('#chnow'); if (!box) return; if (LIVE.on) return waiting(box);
    box.innerHTML = `${pg ? `<label class="chk"><input type="checkbox" id="chpg" checked> ${L('Start from', 'להתחיל מ')} <b class="he">${esc(pageName(pg))}</b></label>` : ''}
      <h3>${L('What', 'מה')}</h3>${chips('ncat', CATS, P.cats || (pg && catOf(pg.work) ? [catOf(pg.work)] : ['any']))}<h3>${L('Languages I can learn in', 'שפות שאני יכול ללמוד בהן')}</h3>${chips('nlang', LANGS, P.langs || [lang === 'he' ? 'he' : 'en'])}
      <h3>${L('I am a', 'אני')}</h3>${chips('ng', G, P.g ? [P.g] : [], 'radio')}<p class="mut">${L('Men are matched only with men, women only with women.', 'גברים מותאמים רק עם גברים, ונשים רק עם נשים.')}</p>
      <div class="row"><label for="chnl">${L('How long', 'כמה זמן')}</label>${lenSel(P.len || 30, 'chnl')}</div>${adult(P.adult)}<div class="row"><button id="chgo">${L('Find someone now', 'מצאו לי עכשיו')}</button><span class="mut" id="chn" aria-live="polite"></span></div>`;
    get('live').then(j => { const e = $('#chn'); if (e && j.others != null) e.textContent = j.others ? L(`${j.others} waiting right now`, `${j.others} מחכים עכשיו`) : L('Nobody is waiting at this moment', 'אף אחד לא מחכה ברגע זה'); if (j.waiting && !LIVE.on) LIVE.start(); }).catch(() => { });
    $('#chgo').onclick = async () => {
      if (!await needLogin()) return; const b = $('#chnow'), v = { g: vals(b, 'ng')[0], cats: vals(b, 'ncat'), langs: vals(b, 'nlang'), len: +$('[data-len]', b).value, adult: $('[data-adult]', b).checked };
      save('me', { ...load('me', {}), ...v }); const p = $('#chpg') && $('#chpg').checked ? pg : null;
      try { const j = await post('live', { ...v, topic: p ? pageName(p) : v.cats.map(c => nm(CATS, c)).join(', '), ...(p || {}) }); if (window.Notification && Notification.permission === 'default') Notification.requestPermission().catch(() => { }); LIVE.start(j); } catch (e) { bad(e); }
    };
  }
  function waiting(box) { box.innerHTML = `<p role="status"><b>${L('Looking for a chavrusa…', 'מחפשים חברותא…')}</b></p><p class="mut">${L('You can go on learning on any page; you will hear a sound when someone is found. Keep the site open.', 'אפשר להמשיך ללמוד בכל דף; תשמעו צליל כשיימצא מישהו. השאירו את האתר פתוח.')}</p><button class="ghost" id="chstop">${L('Stop looking', 'להפסיק לחפש')}</button>`; $('#chstop').onclick = () => LIVE.stop(); }
  const LIVE = {
    on: false, t: null, since: 0,
    start(j) { this.on = true; this.since = Date.now(); if ($('#chnow')) waiting($('#chnow')); dock(); if (j) this.take(j); clearInterval(this.t); this.t = setInterval(() => get('live').then(x => this.take(x)).catch(() => { }), 5000); },
    take(j) { if (!this.on) return; if (j.found) { this.end(); found(j.found); } else if (!j.waiting) { this.end(); if (j.gone) toast(L('The other person left. Press "Find someone now" to look again.', 'הצד השני יצא. לחצו "מצאו לי עכשיו" כדי לחפש שוב.')); } else dock(); },
    end() { this.on = false; clearInterval(this.t); dock(); const b = $('#chnow'); if (b) nowBox(load('me', {}), here()); }, stop() { post('live/stop', {}).catch(() => { }); this.end(); }
  };
  function beep() { try { const c = new (window.AudioContext || window.webkitAudioContext)(); [0, .25].forEach((t, i) => { const o = c.createOscillator(), g = c.createGain(); o.frequency.value = i ? 880 : 660; g.gain.setValueAtTime(.15, c.currentTime + t); g.gain.exponentialRampToValueAtTime(.001, c.currentTime + t + .22); o.connect(g).connect(c.destination); o.start(c.currentTime + t); o.stop(c.currentTime + t + .23); }); setTimeout(() => c.close(), 900); } catch { } }
  const notify = m => { beep(); try { if (document.hidden && window.Notification && Notification.permission === 'granted') new Notification('Torah World', { body: m, icon: '/apple-touch-icon.png' }); } catch { } };
  function found(x) {
    notify(L('A chavrusa was found', 'נמצאה חברותא')); let ok = false; const p = x.partner || {};
    const d = modal(`<h2>${L('A chavrusa was found', 'נמצאה חברותא')}</h2><p><b>${esc(p.name)}</b> · ${esc(lev(p.level))}</p><p>${esc(x.topic || '')}${pageName(x) ? ' · <span class="he">' + esc(pageName(x)) + '</span>' : ''} · ${x.len} ${L('minutes', 'דקות')}</p><div class="row"><button data-y>${L('Start learning', 'להתחיל ללמוד')}</button><button class="ghost" data-n>${L('Not this time', 'לא הפעם')}</button></div>`);
    $('[data-y]', d).onclick = () => { ok = true; closeModal(); ROOM.enter(x.id); }; $('[data-n]', d).onclick = () => { closeModal(); post('session/' + x.id, { act: 'off' }).catch(() => { }); };
  }

  // ---- my learning times
  function mine() {
    const box = $('#chmine'), l = DATA.sessions.filter(x => !(x.kind === 'live' && !x.here && Date.now() / 1000 - x.created > 900)).map(x => ({ ...x, at: next(x) })).sort((a, b) => b.myturn - a.myturn || (a.at || 9e9) - (b.at || 9e9)); if (!l.length) { box.innerHTML = ''; return; }
    box.innerHTML = `<section class="card"><h2>${L('My chavrusas', 'החברותות שלי')}</h2><div id="chl"></div></section>`;
    l.forEach(x => {
      const p = x.partner, st = x.status === 'ask' ? (x.myturn ? L('wants to learn with you', 'רוצה ללמוד איתך') : L('waiting for an answer', 'ממתין לתשובה')) : p ? '' : L('nobody joined yet', 'עוד לא הצטרפו');
      const e = h(`<div class="chsess ${x.myturn ? 'turn' : ''}"><div><b>${p ? esc(p.name) : L('Invitation', 'הזמנה')}</b> ${p ? `<span class="mut">${esc(lev(p.level))}</span>` : ''} ${st ? `<span class="pill">${st}</span>` : ''} ${x.here ? `<span class="pill on">${L('in the room now', 'בחדר עכשיו')}</span>` : ''}</div>
        <div>${esc(x.topic || '')} ${pageName(x) ? `<a class="he" href="#/read/${x.work}/${encodeURIComponent(x.sec)}">${esc(pageName(x))}</a>` : ''}</div><div>${x.at ? esc(at(x.at)) + (x.weekly ? ' · ' + L('every week', 'כל שבוע') : '') : L('No set time', 'בלי זמן קבוע')} · ${x.len} ${L('minutes', 'דקות')}</div>${x.last ? `<div class="mut">${x.lastmine ? L('You', 'אתם') : esc(p ? p.name : '')}: ${esc(x.last)}</div>` : ''}
        <div class="acts">${x.myturn ? `<button class="sm" data-ok>${L('Accept', 'מאשר')}</button>` : ''}${x.status === 'ok' ? `<button class="sm" data-in>${L('Enter the room', 'כניסה לחדר')}</button>` : ''}${p ? `<button class="ghost sm" data-msg>${L('Messages', 'הודעות')}</button><button class="ghost sm" data-time>${x.start ? L('Other time', 'זמן אחר') : L('Set a time', 'קביעת זמן')}</button>` : `<button class="ghost sm" data-link>${L('Copy link', 'העתקת קישור')}</button>`}${x.status === 'ok' && x.start && x.kind !== 'live' ? `<button class="ghost sm" data-ics>${L('Add to calendar', 'הוספה ליומן')}</button>` : ''}<button class="ghost sm" data-off>${x.status === 'ask' && x.myturn ? L('No, thanks', 'לא, תודה') : L('Cancel', 'ביטול')}</button>${p ? `<button class="ghost sm" data-block>${L('Block / report', 'חסימה / דיווח')}</button>` : ''}</div></div>`);
      const on = (k, f) => { const b = $(`[data-${k}]`, e); if (b) b.onclick = f; }, act = (o, m) => post('session/' + x.id, o).then(() => { if (m) toast(m); refresh(); }).catch(bad);
      on('ok', () => act({ act: 'accept' }, L('Accepted. It is on your list.', 'אושר. מופיע ברשימה.'))); on('in', () => ROOM.enter(x.id)); on('msg', () => chat(x)); on('time', () => pickTime(x.start ? [] : [], (t, w) => act({ act: 'time', start: t, weekly: w, tz: TZ }, L('Sent. Waiting for an answer.', 'נשלח. ממתין לתשובה.')))); on('ics', () => ics(x)); on('link', () => copy(link(x.code)));
      on('off', () => { if (confirm(L('Cancel this chavrusa?', 'לבטל את החברותא הזאת?'))) act({ act: 'off' }); }); on('block', () => block(x)); $('#chl').append(e);
    });
  }
  function block(x) { const why = prompt(L(`Block ${x.partner.name}? You will never be matched again. What happened? (the site owner can read this)`, `לחסום את ${x.partner.name}? לא תותאמו שוב. מה קרה? (מנהל האתר יכול לקרוא)`)); if (why === null) return; post('session/' + x.id, { act: 'block', reason: why }).then(() => { if (ROOM.id === x.id) ROOM.leave(); toast(L('Blocked.', 'נחסם.')); refresh(); if (why.trim()) api('/feedback', { body: { kind: 'bug', message: 'Chavrusa report about user "' + x.partner.name + '": ' + why, page: '#/chavrusa' } }).catch(() => { }); }).catch(bad); }
  function pickTime(times, cb, msg) {
    const d = modal(`<h2>${L('When?', 'מתי?')}</h2>${times.length ? `<p>${L('Times you are both free (your clock):', 'זמנים ששניכם פנויים (לפי השעון שלכם):')}</p><div class="chopts">${times.map((t, i) => `<label class="chopt"><input type="radio" name="ptime" value="${t}" ${i ? '' : 'checked'}><span>${esc(at(t))}</span></label>`).join('')}</div><p class="mut">${L('or another time:', 'או זמן אחר:')}</p>` : ''}<div class="row"><input type="datetime-local" id="pt" aria-label="${L('Day and time', 'יום ושעה')}"></div>
      <label class="chk"><input type="checkbox" id="pw" ${times.length ? 'checked' : ''}> ${L('Every week at this time', 'כל שבוע בשעה הזאת')}</label>${msg ? `<div class="row"><textarea id="pm" rows="3" maxlength="500" placeholder="${L('What would you like to learn? A few words about yourself.', 'מה תרצו ללמוד? כמה מילים על עצמכם.')}"></textarea></div>` : ''}<div class="row"><button id="pgo">${L('Send', 'שליחה')}</button><button class="ghost" id="pno">${L('Close', 'סגירה')}</button></div>`);
    $('#pno').onclick = closeModal; $('#pgo').onclick = () => { const own = $('#pt').value ? Math.floor(new Date($('#pt').value) / 1000) : 0, t = own || +(vals(d, 'ptime')[0] || 0); if (!t && !msg) return toast(L('Choose a time.', 'בחרו זמן.')); const w = $('#pw').checked, m = msg ? $('#pm').value : ''; closeModal(); cb(t, w, m); };
  }
  const zz = n => String(n).padStart(2, '0'), utc = t => { const d = new Date(t * 1000); return d.getUTCFullYear() + zz(d.getUTCMonth() + 1) + zz(d.getUTCDate()) + 'T' + zz(d.getUTCHours()) + zz(d.getUTCMinutes()) + '00Z'; };
  function ics(x) {
    const t = next(x), wall = z => utc(t + off(z, t)).slice(0, -1), z = x.tz || TZ, name = L('Chavrusa', 'חברותא') + (x.partner ? ' · ' + x.partner.name : ''), url = location.origin + '/#/chavrusa';
    const body = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Torah World//Chavrusa//EN', 'BEGIN:VEVENT', `UID:chav-${x.id}@torah-world`, 'DTSTAMP:' + utc(Date.now() / 1000), x.weekly ? `DTSTART;TZID=${z}:${wall(z)}` : 'DTSTART:' + utc(t), `DURATION:PT${x.len}M`, ...(x.weekly ? ['RRULE:FREQ=WEEKLY'] : []), 'SUMMARY:' + name.replace(/[,;\\\n]/g, ' '), 'DESCRIPTION:' + url, 'URL:' + url, 'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + name.replace(/[,;\\\n]/g, ' '), 'TRIGGER:-PT10M', 'END:VALARM', 'END:VEVENT', 'END:VCALENDAR'].join('\r\n');
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([body], { type: 'text/calendar' })); a.download = 'chavrusa.ics'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  }
  async function chat(x) {
    const d = modal(`<h2>${esc(x.partner.name)}</h2><div class="chlog" id="cmsgs" tabindex="0" aria-live="polite"></div><form class="row" id="cform"><input id="cin" maxlength="1000" autocomplete="off" aria-label="${L('Message', 'הודעה')}"><button>${L('Send', 'שליחה')}</button></form><button class="ghost sm" id="ccl">${L('Close', 'סגירה')}</button>`); let last = 0;
    const pull = async () => { const j = await get(`room/${x.id}?after=${last}`); last = Math.max(last, j.last || 0); lines($('#cmsgs'), j.msgs || [], x.partner.name); };
    $('#ccl').onclick = () => { closeModal(); refresh(); }; $('#cform').onsubmit = async e => { e.preventDefault(); const m = $('#cin').value.trim(); if (!m) return; try { await post('room/' + x.id, { msg: m }); $('#cin').value = ''; await pull(); } catch (er) { bad(er); } }; pull().catch(bad);
    const iv = setInterval(() => { if (!document.body.contains(d) || $('#modal').hidden) clearInterval(iv); else pull().catch(() => { }); }, 6000);
  }
  const lines = (box, ms, who) => { if (!box) return; ms.forEach(m => { if ($(`[data-m="${m.id}"]`, box)) return; box.append(h(`<div data-m="${m.id}" class="chm ${m.me ? 'me' : ''}"><b>${m.me ? L('You', 'אתם') : esc(who)}</b> ${esc(m.t)}</div>`)); }); box.scrollTop = box.scrollHeight; };

  // ---- profile and matches
  const rowsT = a => (a && a.length ? a : [{ d: [0, 1, 2, 3, 4], f: '20:00', t: '21:30' }]);
  function availRow(x) { const e = h(`<div class="avrow"><div class="chopts">${[0, 1, 2, 3, 4, 5, 6].map(d => `<label class="chopt"><input type="checkbox" value="${d}" ${x.d.includes(d) ? 'checked' : ''}><span>${esc(day(d))}</span></label>`).join('')}</div><input type="time" value="${x.f}" aria-label="${L('From', 'משעה')}"> – <input type="time" value="${x.t}" aria-label="${L('Until', 'עד שעה')}"> <button class="ghost sm" type="button" aria-label="${L('Remove', 'הסרה')}">✕</button></div>`); $('button', e).onclick = () => e.remove(); return e; }
  function profView() {
    const p = DATA.profile; $('#chprof').innerHTML = `<p>${p.cats.map(c => `<span class="pill">${esc(nm(CATS, c))}</span>`).join(' ')} ${p.langs.map(c => `<span class="pill">${esc(nm(LANGS, c))}</span>`).join(' ')}</p><p>${p.avail.map(a => esc(a.d.map(d => day(d)).join(', ') + ' ' + a.f + '–' + a.t)).join('<br>') || L('No times set', 'לא נקבעו זמנים')} <span class="mut">(${esc(p.tz)})</span></p>${p.shown ? '' : `<p class="err">${L('You are hidden: others do not see you.', 'אתם מוסתרים: אחרים לא רואים אתכם.')}</p>`}<button class="ghost sm" id="chpe">${L('Change', 'שינוי')}</button>`;
    $('#chpe').onclick = profEdit;
  }
  function profEdit() {
    const p = (DATA && DATA.profile) || {}, q = load('me', {}), box = $('#chprof'); if (!box) return; $('#chppl').innerHTML = '';
    box.innerHTML = `<p class="mut">${L('Set this once. You will see who is free at the same times, and they will see your name, level and these lines.', 'קובעים פעם אחת. תראו מי פנוי באותם זמנים, והם יראו את השם, הרמה והפרטים האלה.')}</p><h3>${L('I want to learn', 'אני רוצה ללמוד')}</h3>${chips('pcat', CATS, p.cats || q.cats || [])}<h3>${L('Languages', 'שפות')}</h3>${chips('plang', LANGS, p.langs || q.langs || [lang === 'he' ? 'he' : 'en'])}<h3>${L('I am a', 'אני')}</h3>${chips('pg', G, p.g || q.g ? [p.g || q.g] : [], 'radio')}
      <h3>${L('My free times each week', 'הזמנים הפנויים שלי בשבוע')} <span class="mut">(${esc(TZ)})</span></h3><div id="avs"></div><button class="ghost sm" id="avadd" type="button">+ ${L('More times', 'עוד זמנים')}</button><div class="row"><label for="chpl">${L('How long each time', 'כמה זמן בכל פעם')}</label>${lenSel(p.len || 45, 'chpl')}</div>
      <div class="row"><label for="chab">${L('What I am looking for', 'מה אני מחפש')}</label><textarea id="chab" rows="3" maxlength="400" placeholder="${L('For example: Bava Metzia with Rashi and Tosafot, slow pace', 'לדוגמה: בבא מציעא עם רש״י ותוספות, בקצב איטי')}">${esc(p.about || '')}</textarea></div>
      <label class="chk"><input type="checkbox" id="chsh" ${p.shown === false ? '' : 'checked'}> ${L('Show me to others who are looking', 'להציג אותי לאחרים שמחפשים')}</label>${adult(q.adult || p.g)}<div class="row"><button id="chps">${L('Save and see who fits', 'שמירה והצגת מתאימים')}</button></div>`;
    rowsT(p.avail).forEach(x => $('#avs').append(availRow(x))); $('#avadd').onclick = () => $('#avs').append(availRow({ d: [], f: '20:00', t: '21:30' }));
    $('#chps').onclick = async () => {
      const v = { g: vals(box, 'pg')[0], cats: vals(box, 'pcat'), langs: vals(box, 'plang'), tz: TZ, len: +$('#chpl').value, about: $('#chab').value, shown: $('#chsh').checked, adult: $('[data-adult]', box).checked, avail: $$('.avrow', box).map(r => ({ d: $$('.chopt input:checked', r).map(i => +i.value), f: $$('[type=time]', r)[0].value, t: $$('[type=time]', r)[1].value })) };
      try { await post('profile', v); save('me', { ...load('me', {}), g: v.g, langs: v.langs, cats: v.cats, adult: true }); await refresh(); profView(); people(); } catch (e) { bad(e); }
    };
  }
  async function people() {
    const box = $('#chppl'); if (!box) return; let l = []; try { l = (await get('matches')).people; } catch (e) { return bad(e); }
    box.innerHTML = `<h3>${L('Who fits', 'מי מתאים')}</h3>${l.length ? '' : `<p>${L('Nobody fits yet. Your details are saved, so people who join later will see you. An invite link to a friend works today.', 'עדיין אין מי שמתאים. הפרטים נשמרו, ומי שיצטרף אחר כך יראה אתכם. קישור הזמנה לחבר עובד כבר היום.')}</p>`}`;
    l.forEach(p => { const e = h(`<div class="chsess"><div><b>${esc(p.name)}</b> <span class="mut">${esc(lev(p.level))}</span> ${p.cats.map(c => `<span class="pill">${esc(nm(CATS, c))}</span>`).join(' ')} ${p.langs.map(c => `<span class="pill">${esc(nm(LANGS, c))}</span>`).join(' ')}</div>${p.about ? `<div>${esc(p.about)}</div>` : ''}<div class="mut">${p.times.length ? L('Both free: ', 'שניכם פנויים: ') + p.times.slice(0, 3).map(t => esc(at(t))).join(' · ') : L('No shared times', 'אין זמנים משותפים')}</div><div class="acts"><button class="sm">${L('Ask to learn together', 'להציע ללמוד יחד')}</button></div></div>`);
      $('button', e).onclick = () => pickTime(p.times, (t, w, m) => post('propose', { to: p.id, start: t || null, weekly: t ? w : false, len: p.len, tz: TZ, topic: p.cats.map(c => nm(CATS, c)).join(', '), msg: m }).then(() => { toast(L('Sent. The answer will show here.', 'נשלח. התשובה תופיע כאן.')); refresh(); }).catch(bad), true); box.append(e); });
  }
  // ---- invitation
  const link = c => location.origin + '/#/chavrusa/join/' + c, copy = async x => { try { await navigator.clipboard.writeText(x); toast(L('Link copied', 'הקישור הועתק')); } catch { prompt(L('Copy this link:', 'העתיקו את הקישור:'), x); } };
  async function invite(pg) {
    if (!await needLogin()) return; const w = $('#chiw') && $('#chiw').value; try {
      const j = await post('invite', { ...(pg || {}), topic: pg ? pageName(pg) : '', start: w ? Math.floor(new Date(w) / 1000) : null, weekly: !!w && $('#chiwk').checked, len: 60, tz: TZ }), u = link(j.code), o = $('#chinvout'); refresh(); if (!o) return copy(u);
      o.innerHTML = `<div class="row"><input readonly value="${esc(u)}" aria-label="${L('Invitation link', 'קישור הזמנה')}"><button class="sm" data-c>${L('Copy', 'העתקה')}</button>${navigator.share ? `<button class="ghost sm" data-s>${L('Share', 'שיתוף')}</button>` : ''}</div><button data-e>${L('Enter the room and wait', 'כניסה לחדר והמתנה')}</button>`;
      $('[data-c]', o).onclick = () => copy(u); if (navigator.share) $('[data-s]', o).onclick = () => navigator.share({ title: L('Learn with me', 'בואו ללמוד איתי'), url: u }).catch(() => { }); $('[data-e]', o).onclick = () => ROOM.enter(j.id);
    } catch (e) { bad(e); }
  }
  async function joinPage(c) {
    app.innerHTML = `<div class="chav"><div class="card"><h1>${L('You are invited to learn', 'הוזמנתם ללמוד')}</h1><p>${L('Press join to enter. If you have no account yet, choose a name and a passcode; no email is needed.', 'לחצו להצטרפות. אם אין לכם חשבון, בוחרים שם וקוד; לא צריך אימייל.')}</p><button id="chj">${L('Join', 'הצטרפות')}</button></div></div>`;
    $('#chj').onclick = async () => { const go = location.hash; if (!await needLogin()) return; if (location.hash !== go) location.hash = go; try { const j = await post('join', { code: c }); location.hash = '#/chavrusa'; ROOM.enter(j.id); } catch (e) { bad(e); } };
  }
  // ---- request board (the older notice board; answers now open a private conversation)
  async function board() {
    const box = $('#chboard'); box.innerHTML = `<details><summary>${L('Write a request', 'כתיבת בקשה')}</summary><div class="row"><label for="ct">${L('What', 'מה')}</label><input id="ct" maxlength="100" placeholder="${L('Gemara Berakhot 2a, in depth', 'גמרא ברכות דף ב, בעיון')}"></div><div class="row"><label for="cw">${L('When', 'מתי')}</label><input id="cw" maxlength="100" placeholder="${L('Sunday to Thursday, 20:00–21:30', 'ראשון עד חמישי, 20:00–21:30')}"></div><div class="row"><label for="cd">${L('Details', 'פרטים')}</label><input id="cd" maxlength="500"></div><button id="cp">${L('Post', 'פרסום')}</button></details><div id="cl2"></div>`;
    $('#cp').onclick = async () => { if (!await needLogin()) return; try { await api('/chavrusa', { body: { topic: $('#ct').value, when_text: $('#cw').value, tz: TZ, lang: lang === 'he' ? 'Hebrew' : 'English', details: $('#cd').value } }); toast(L('Posted', 'פורסם')); board(); } catch (e) { bad(e); } };
    let posts = []; try { posts = (await api('/chavrusa')).posts; } catch { } const l = $('#cl2'); if (!l) return; l.innerHTML = posts.length ? '' : `<p class="mut">${L('No requests yet.', 'אין עדיין בקשות.')}</p>`;
    posts.forEach(p => { const me = ME && ME.name === p.author, e = h(`<div class="chsess"><div><b>${esc(p.topic)}</b> ${p.ref_label ? `<span class="pill">${esc(p.ref_label)}</span>` : ''}</div><div class="mut">${esc(p.author)} · ${esc(lev(p.level))} · ${esc(p.when_text)} (${esc(p.tz || '')})</div>${p.details ? `<div>${esc(p.details)}</div>` : ''}<div class="acts">${me ? `<button class="ghost sm" data-c>${L('Close request', 'סגירת הבקשה')}</button>` : `<button class="sm" data-r>${L('Answer', 'מענה')}</button>`}</div></div>`);
      const r = $('[data-r]', e), c = $('[data-c]', e); if (r) r.onclick = async () => { if (!await needLogin()) return; pickTime([], (t, w, m) => post('propose', { post: p.id, start: t || null, weekly: t ? w : false, len: 45, tz: TZ, msg: m }).then(() => { toast(L('Sent. The answer will show here.', 'נשלח. התשובה תופיע כאן.')); refresh(); }).catch(bad), true); };
      if (c) c.onclick = () => api(`/chavrusa/${p.id}/close`, { body: {} }).then(board).catch(bad); l.append(e); });
  }

  // ---------- the room: a bar at the bottom of every page, so that both can move through the seforim while talking
  const me8 = () => Math.random().toString(36).slice(2, 10), READ = /^#\/read\/[a-z]{3,14}-[a-z0-9-]{1,120}\/[0-9A-Za-z._%-]{1,60}(\/\d{1,4})?$/;
  const ROOM = {
    id: 0, x: null, sync: true,
    async enter(id) {
      if (this.id === id) return; if (this.id) this.leave(); if (LIVE.on) LIVE.stop(); Object.assign(this, { id, x: null, peer: me8(), other: null, pc: null, dc: null, state: 'wait', last: 0, mic: null, cam: null, micOn: false, got: '', chatOpen: false, unread: 0, t0: 0, fails: 0, sync: true });
      let j; try { j = await get(`room/${id}?in=1`); } catch (e) { this.id = 0; dock(); return bad(e); } if (j.over) { this.id = 0; dock(); return toast(L('This chavrusa was cancelled.', 'החברותא בוטלה.')); }
      this.x = j.session; this.last = j.last || 0; this.log = j.msgs || []; dock(); if (this.x.work && !READ.test(location.hash)) location.hash = `#/read/${this.x.work}/${encodeURIComponent(this.x.sec)}`;
      try { this.mic = (await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } })).getAudioTracks()[0]; this.micOn = true; } catch { toast(L('No microphone. You can still write messages and share the page.', 'אין מיקרופון. עדיין אפשר לכתוב הודעות ולשתף את הדף.')); }
      if (this.id !== id) { if (this.mic) this.mic.stop(); return; } dock(); await this.sig({ k: 'hi', p: this.peer }); this.tick();
    },
    sig(o) { return post('room/' + this.id, { sig: o }).catch(() => { }); },
    async tick() {
      clearTimeout(this.tm); const id = this.id; if (!id) return;
      try {
        const j = await get(`room/${id}?in=1&after=${this.last}`); if (this.id !== id) return; if (j.over) { toast(L('The other person ended this chavrusa.', 'הצד השני סיים את החברותא.')); return this.leave(true); }
        const was = this.x.here; this.x = j.session; this.last = Math.max(this.last, j.last || 0); this.take(j.msgs); for (const s of j.sigs) await this.on(s.d); if (was !== this.x.here) dock();
        if (this.state === 'try' && Date.now() - this.t0 > 20000) { this.state = 'fail'; dock(); }
      } catch { } if (this.id === id) this.tm = setTimeout(() => this.tick(), this.state === 'on' ? 9000 : 2000);
    },
    take(ms) { const n = (ms || []).filter(m => !this.log.some(q => q.id === m.id)); if (!n.length) return; this.log.push(...n); if (this.chatOpen) lines($('#rlog'), n, this.who()); else if (n.some(m => !m.me)) { this.unread += n.filter(m => !m.me).length; beep(); dock(); } },
    who() { return this.x && this.x.partner ? this.x.partner.name : L('your chavrusa', 'החברותא'); },
    async on(d) {
      if (d.k === 'hi') { if (d.p === this.other && this.state !== 'fail') return; this.other = d.p; if (this.x.first) await this.offer(); else await this.sig({ k: 'hi', p: this.peer }); }
      else if (d.k === 'offer' && d.to === this.peer) { this.other = d.p; const pc = this.make(); await pc.setRemoteDescription({ type: 'offer', sdp: d.sdp }); const [a, v] = pc.getTransceivers(); a.direction = v.direction = 'sendrecv'; this.ta = a; this.tv = v; this.put(); await pc.setLocalDescription(await pc.createAnswer()); await this.ice(pc); await this.sig({ k: 'answer', p: this.peer, to: d.p, sdp: pc.localDescription.sdp }); }
      else if (d.k === 'answer' && d.to === this.peer && this.pc && this.pc.signalingState === 'have-local-offer') await this.pc.setRemoteDescription({ type: 'answer', sdp: d.sdp });
      else if (d.k === 'data') this.data(d.d);
    },
    make() {
      if (this.pc) this.pc.close(); const pc = this.pc = new RTCPeerConnection({ iceServers: ICE }); this.state = 'try'; this.t0 = Date.now(); this.stream = new MediaStream(); dock();
      pc.ontrack = e => { this.stream.addTrack(e.track); const el = $('#rvid'); if (el && el.srcObject !== this.stream) { el.srcObject = this.stream; el.play().catch(() => { }); } e.track.onunmute = e.track.onmute = () => this.cams(); };
      pc.ondatachannel = e => this.chan(e.channel);
      pc.onconnectionstatechange = () => { if (pc !== this.pc) return; const s = pc.connectionState; if (s === 'connected') { this.state = 'on'; this.fails = 0; dock(); } else if (s === 'failed') { this.other = null; if (this.fails++ < 2) { this.state = 'try'; this.t0 = Date.now(); this.peer = me8(); this.sig({ k: 'hi', p: this.peer }); this.tick(); } else this.state = 'fail'; dock(); } else if (s === 'disconnected') { this.state = 'try'; this.t0 = Date.now(); dock(); this.tick(); } };
      return pc;
    },
    chan(c) { this.dc = c; c.onmessage = e => { try { this.data(JSON.parse(e.data)); } catch { } }; c.onopen = () => { if (this.x.first && this.sync && READ.test(location.hash)) this.send({ k: 'go', h: location.hash }); this.send({ k: 'cam', on: !!this.cam }); }; },
    async offer() { const pc = this.make(); this.chan(pc.createDataChannel('c')); this.ta = pc.addTransceiver('audio', { direction: 'sendrecv' }); this.tv = pc.addTransceiver('video', { direction: 'sendrecv' }); this.put(); await pc.setLocalDescription(await pc.createOffer()); await this.ice(pc); await this.sig({ k: 'offer', p: this.peer, to: this.other, sdp: pc.localDescription.sdp }); },
    ice: pc => new Promise(r => { if (pc.iceGatheringState === 'complete') return r(); const t = setTimeout(r, 3000); pc.onicegatheringstatechange = () => { if (pc.iceGatheringState === 'complete') { clearTimeout(t); r(); } }; }),
    put() { if (this.ta) this.ta.sender.replaceTrack(this.mic).catch(() => { }); if (this.tv) this.tv.sender.replaceTrack(this.cam).catch(() => { }); },
    send(o) { if (this.dc && this.dc.readyState === 'open') this.dc.send(JSON.stringify(o)); else if (o.k !== 'cam' && this.x && this.x.here) this.sig({ k: 'data', d: o }); },
    data(o) {
      if (!o) return; if (o.k === 'go' && this.sync && READ.test(o.h) && WORKS[o.h.split('/')[2]] && location.hash !== o.h) { this.got = o.h; location.hash = o.h; toast(L(`${this.who()} turned the page`, `${this.who()} עבר דף`)); }
      else if (o.k === 'pt' && this.sync) { const f = (n = 0) => { const e = $(`.sg[data-idx="${+o.i}"]`); if (e && location.hash.startsWith(o.h)) { $$('.chpt').forEach(x => x.classList.remove('chpt')); e.classList.add('chpt'); e.scrollIntoView({ block: 'center', behavior: 'smooth' }); } else if (n < 12) setTimeout(() => f(n + 1), 300); }; if (READ.test(o.h)) f(); }
      else if (o.k === 'msg') this.tick(); else if (o.k === 'cam') { this.their = !!o.on; this.cams(); } else if (o.k === 'bye') { this.state = 'wait'; this.other = null; if (this.pc) this.pc.close(); this.pc = this.dc = null; dock(); toast(L(`${this.who()} left`, `${this.who()} יצא`)); this.tick(); }
    },
    cams() { const b = $('#rvids'); if (b) { b.hidden = !(this.their || this.cam); b.classList.toggle('mini', !this.their); } const v = $('#rvid'); if (v) v.classList.toggle('off', !this.their); const m = $('#rme'); if (m) { m.hidden = !this.cam; if (this.cam && !(m.srcObject && m.srcObject.getTracks()[0] === this.cam)) m.srcObject = new MediaStream([this.cam]); } },
    async toggleCam() { if (this.cam) { this.cam.stop(); this.cam = null; } else try { this.cam = (await navigator.mediaDevices.getUserMedia({ video: { width: { ideal: 640 }, height: { ideal: 480 } } })).getVideoTracks()[0]; } catch { return toast(L('The camera could not be opened.', 'לא ניתן לפתוח את המצלמה.')); } this.put(); this.send({ k: 'cam', on: !!this.cam }); dock(); },
    toggleMic() { if (!this.mic) return toast(L('No microphone. Allow it in the browser and enter again.', 'אין מיקרופון. אשרו בדפדפן והיכנסו שוב.')); this.micOn = !this.micOn; this.mic.enabled = this.micOn; dock(); },
    leave(quiet) { const id = this.id; if (!id) return; clearTimeout(this.tm); if (this.dc && this.dc.readyState === 'open') try { this.dc.send('{"k":"bye"}'); } catch { } const pc = this.pc; setTimeout(() => pc && pc.close(), 200);[this.mic, this.cam].forEach(t => t && t.stop()); if (!quiet) post('room/' + id, { here: false }).catch(() => { }); this.id = 0; this.pc = this.dc = null; dock(); refresh(); }
  };
  // ---- the bar
  function dock() {
    let d = $('#chdock'); if (!ROOM.id && !LIVE.on) { if (d) d.remove(); document.body.classList.remove('hasdock'); return; } if (!d) { d = h('<div id="chdock" role="region"></div>'); document.body.append(d); d.setAttribute('aria-label', L('Chavrusa', 'חברותא')); } document.body.classList.add('hasdock');
    if (!ROOM.id) { d.innerHTML = `<span role="status">${L('Looking for a chavrusa…', 'מחפשים חברותא…')}</span><button class="ghost sm" id="dstop">${L('Stop', 'להפסיק')}</button>`; $('#dstop').onclick = () => LIVE.stop(); return; }
    const R = ROOM, x = R.x, st = !x ? L('Opening the room…', 'פותחים את החדר…') : R.state === 'on' ? L('Connected', 'מחוברים') : R.state === 'try' ? L('Connecting…', 'מתחברים…') : R.state === 'fail' ? L('The call did not connect', 'השיחה לא התחברה') : x.partner ? L('Waiting for the other side to enter', 'ממתינים שהצד השני ייכנס') : L('Waiting for your friend to join', 'ממתינים שהחבר יצטרף');
    if (!$('#rvids', d)) { d.innerHTML = '<div id="rvids" hidden><video id="rvid" autoplay playsinline></video><video id="rme" autoplay playsinline muted hidden></video></div><div id="rchat" hidden><div class="chlog" id="rlog" tabindex="0" aria-live="polite"></div><form class="row" id="rform"><input id="rin" maxlength="1000" autocomplete="off"><button class="sm"></button></form></div><div id="rbarc"></div>'; const f = $('#rform', d); f.onsubmit = async e => { e.preventDefault(); const m = $('#rin').value.trim(); if (!m) return; $('#rin').value = ''; try { await post('room/' + ROOM.id, { msg: m }); ROOM.send({ k: 'msg' }); ROOM.tick(); } catch (er) { bad(er); } }; }
    $('#rform button', d).textContent = L('Send', 'שליחה'); $('#rin', d).setAttribute('aria-label', L('Message', 'הודעה'));
    $('#rbarc', d).innerHTML = `<span class="rst ${R.state}" role="status"><b>${esc(R.who())}</b> · ${st}</span>${x ? `<button class="sm ghost" data-a="mic" aria-pressed="${R.micOn}">${R.micOn ? L('Mute', 'השתקה') : L('Unmute', 'הפעלת קול')}</button><button class="sm ghost" data-a="cam" aria-pressed="${!!R.cam}">${R.cam ? L('Camera off', 'כיבוי מצלמה') : L('Camera', 'מצלמה')}</button><button class="sm ghost" data-a="sync" aria-pressed="${R.sync}" title="${L('When one turns the page or presses a line, the other sees it', 'כשאחד עובר דף או לוחץ על שורה, השני רואה')}">${R.sync ? L('Same page: on', 'אותו דף: פועל') : L('Same page: off', 'אותו דף: כבוי')}</button><button class="sm ghost" data-a="chat" aria-expanded="${R.chatOpen}">${L('Messages', 'הודעות')}${R.unread ? ` (${R.unread})` : ''}</button>${!x.partner && x.code ? `<button class="sm" data-a="link">${L('Copy link', 'העתקת קישור')}</button>` : ''}${R.state === 'fail' ? `<button class="sm" data-a="retry">${L('Try again', 'ניסיון נוסף')}</button><a class="btnlink" target="_blank" rel="noopener noreferrer" href="https://meet.ffmuc.net/${esc(x.room)}">${L('Talk in an outside room', 'שיחה בחדר חיצוני')} ↗</a>` : ''}` : ''}<button class="sm bad" data-a="leave">${L('Leave', 'יציאה')}</button>`;
    const A = { mic: () => R.toggleMic(), cam: () => R.toggleCam(), sync: () => { R.sync = !R.sync; dock(); if (R.sync && READ.test(location.hash)) R.send({ k: 'go', h: location.hash }); }, chat: () => { R.chatOpen = !R.chatOpen; R.unread = 0; dock(); if (R.chatOpen) $('#rin').focus(); }, link: () => copy(link(x.code)), leave: () => R.leave(), retry: () => { R.other = null; R.fails = 0; R.peer = me8(); R.state = 'try'; R.t0 = Date.now(); dock(); R.sig({ k: 'hi', p: R.peer }).then(() => R.tick()); } };
    $$('[data-a]', d).forEach(b => b.onclick = A[b.dataset.a]); $('#rchat', d).hidden = !R.chatOpen; if (R.chatOpen) lines($('#rlog', d), R.log || [], R.who()); const v = $('#rvid', d); if (R.stream && v.srcObject !== R.stream) { v.srcObject = R.stream; v.play().catch(() => { }); } R.cams();
  }
  // both people on the same page: page turns and pressed lines go to the other side
  window.addEventListener('hashchange', () => { if (READ.test(location.hash)) save('from', location.hash); if (!ROOM.id || !ROOM.sync || !READ.test(location.hash)) return; if (location.hash === ROOM.got) { ROOM.got = ''; return; } ROOM.send({ k: 'go', h: location.hash }); });
  document.addEventListener('click', e => { if (!ROOM.id || !ROOM.sync || !READ.test(location.hash)) return; const g = e.target.closest && e.target.closest('#app .sg[data-idx]'); if (g) ROOM.send({ k: 'pt', h: location.hash.split('/').slice(0, 4).join('/'), i: +g.dataset.idx }); });
  window.addEventListener('pagehide', () => { if (ROOM.id) navigator.sendBeacon && navigator.sendBeacon('/api/chav/room/' + ROOM.id, new Blob(['{"here":false}'], { type: 'application/json' })); });
  // small number on the menu when someone asks, and a call when a set time comes
  const told = new Set();
  function badge() {
    const a = $('header nav a[href="#/chavrusa"]'); if (!a || !DATA) return; const n = DATA.sessions.filter(x => x.myturn).length; a.dataset.n = n || ''; a.classList.toggle('hasn', !!n);
    DATA.sessions.filter(x => x.status === 'ok' && x.start && x.kind !== 'live' && x.partner).forEach(x => { const t = next(x), left = t - Date.now() / 1000, k = x.id + ':' + t; if (left < 600 && left > -600 && !told.has(k) && ROOM.id !== x.id) { told.add(k); notify(L('Your chavrusa starts soon', 'החברותא מתחילה בקרוב')); const d = modal(`<h2>${L('Your chavrusa starts soon', 'החברותא מתחילה בקרוב')}</h2><p><b>${esc(x.partner.name)}</b> · ${esc(at(t))}</p><div class="row"><button data-y>${L('Enter the room', 'כניסה לחדר')}</button><button class="ghost" data-n>${L('Later', 'אחר כך')}</button></div>`); $('[data-y]', d).onclick = () => { closeModal(); ROOM.enter(x.id); }; $('[data-n]', d).onclick = closeModal; } });
  }
  setInterval(() => { if (ME && !document.hidden) refresh(); }, 60000); setTimeout(() => { if (ME) refresh(); }, 4000);
  if (READ.test(location.hash)) save('from', location.hash);
  return { page, invite, ROOM, next, READ };
})();
