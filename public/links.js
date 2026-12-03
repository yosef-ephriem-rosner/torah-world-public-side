/* Links page: square link widgets to good Torah sites (link-out only - we copy nothing from them). */
(function () {
  const S = [
    // [url, name, he, cat, en, he-desc, color]
    ['https://www.sefaria.org', 'Sefaria', 'ספריא', 'texts', 'Open library of Jewish texts (our main source)', 'ספרייה פתוחה של טקסטים יהודיים (המקור העיקרי שלנו)', '#2d5fa8'],
    ['https://hebrewbooks.org', 'HebrewBooks', 'היברובוקס', 'texts', 'Free scans of thousands of seforim (PDF)', 'סריקות חינם של אלפי ספרים', '#7a4a2a'],
    ['https://www.mechon-mamre.org', 'Mechon Mamre', 'מכון ממרא', 'texts', 'Tanakh, Mishnah, Rambam in clean Hebrew', 'תנ״ך, משנה ורמב״ם בעברית נקייה', '#3f6f5a'],
    ['https://he.wikisource.org', 'Hebrew Wikisource', 'ויקיטקסט', 'texts', 'Open Hebrew texts, Wikipedia-style', 'טקסטים עבריים פתוחים', '#5a5a5a'],
    ['https://www.otzar.org', 'Otzar HaChochma', 'אוצר החכמה', 'texts', 'Huge searchable seforim library (paid)', 'ספרייה ענקית וחיפוש (בתשלום)', '#8a2f2f'],
    ['https://www.mechonhadar.org', 'Mechon Hadar', 'מכון הדר', 'shiurim', 'Shiurim and divrei Torah, largely openly licensed (CC BY)', 'שיעורים ודברי תורה, ברובם ברישיון פתוח (CC BY)', '#2a6f77'],
    ['https://www.webyeshiva.org', 'WebYeshiva', 'ווב ישיבה', 'shiurim', 'Online yeshiva with a large archive of classes', 'ישיבה מקוונת עם ארכיון שיעורים גדול', '#5b4b8a'],
    ['https://www.yctorah.org', 'YCT Torah', 'YCT תורה', 'shiurim', 'Virtual library with an open-access audio catalogue', 'ספרייה וירטואלית עם קטלוג שמע פתוח', '#2f6b3a'],
    ['https://dafyomi.org', 'Dafyomi.org', 'דפיומי', 'daf', 'Daf Yomi study aids in English (Kollel Iyun Hadaf)', 'עזרי לימוד לדף היומי באנגלית', '#7a5a2a'],
    ['https://bible.ort.org', 'Bible ORT', 'תנ״ך ORT', 'texts', 'Tanakh with Hebrew text, cantillation and audio', 'תנ״ך עם טעמים והשמעה', '#3a4a7a'],
    ['https://opensiddur.org', 'Open Siddur', 'סידור פתוח', 'texts', 'Openly licensed prayer and source texts', 'סידור וטקסטים ברישיונות פתוחים', '#6b3a5a'],
    ['https://www.yutorah.org', 'YUTorah', 'יוטורה', 'shiurim', 'Thousands of shiurim and articles from Yeshiva University', 'אלפי שיעורים ומאמרים מישיבה יוניברסיטי', '#1f3b73'],
    ['https://outorah.org', 'OU Torah', 'אוטורה', 'shiurim', 'Shiurim, Daf Yomi and parsha from the Orthodox Union', 'שיעורים, דף יומי ופרשה מה-OU', '#0b4f8a'],
    ['https://alldaf.org', 'AllDaf', 'אול דף', 'daf', 'Daf Yomi shiurim, quizzes and a daily app', 'שיעורי דף יומי, חידונים ואפליקציה', '#c2610f'],
    ['https://www.torahanytime.com', 'TorahAnytime', 'תורה אניטיים', 'shiurim', 'Free audio/video shiurim library', 'ספריית שיעורי שמע ווידאו חינם', '#b3262d'],
    ['https://www.kolhalashon.com', 'Kol Halashon', 'קול הלשון', 'shiurim', 'Large Hebrew shiurim and phone-line library', 'מאגר שיעורים וקו טלפוני בעברית', '#2b2b2b'],
    ['https://www.naaleh.com', 'Naaleh', 'נעלה', 'shiurim', 'Online Torah classes, many for women', 'שיעורי תורה באינטרנט, רבים לנשים', '#7b3f8f'],
    ['https://www.yeshiva.co', 'Yeshiva.co', 'ישיבה', 'shiurim', 'Hebrew Torah portal: shiurim and articles', 'פורטל תורני: שיעורים ומאמרים', '#276749'],
    ['https://www.hadran.org.il', 'Hadran', 'הדרן', 'daf', 'Daf Yomi learning, many shiurim by women', 'לימוד דף יומי, שיעורים רבים מפי נשים', '#a0306e'],
    ['https://www.dafyomi.co.il', 'Kollel Iyun Hadaf', 'כולל עיון הדף', 'daf', 'Daf Yomi review questions and outlines', 'שאלות חזרה ותרשימים לדף היומי', '#46618a'],
    ['https://www.dafyomireview.com', 'Daf Yomi Review', 'סקירת דף יומי', 'daf', 'Insights and summaries on the daf', 'חידושים וסיכומים על הדף', '#6b6b2a'],
    ['https://www.dirshu.com', 'Dirshu', 'דרשו', 'daf', 'Halacha and Mishnah Berurah learning programs', 'תוכניות לימוד הלכה ומשנה ברורה', '#14606e'],
    ['https://www.chabad.org', 'Chabad.org', 'חב״ד', 'general', 'Torah, parsha, holidays, audio and Q&A', 'תורה, פרשה, חגים, שמע ושאלות', '#d9a31a'],
    ['https://torah.org', 'Torah.org', 'תורה.אורג', 'general', 'Weekly Torah divrei Torah (Project Genesis)', 'דברי תורה שבועיים (פרויקט בראשית)', '#3a5a9b'],
    ['https://aish.com', 'Aish', 'אש', 'general', 'Articles and videos on Jewish living', 'מאמרים וסרטונים על חיים יהודיים', '#c0392b'],
    ['https://www.myjewishlearning.com', 'My Jewish Learning', 'ללמוד יהדות', 'general', 'Introductions to Jewish life and thought', 'מבואות לחיים ולמחשבה יהודית', '#2e7d6b'],
    ['https://www.thetorah.com', 'TheTorah.com', 'התורה.קום', 'general', 'Academic Bible articles', 'מאמרים אקדמיים על התנ״ך', '#555f8a'],
    ['https://rabbisacks.org', 'Rabbi Sacks', 'הרב זקס', 'general', 'Covenant & Conversation and more', 'ברית ושיחה ועוד', '#1d3557'],
    ['https://www.halachipedia.com', 'Halachipedia', 'הלכפדיה', 'halacha', 'Halacha encyclopedia with sources', 'אנציקלופדיית הלכה עם מקורות', '#41703f'],
    ['https://www.hebcal.com', 'Hebcal', 'הבקל', 'halacha', 'Jewish calendar, zmanim, parsha and yahrzeit', 'לוח שנה, זמנים, פרשה ויארצייט', '#8d5524']
  ];
  const CATS = { all: ['All', 'הכול'], texts: ['Texts', 'טקסטים'], shiurim: ['Shiurim', 'שיעורים'], daf: ['Daf Yomi', 'דף יומי'], general: ['Articles & portals', 'מאמרים ופורטלים'], halacha: ['Halacha & calendar', 'הלכה ולוח'] };
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  window.linksPage = function (cat) {
    cat = CATS[cat] ? cat : 'all';
    const he = document.documentElement.lang === 'he', i = he ? 1 : 0, app = document.getElementById('app');
    const items = S.filter(x => cat === 'all' || x[3] === cat);
    app.innerHTML = `<div class="card"><h2 style="margin:0 0 4px">${he ? 'קישורים לאתרי תורה' : 'Torah sites & links'}</h2>
      <p class="mut" style="margin:0 0 10px">${he ? 'אתרים טובים ללימוד. הקישורים נפתחים באתר המקורי — איננו מעתיקים את התוכן שלהם, ואנחנו לא קשורים אליהם.' : 'Good places to learn. Links open the original site - we do not copy their content, and we are not affiliated with them.'}</p>
      <div class="lkcats" role="tablist">${Object.keys(CATS).map(k => `<a href="#/links${k === 'all' ? '' : '/' + k}" class="lkc${k === cat ? ' on' : ''}" aria-current="${k === cat}">${CATS[k][i]}</a>`).join('')}</div>
      <div class="lkgrid">${items.map(x => `<a class="lktile" href="${x[0]}" target="_blank" rel="noopener noreferrer" style="--c:${x[6]}"><span class="lkmark" aria-hidden="true">${esc((he ? x[2] : x[1]).trim().charAt(0))}</span><b>${esc(he ? x[2] : x[1])}</b><span class="lkd">${esc(he ? x[5] : x[4])}</span><span class="lkgo" aria-hidden="true">↗</span></a>`).join('')}</div>
      <p class="mut" style="font-size:12px;margin-top:12px">${he ? 'יש אתר שחסר? שלחו לנו דרך "דיווח על באג / הצעה לתכונה" בתחתית העמוד.' : 'Missing a site? Tell us through "Report a bug / suggest a feature" in the footer.'}</p></div>`;
  };
})();
