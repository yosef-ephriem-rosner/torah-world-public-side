// Links to the daf pages of YUTorah beside every daf. Permission in writing, 27.12.2026 (their option 1): links only, to their own pages. No player, no audio address, no download.
(function () {
  // their number of each masechta, seen in their page addresses; those not seen and not between two seen ones are left out
  const M = { 'bavli-berakhot': [6004, 'Berachot'], 'bavli-shabbat': [6005, 'Shabbat'], 'bavli-eruvin': [6006, 'Eruvin'], 'bavli-pesachim': [6007, 'Pesachim'], 'bavli-yoma': [6008, 'Yoma'], 'bavli-sukkah': [6009, 'Sukkah'], 'bavli-beitzah': [6010, 'Beitzah'], 'bavli-rosh-hashanah': [6011, 'Rosh Hashana'], 'bavli-taanit': [6012, 'Taanit'], 'bavli-megillah': [6013, 'Megilla'], 'bavli-moed-katan': [6014, 'Moed Katan'], 'bavli-chagigah': [6015, 'Chagiga'], 'bavli-yevamot': [6016, 'Yevamot'], 'bavli-ketubot': [6017, 'Ketuvot'], 'bavli-nedarim': [6018, 'Nedarim'], 'bavli-nazir': [6019, 'Nazir'], 'bavli-sotah': [6020, 'Sotah'], 'bavli-gittin': [6021, 'Gittin'], 'bavli-kiddushin': [6022, 'Kiddushin'], 'bavli-bava-kamma': [6023, 'Bava Kamma'], 'bavli-bava-metzia': [6024, 'Bava Metzia'], 'bavli-bava-batra': [6025, 'Bava Batra'], 'bavli-sanhedrin': [6026, 'Sanhedrin'], 'bavli-makkot': [6027, 'Makkot'], 'bavli-shevuot': [6028, 'Shevuot'], 'bavli-avodah-zarah': [6029, 'Avodah Zarah'], 'bavli-horayot': [6030, 'Horayot'], 'bavli-zevachim': [6031, 'Zevachim'], 'bavli-menachot': [6032, 'Menachot'], 'bavli-chullin': [6033, 'Chullin'], 'bavli-bekhorot': [6034, 'Bechorot'], 'bavli-arakhin': [6039, 'Arachin'] };
  window.yuTorah = function (work, sec) {
    const x = M[work], m = /^(\d+)([ab])$/.exec(sec), box = document.getElementById('rmain');
    if (!x || !m || !box || !location.hash.includes(work + '/' + sec) || document.getElementById('yutdaf')) return;
    if (typeof PROFILE !== 'undefined' && PROFILE.pageOut('shiurim')) return;
    const u = `https://www.yutorah.org/daf/${x[0]}/${encodeURIComponent(x[1])}/${m[1]}/${m[2]}`;
    if (typeof PROFILE !== 'undefined' && PROFILE.siteOut(u)) return;   // versions that leave this site out
    const T = (e, h) => document.documentElement.lang === 'he' ? h : e;
    window.abovePage(box, `<details class="card" id="yutdaf" style="font-size:14px;padding:8px 14px;margin-bottom:10px"><summary>🎧 ${T('Shiurim on this daf at YUTorah', 'שיעורים על הדף ב-YUTorah')}</summary><div class="row" style="margin-top:8px"><a class="btnlink ghost" href="${u}" target="_blank" rel="noopener">YUTorah ${x[1]} ${sec} ↗</a></div><div class="mut" style="font-size:12px;margin-top:6px">${T('Link to YUTorah, by permission. Opens on their site.', 'קישור ל-YUTorah, ברשותם. נפתח באתר שלהם.')}</div></details>`);
  };
})();
