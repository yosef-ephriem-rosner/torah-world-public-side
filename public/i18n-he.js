/* Hebrew interface for Torah World: exact-phrase map + patterns + full Hebrew pages (About / Terms / Privacy).
   app.js translates visible UI text nodes and attributes after every render when the interface language is Hebrew.
   Book names, commentator names, license/source lines and the texts themselves are data and stay as they are. */
(function () {
  const E = {
    "Skip to content": "דלג לתוכן", "Learn": "לימוד", "Chavrusa": "חברותא", "Log in": "התחברות", "Log out": "התנתקות", "Search": "חיפוש", "Find": "חיפוש",
    "Home": "בית", "Bookmarks": "סימניות", "Terms": "תנאי שימוש", "Privacy": "פרטיות", "Mefarshim": "מפרשים", "About & licenses": "אודות ורישיונות",
    "Answered": "נענו", "Unanswered": "ללא מענה", "Any answer state": "כל מצב תשובה", "Any author": "כל מחבר", "Any level": "כל רמה", "Any topic": "כל נושא", "All types": "כל הסוגים",
    "Avreich / kollel": "אברך / כולל", "Student": "תלמיד", "Talmid chacham": "תלמיד חכם", "Rav / posek": "רב / פוסק", "Rosh yeshiva": "ראש ישיבה", "Working man (baal habayis)": "בעל הבית",
    "Book": "ספר", "By position": "לפי מיקום", "Newest": "החדשים ביותר", "Top voted": "הכי מדורגים", "Longest": "הארוך ביותר",
    "Commentary on the whole page": "מפרשים על כל הדף", "Commentary size": "גודל המפרשים", "Continue reading": "המשך קריאה", "Details": "פרטים", "English": "אנגלית", "Hebrew": "עברית", "Yiddish": "יידיש",
    "Filter": "סינון", "Filters": "מסננים", "Find a chavrusa": "מצאו חברותא", "Find a learning partner — now or scheduled": "מצאו שותף ללימוד — עכשיו או במועד קבוע", "Learn with a partner, now or scheduled": "למדו עם שותף, עכשיו או במועד קבוע",
    "Learn with a partner, now or scheduled ": "למדו עם שותף, עכשיו או במועד קבוע",
    "Highlights of notes": "הדגשות של הערות", "How it works": "איך זה עובד", "Language": "שפה", "Layout": "פריסה", "License": "רישיון", "Log in / Register": "התחברות / הרשמה", "Register": "הרשמה",
    "Looking for a chavrusa?": "מחפשים חברותא?", "Markers (◆ commentary, ★ notes)": "סימונים (◆ מפרשים, ★ הערות)", "Mefarshim bookshelf": "ארון המפרשים", "Mefarshim shelf": "מדף המפרשים",
    "More results": "עוד תוצאות", "My level": "הרמה שלי", "Name": "שם", "Passcode": "סיסמה", "Nikud, trop, punctuation and final letters are ignored.": "ניקוד, טעמים, פיסוק ואותיות סופיות אינם נחשבים.",
    "No bookmarks yet. Use the ☆ button on any page.": "אין עדיין סימניות. השתמשו בכפתור ☆ בכל דף.", "No matching notes.": "אין הערות מתאימות.", "No notes here yet. Be the first!": "אין כאן הערות עדיין. היו הראשונים!",
    "No open requests yet.": "אין עדיין בקשות פתוחות.", "Notes": "הערות", "Only my notes": "ההערות שלי בלבד", "My notes": "ההערות שלי", "Pick up where you left off": "המשיכו מהמקום שעצרתם",
    "Pick a book to see all of its commentaries. Each can be read on its own, chapter by chapter.": "בחרו ספר כדי לראות את כל מפרשיו. אפשר לקרוא כל מפרש בנפרד, פרק אחר פרק.",
    "Please log in to do that.": "יש להתחבר כדי לבצע פעולה זו.", "Post request": "פרסום בקשה", "Questions": "שאלות", "Read each commentary on its own": "קראו כל מפרש בנפרד", "Read on its own": "קריאה בנפרד",
    "Saved pages are kept in this browser.": "העמודים השמורים נשמרים בדפדפן זה.", "Search the texts": "חיפוש בטקסטים", "Second Temple": "בית שני", "Short lines · one phrase per line (simple layout)": "שורות קצרות · ביטוי אחד בכל שורה (פריסה פשוטה)",
    "Show": "הצגה", "Side panel": "לוח צד", "Simple text": "טקסט פשוט", "Simple text (best on phones)": "טקסט פשוט (מומלץ לטלפונים)", "Adaptive layout (fits window)": "פריסה מתאימה (מותאמת לחלון)",
    "Sources & licenses": "מקורות ורישיונות", "Sources & licenses by book": "מקורות ורישיונות לפי ספר", "Start here": "מתחילים כאן", "Text": "טקסט", "Text & commentary (10+)": "טקסט ומפרשים (10+)", "Text size": "גודל הטקסט",
    "These mefarshim are organized by their own sections, so they are not tied to a single line here.": "מפרשים אלה מאורגנים לפי חלוקתם שלהם ולכן אינם קשורים כאן לשורה אחת.",
    "This page": "עמוד זה", "Version": "מהדורה", "Wants": "מחפשים", "What": "מה", "When": "מתי", "Where": "היכן", "Whole book": "כל הספר", "Words and phrases": "מילים וביטויים",
    "text + commentary": "טקסט + מפרשים", "text only": "טקסט בלבד", "commentary only": "מפרשים בלבד", "exact phrase": "ביטוי מדויק", "ignore prefixes (ו ה ב כ ל מ ש)": "התעלמות מתחיליות (ו ה ב כ ל מ ש)",
    "any level": "כל רמה", "all books": "כל הספרים", "all categories": "כל הקטגוריות", "close.": "סגירה.", "skip": "דילוג", "Code": "קוד", "previous / next section ·": "הפרק הקודם / הבא ·", "search ·": "חיפוש ·",
    "to search the texts": "לחיפוש בטקסטים", "Esc": "Esc", "Keyboard:": "מקלדת:", "Tip: select specific words in the text first to anchor the note to them.": "טיפ: סמנו תחילה מילים מסוימות בטקסט כדי לעגן אליהן את ההערה.",
    "Click a segment to see its commentary and links. Select words to attach a note to them.": "לחצו על קטע כדי לראות את המפרשים והקישורים שלו. סמנו מילים כדי לצרף להן הערה.",
    "Learn the text. Add your notes and questions right on the words. See the mefarshim and links beside it.": "למדו את הטקסט. הוסיפו הערות ושאלות ישירות על המילים. ראו לצידו את המפרשים והקישורים.",
    "Level is self-declared (used for labels and \"professionals only\" notes). New here? Fill all and press Register.": "הרמה מוצהרת בעצמכם (משמשת לתוויות ולהערות ״לאנשי מקצוע בלבד״). חדשים כאן? מלאו הכול ולחצו הרשמה.",
    "A video room link (Jitsi) is created automatically.": "קישור לחדר וידאו (Jitsi) נוצר אוטומטית.", "Everyone": "כולם", "Only me (private)": "רק אני (פרטי)", "Professionals only": "לאנשי מקצוע בלבד", "Professionals only (avreich+)": "לאנשי מקצוע בלבד (אברכים ומעלה)",
    "Self-declared. Older notes keep the level they were posted with.": "מוצהרת בעצמכם. הערות ישנות שומרות את הרמה שבה פורסמו.", "Visible to": "גלוי ל", "Title": "כותרת", "Topics": "נושאים", "Create": "יצירה", "Join": "הצטרפות", "Groups": "קבוצות", "A group": "קבוצה",
    "Close": "סגירה", "Done": "סיום", "Off": "כבוי", "Inner": "פנימי", "Outer": "חיצוני", "Reset to default": "איפוס לברירת מחדל", "Expand all": "פתיחת הכול", "Collapse all": "סגירת הכול", "Show all mefarshim": "הצגת כל המפרשים", "Report": "דיווח",
    "Back to the book": "חזרה לספר", "Also link to": "קישור גם אל", "None yet.": "אין עדיין.", "None.": "אין.", "Not available yet": "אינו זמין עדיין", "Unknown book.": "ספר לא מוכר.", "Loading commentaries…": "טוען מפרשים…",
    "No commentaries for this book.": "אין מפרשים לספר זה.", "No imported commentary on this segment.": "אין מפרשים מיובאים על קטע זה.", "No matches in the text.": "אין התאמות בטקסט.", "This section isn't available yet": "פרק זה אינו זמין עדיין",
    "Choose a book.": "בחרו ספר.", "All bookmarks": "כל הסימניות", "Video room ↗": "חדר וידאו ↗", "accepted ✓": "התקבלה ✓", "suggested": "מוצע", "auto": "אוטומטי", "source": "מקור", "— nothing —": "— כלום —",
    "comment only (not an answer)": "הערה בלבד (לא תשובה)", "I'm in — message": "אני בעניין — שליחת הודעה", "Requests I answered": "בקשות שעניתי עליהן", "Responses to my requests": "תגובות לבקשותיי", "(no groups — join one in My page)": "(אין קבוצות — הצטרפו לאחת בעמוד שלי)",
    "Choose which mefarshim appear around the text. Inner = next to the text, outer = the outside column. Changes show immediately.": "בחרו אילו מפרשים יופיעו סביב הטקסט. פנימי = ליד הטקסט, חיצוני = בעמודה החיצונית. השינויים מופיעים מיד.",
    "All mefarshim are hidden. Use \"Show all mefarshim\".": "כל המפרשים מוסתרים. השתמשו ב״הצגת כל המפרשים״.", "Mefarshim on this phrase:": "מפרשים על ביטוי זה:", "Whole segment": "כל הקטע", "Whole verse": "כל הפסוק", "Whole mishnah": "כל המשנה",
    "Simple text · tap a line for Rashi, Tosafot and the other mefarshim": "טקסט פשוט · לחצו על שורה כדי לראות רש״י, תוספות ושאר המפרשים", "Imported from the Sefaria link graph. Opens the source on Sefaria.": "מיובא מרשת הקישורים של ספריא. פותח את המקור באתר ספריא.",
    "Choose a mefaresh": "בחירת מפרש", "Choose which mefarshim to show": "בחירת המפרשים להצגה", "Write here…": "כתבו כאן…", "invite code": "קוד הזמנה", "new group name": "שם לקבוצה חדשה", "optional short title": "כותרת קצרה (אופציונלי)",
    "self-declared": "מוצהר בעצמכם", "comma separated — topics are also added automatically": "מופרדים בפסיקים — נושאים נוספים גם אוטומטית", "# verse/line": "# פסוק/שורה",
    "Close panel": "סגירת הלוח", "Next section": "הפרק הבא", "Previous section": "הפרק הקודם", "Report this note as inappropriate": "דיווח על הערה זו כבלתי הולמת",
    "← All books": "← כל הספרים", "☰ Panel": "☰ לוח", "⚙ View": "⚙ תצוגה", "⚙ Mefarshim": "⚙ מפרשים", "❓ Question": "❓ שאלה", "📝 Note / insight": "📝 הערה / חידוש",
    "Thanks - reported": "תודה — הדיווח התקבל", "Flagged": "סומן", "Posted": "פורסם", "Saved": "נשמר", "Sent": "נשלח", "Bookmarked": "נוסף לסימניות", "Bookmark removed": "הוסר מהסימניות",
    "Too many requests - please wait a few minutes and try again.": "יותר מדי בקשות — המתינו כמה דקות ונסו שוב.", "Login required": "נדרשת התחברות", "Name taken": "השם תפוס",
    "Answer state": "מצב תשובה", "Author": "מחבר", "Author level": "רמת המחבר", "Bookmark this page": "סימון עמוד זה", "Breadcrumb": "נתיב ניווט", "Color scheme": "ערכת צבעים", "Commentary, links and notes": "מפרשים, קישורים והערות",
    "Filter books": "סינון ספרים", "Find a book": "חיפוש ספר", "Go to chapter": "מעבר לפרק", "Go to page": "מעבר לדף", "Larger commentary text": "הגדלת גודל המפרשים", "Larger text": "הגדלת הטקסט", "Main": "ראשי",
    "Next page (arrow key)": "הדף הבא (מקש חץ)", "Next section (arrow key)": "הפרק הבא (מקש חץ)", "Open commentary and notes panel": "פתיחת לוח המפרשים וההערות", "Page layout": "פריסת הדף",
    "Previous page (arrow key)": "הדף הקודם (מקש חץ)", "Previous section (arrow key)": "הפרק הקודם (מקש חץ)", "Search these notes": "חיפוש בהערות אלה", "Smaller commentary text": "הקטנת גודל המפרשים", "Smaller text": "הקטנת הטקסט",
    "Sort notes": "מיון הערות", "Time zone": "אזור זמן", "Toggle dark mode": "מעבר בין מצב כהה לבהיר", "Topic": "נושא", "Type": "סוג", "commentator (e.g. Rashi)": "מפרש (למשל רש״י)", "filter by topic/text": "סינון לפי נושא/טקסט",
    "מפרשים – choose mefarshim to show": "מפרשים – בחירת המפרשים להצגה", "עב – interface language (English / Hebrew)": "עב – שפת הממשק (אנגלית / עברית)",
    "Find a book… (e.g. Berakhot, תהילים)": "חיפוש ספר… (למשל ברכות, תהילים)", "Now / Sun–Thu 20:00–21:30": "עכשיו / א׳–ה׳ 20:00–21:30", "e.g. Gemara Berakhos 2a, iyun": "למשל גמרא ברכות ב ע״א, עיון",
    "min 6 characters": "לפחות 6 תווים", "optional: Berakhot 2a": "אופציונלי: ברכות ב ע״א", "pace, style (iyun / bekius), notes": "קצב, סגנון (עיון / בקיאות), הערות",
    "Bookmark": "סימנייה", "Choose mefarshim": "בחירת מפרשים", "Dark / light": "כהה / בהיר", "Interface language": "שפת הממשק",
    "Click any verse or line to open its mefarshim, cross-references and the community notes. Select words to attach a note or a question to exactly those words. Notes can be private, public, professionals-only, or group-only. Anyone can answer, comment and vote. Every text and commentary shows its source and license under the page.": "לחצו על כל פסוק או שורה כדי לפתוח את מפרשיו, ההפניות והערות הקהילה. סמנו מילים כדי לצרף להן הערה או שאלה בדיוק על אותן מילים. הערות יכולות להיות פרטיות, ציבוריות, לאנשי מקצוע בלבד או לקבוצה בלבד. כל אחד יכול לענות, להגיב ולהצביע. כל טקסט ומפרש מציג את מקורו ורישיונו מתחת לעמוד.",
    "צורת הדף · Printed page (fixed)": "צורת הדף (קבועה)", "צורת הדף · Vilna-style page with mefarshim": "צורת הדף בסגנון וילנא עם מפרשים", "ניקוד · Nikud (vowels)": "ניקוד", "טעמים · Cantillation marks": "טעמי המקרא",
    "כתב רש״י · Rashi script (off = regular letters)": "כתב רש״י (כבוי = אותיות רגילות)", "חברותא · Chavrusa board": "לוח חברותא", "מפרשים · Mefarshim on the page": "מפרשים על הדף", "תרגום אונקלוס · Onkelos": "תרגום אונקלוס",
    "Text:": "טקסט:", "Gemara": "גמרא", "Mishna": "משנה", "Mishnah": "משנה", "Tanach": "תנ״ך", "Tanakh": "תנ״ך", "Yerushalmi": "ירושלמי", "Tosefta": "תוספתא", "Midrash": "מדרש", "Halakhah": "הלכה", "Responsa": "שו״ת", "Musar": "מוסר", "Chasidut": "חסידות", "Kabbalah": "קבלה", "Jewish Thought": "מחשבת ישראל", "Liturgy": "תפילה", "Talmud Bavli": "תלמוד בבלי",
    "Torah World": "עולם התורה", "Sort": "מיון", "Library": "הספרייה", "Quick jump (Ctrl+K)": "מעבר מהיר (Ctrl+K)", "Quick search": "חיפוש מהיר", "No results": "אין תוצאות",
    "Torah · Prophets · Writings": "תורה · נביאים · כתובים", "The six orders": "ששת הסדרים", "Bavli · with all mefarshim": "בבלי · עם כל המפרשים", "The Talmud of the Land of Israel": "תלמוד ארץ ישראל", "Beraitot of the Tannaim": "ברייתות התנאים", "Rabbah · Aggadah · Halakhah": "רבה · אגדה · הלכה", "Rambam · Shulchan Arukh · Tur": "רמב״ם · שולחן ערוך · טור", "Geonim · Rishonim · Acharonim": "גאונים · ראשונים · אחרונים", "Character and growth": "מידות וצמיחה", "Breslov · Chabad · and more": "ברסלב · חב״ד ועוד", "Zohar · Arizal · Ramchal": "זוהר · אריז״ל · רמח״ל", "Philosophy and hashkafa": "פילוסופיה והשקפה", "Siddur · Haggadah · Piyutim": "סידור · הגדה · פיוטים", "Apocrypha · Philo · Josephus": "ספרים חיצוניים · פילון · יוספוס", "relevance": "רלוונטיות", "reading order": "סדר קריאה", "Search tips": "טיפים לחיפוש", "Did you mean:": "אולי התכוונתם:",
    "Several words: all must appear (closest first)": "כמה מילים: כולן חייבות להופיע (הקרובות ביותר קודם)", "\"in quotes\": exact phrase": "במירכאות: ביטוי מדויק", "-word: leave a word out": "-מילה: הוצאת מילה מהחיפוש", "near:3 : all words within 3 words": "near:3 : כל המילים בטווח של 3 מילים",
    "You can type in Latin letters (bereshis, shema yisroel) and misspell: close spellings are found too": "אפשר להקליד באותיות לטיניות (bereshis, shema yisroel) וגם לטעות באיות: איותים קרובים יימצאו גם הם", "Statistics": "סטטיסטיקה", "Edit": "עריכה", "Delete": "מחיקה", "Reply": "תגובה", "Answer": "תשובה", "Comment": "הערה", "Cancel": "ביטול", "Save": "שמירה", "Post": "פרסום", "Send": "שליחה"
  };
  // patterns: [regex, replacement function]
  const P = [
    [/^(\d+) books$/, m => m[1] + " ספרים"],
    [/^(\d+) books · press$/, m => m[1] + " ספרים · לחצו"],
    [/^(\d+) commentaries\. Open one to read it on its own, section by section\.$/, m => m[1] + " מפרשים. פתחו אחד כדי לקרוא אותו בנפרד, חלק אחר חלק."],
    [/^Read (.+) on its own page ↗$/, m => "קריאת " + m[1] + " בנפרד ↗"],
    [/^Read (.+) on its own$/, m => "קריאת " + m[1] + " בנפרד"],
    [/^Notes \((\d+)\)$/, m => "הערות (" + m[1] + ")"],
    [/^Notes & Q&A — (.+)$/, m => "הערות ושאלות ותשובות — " + m[1]],
    [/^Search: (.+)$/, m => "חיפוש: " + m[1]],
    [/^Words and phrases across all (\d+) books$/, m => "מילים וביטויים בכל " + m[1] + " הספרים"],
    [/^Show the next 120 of (\d+) remaining sections ▾$/, m => "הצגת 120 הבאים מתוך " + m[1] + " קטעים נותרים ▾"],
    [/^(\d+) repl(?:y|ies)$/, m => m[1] + " תגובות"],
    [/^Commentary \((\d+)\)$/, m => "מפרשים (" + m[1] + ")"],
    [/^Links \((\d+)\)$/, m => "קישורים (" + m[1] + ")"],
    [/^(.+) · ([֐-׿][֐-׿״׳ \-]*)$/, m => m[2]],
    [/^([֐-׿][֐-׿״׳ \-.,]*) \((?:Daf|Chapter|Page|Siman|Halakha|Section|Perek) [^)]*\)$/, m => m[1]],
    [/^(\d+) more on other parts of this (?:segment|verse|mishnah)$/, m => m[1] + " נוספים בחלקים אחרים"],
    [/^([\u0590-\u05FF][^A-Za-z·]*) · [A-Za-z].*$/, m => m[1].trim()],
    [/^(.+) \/ Register$/, m => m[1] + " / הרשמה"],
    [/^Mefarshim on this phrase:\s*$/, () => "מפרשים על ביטוי זה:"]
  ];
  const ABOUT = (opts) => `<h1 style="font-size:30px">אודות ורישיונות</h1>
  <div class="card"><h2 style="font-size:19px">מה זה</h2><p>עולם התורה הוא אתר חינמי ולא מסחרי ללימוד תנ״ך, משנה, גמרא וספרים רבים נוספים עם מפרשיהם, עם הערות, שאלות ותשובות המעוגנות במילים מדויקות, ולוח חברותא.</p>
  <h2 style="font-size:19px">מאין הטקסטים</h2><p>כל הטקסטים והמפרשים מגיעים מייצוא הנתונים הפתוח הרשמי של <a href="https://www.sefaria.org" target="_blank" rel="noopener">ספריא</a>. כל טקסט שומר על הרישיון והקרדיט שלו (נחלת הכלל, CC0, CC-BY, CC-BY-SA או CC-BY-NC), המוצגים להלן לכל ספר וגם מתחת לכל עמוד שאתם קוראים. טקסטים שרישיונם לא ידוע או מוגבל אינם מועתקים. מכיוון שחלק מהטקסטים הם CC-BY-NC, כל האתר הוא <b>לא מסחרי</b>.</p>
  <h2 style="font-size:19px">קוד</h2><p>קוד האתר מפורסם ב-<a href="https://github.com/yosef-ephriem-rosner/torah-world-public-side" target="_blank" rel="noopener">github.com/yosef-ephriem-rosner/torah-world-public-side</a> תחת רישיון PolyForm Noncommercial. פריסת הדף בסגנון וילנא משתמשת בתוכנה הפתוחה <a href="https://github.com/TalmudLab/daf-renderer" target="_blank" rel="noopener">daf-renderer</a> (MIT); הגופנים הם Frank Ruhl Libre ו-Noto Rashi Hebrew (רישיון SIL Open Font).</p>
  <p class="mut"><a href="#/terms">תנאי שימוש</a> · <a href="#/privacy">פרטיות</a></p></div>
  <div class="card"><h2 style="font-size:19px">מקורות ורישיונות לפי ספר</h2><div class="row"><label for="abook">ספר</label><select id="abook">${opts}</select></div><div id="alic" class="mut">בחרו ספר.</div></div>`;
  const TEXTS = {
    terms: ["תנאי שימוש (טיוטה)", ["תנאים אלה הם טיוטה ואינם ייעוץ משפטי; הם יסוכמו סופית לפני ההשקה לציבור.", "עולם התורה חינמי ולא מסחרי. אין להשתמש בו או בטקסטים שבו למטרות מסחריות.", "הטקסטים מגיעים מספריא ושומרים על הרישיונות והקרדיטים שלהם (ראו אודות ורישיונות). מותר להשתמש בהם רק כפי שהרישיונות מתירים.", "הערות, שאלות ותשובות נכתבות על ידי משתמשים. הן דעותיהם של כותביהן, מסומנות ברמה המוצהרת בעצמם, ואינן הכרעות הלכתיות (פסק). לשאלה הלכתית פנו לרבכם.", "בפרסום הערה ציבורית אתם מתירים למשתמשים אחרים לקרוא אותה באתר. אפשר למחוק את ההערות שלכם בכל עת. הערות פרטיות גלויות רק לכם.", "אין לפרסם תוכן בלתי חוקי, פוגעני או מטעה, ספאם, או מידע פרטי של אחרים. אנו רשאים להסיר תוכן או חשבונות שמפרים כללים אלה.", "האתר מסופק כפי שהוא, ללא אחריות מכל סוג."]],
    privacy: ["פרטיות (טיוטה)", ["עמוד זה הוא טיוטה ואינו ייעוץ משפטי.", "מה אנו שומרים: שם המשתמש שבחרתם, הרמה שהצהרתם עליה, גיבוב מלוח (hash) של הסיסמה (איננו יכולים לקרוא אותה), ההערות, השאלות, התשובות, ההצבעות, הקבוצות שהצטרפתם אליהן ובקשות והודעות החברותא שלכם.", "איננו מבקשים דוא״ל או שם אמיתי ואיננו משתמשים בעוגיות פרסום או מעקב. עוגיית התחברות אחת שומרת אתכם מחוברים (90 יום). העדפות הקריאה שלכם (גודל טקסט, מצב כהה, עמודים אחרונים, סימניות) נשמרות רק בדפדפן שלכם.", "Cloudflare מארחת את האתר ומעבדת את בקשות הרשת, שעשויות לכלול נתונים טכניים כמו כתובות IP.", "הערות פרטיות גלויות רק לכם; הערות ציבוריות גלויות לכולם; הערות ״לאנשי מקצוע בלבד״ ו״לקבוצה בלבד״ גלויות לאנשים שהתוויות מתירות להם.", "למחיקת חשבון או הערות, מחקו את ההערות באתר או פנו לבעל האתר."]]
  };
  const FOOT = 'טקסטים ונתוני קישורים מ-<a href="https://www.sefaria.org" target="_blank" rel="noopener">Sefaria.org</a> — הטקסט העברי תחת CC-BY-SA / CC-BY-NC / נחלת הכלל כפי שמסומן בכל מקור. לא מסחרי. הערות משתמשים אינן הכרעות הלכתיות; תוויות ה״רמה״ מוצהרות בעצמן.';
  const FOOTLINKS = '<a href="#/about">אודות ורישיונות</a> · <a href="#/terms">תנאי שימוש</a> · <a href="#/privacy">פרטיות</a> · <a href="#/bookmarks">סימניות</a> · <a href="#/mefarshim">מפרשים</a> · <a href="#/shiurim">שיעורים</a> · <a href="#/links">קישורים</a> · <a href="#" data-fb>דיווח על באג / הצעה לתכונה</a><br>';
  Object.assign(E, { 'Shiurim': 'שיעורים', 'Links': 'קישורים', 'Learn': 'לימוד', 'Library': 'ספרייה', 'Search': 'חיפוש', 'Mefarshim': 'מפרשים', 'Bookmarks': 'סימניות', 'Community': 'קהילה', 'About': 'אודות', 'About & licenses': 'אודות ורישיונות', 'Terms': 'תנאי שימוש', 'Privacy': 'פרטיות', 'Source code': 'קוד המקור', 'Report a bug / suggest a feature': 'דיווח על באג / הצעה לתכונה', 'Free Torah learning: Tanach, Mishnah, Gemara and sefarim with their mefarshim.': 'לימוד תורה חינם: תנ״ך, משנה, גמרא וספרים עם מפרשיהם.' });
  // QA additions: strings that stayed English in the Hebrew UI
  Object.assign(E, { 'Handwriting to text': 'כתב יד לטקסט', 'Request a sefer': 'בקשת ספר', 'Listen, read transcripts, search them': 'האזינו, קראו תמלולים וחפשו בהם', 'Torah sites & links': 'קישורים לאתרי תורה', 'YUTorah, OU, Chabad, Kol Halashon and more': 'YUTorah, OU, חב״ד, קול הלשון ועוד' });
  P.push([/^Text & commentary \((\d+)\)$/, m => 'טקסט ומפרשים (' + m[1] + ')'], [/^Search:\s*$/, () => 'חיפוש:'], [/^Live layout · (.+) \(inner\) · (.+) \(outer\) — click any part for notes & the full commentary ·?$/, m => 'פריסה חיה · ' + m[1] + ' (פנימי) · ' + m[2] + ' (חיצוני) — לחצו על כל חלק להערות ולמפרשים המלאים ·'], [/^צורת הדף · (.+) \(inner\) · (.+) \(outer\) — click any part for notes & the full commentary ·?$/, m => 'צורת הדף · ' + m[1] + ' (פנימי) · ' + m[2] + ' (חיצוני) — לחצו על כל חלק להערות ולמפרשים המלאים ·']);
  Object.assign(E, { 'Read from the print by a computer. Expect some wrong words; check the printed sefer before relying on it.': 'הטקסט נקרא מן הדפוס על ידי מחשב. ייתכנו מילים שגויות; יש לבדוק בספר המודפס לפני שסומכים עליו.' });
  Object.assign(E, { 'Choose your version': 'בחירת גרסה', 'This book is not part of the version you chose': 'ספר זה אינו כלול בגרסה שבחרתם', 'This page has no text edition yet in the version you chose. The mefarshim and the original page are available.': 'לדף זה אין עדיין נוסח בגרסה שבחרתם. המפרשים והדף המקורי זמינים.' });
  Object.assign(E, { 'Original page': 'הדף המקורי', 'Show the English translation': 'הצגת התרגום לאנגלית', 'Show a photo of the original printed page': 'הצגת צילום הדף המודפס המקורי', 'English version': 'גרסת התרגום', 'Holy names are abbreviated, footnotes removed': 'השמות הקדושים מקוצרים, הערות השוליים הוסרו', 'Community translation: quality varies': 'תרגום קהילתי: האיכות משתנה', 'source': 'מקור', 'Fit': 'התאמה',
    'Previous photo': 'הצילום הקודם', 'Next photo': 'הצילום הבא', 'Zoom in': 'הגדלה', 'Zoom out': 'הקטנה', 'Close original page': 'סגירת הדף המקורי', 'Original page, scroll to move': 'הדף המקורי, גללו כדי לזוז', 'The photo could not be loaded.': 'לא ניתן לטעון את הצילום.',
    'Photo of the original print: holy names appear in full. Treat printouts with care.': 'צילום הדפוס המקורי: השמות הקדושים מופיעים במלואם. יש לנהוג בכבוד בדפים מודפסים.' });
  window.HE = { E, P, ABOUT, TEXTS, FOOT, FOOTLINKS };
})();
