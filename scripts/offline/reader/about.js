/* The two information pages, Hebrew and English. */
var ABOUT = {
  copy: {
    he: `<h1>איך מעתיקים הלאה</h1>
<p>מותר ורצוי להעתיק את הספרייה לאחרים, בחינם. אין צורך לשאול.</p>
<h2>ממחשב להתקן זיכרון</h2><ol><li>מחברים למחשב דיסק און קי, או כרטיס זיכרון בתוך קורא כרטיסים.</li><li>מוצאים את התיקייה שבה נמצא הקובץ <b dir="ltr">index.html</b>.</li><li>לוחצים על <b>התיקייה כולה</b> בלחצן הימני, ובוחרים "העתק".</li><li>פותחים את ההתקן, לוחצים בלחצן הימני במקום ריק, ובוחרים "הדבק".</li><li>מחכים עד שההעתקה נגמרת, ואז מוציאים את ההתקן ("הוצאה בטוחה").</li></ol>
<h2>מהתקן זיכרון למחשב אחר</h2><ol><li>מעתיקים את התיקייה כולה מן ההתקן אל המחשב, למשל אל "מסמכים". אפשר גם לפתוח ישר מן ההתקן, אבל זה איטי יותר.</li><li>פותחים את התיקייה ולוחצים לחיצה כפולה על <b dir="ltr">index.html</b>.</li></ol>
<h2>אם משהו לא עובד</h2><ul><li>אם קיבלתם קובץ <b dir="ltr">zip</b>: לחצן ימני, "חלץ הכול", ורק אז לפתוח. מתוך הקובץ הדחוס הספרייה לא תעבוד.</li><li>אם מופיע "הקובץ חסר": ההעתקה לא הושלמה. מעתיקים שוב את התיקייה כולה.</li><li>הספרייה נבדקה בדפדפנים Chrome ו־Firefox. גם Edge מתאים. הדפדפן הישן Internet Explorer לא מתאים.</li></ul>
<h2>מה צריך לשמור בכל העתק</h2><ul><li>להעתיק את התיקייה כולה, עם <b dir="ltr">licenses</b>. שם כתוב מאיזו מהדורה בא כל ספר ומה הרישיון שלו.</li><li>לא למכור ולא לקחת כסף על הספרים. חלק מן הטקסטים ניתנו לשימוש לא מסחרי בלבד.</li><li>מי שמשנה טקסט: יכתוב ששינה, וישאיר את שם המקור ואת אותו רישיון.</li></ul>`,
    en: `<h1>How to copy this on</h1>
<p>You may copy this library to others, free of charge, and you are asked to. No need to ask permission.</p>
<h2>From a computer to a memory stick</h2><ol><li>Connect a USB stick, or a memory card in a card reader.</li><li>Find the folder that holds the file <b>index.html</b>.</li><li>Right-click <b>the whole folder</b> and choose "Copy".</li><li>Open the stick, right-click an empty place and choose "Paste".</li><li>Wait until copying ends, then remove the stick ("Safely remove").</li></ol>
<h2>From a memory stick to another computer</h2><ol><li>Copy the whole folder from the stick to the computer, for example into "Documents". It also opens straight from the stick, only slower.</li><li>Open the folder and double-click <b>index.html</b>.</li></ol>
<h2>If something does not work</h2><ul><li>If you received a <b>zip</b> file: right-click it, choose "Extract all", and only then open it. Inside the zip the library does not work.</li><li>If you see "a file is missing": copying was not finished. Copy the whole folder again.</li><li>The library was tested in Chrome and Firefox. Edge fits too. The old Internet Explorer does not.</li></ul>
<h2>What to keep with every copy</h2><ul><li>Copy the whole folder, with <b>licenses</b>. It says which edition every sefer came from and what its license is.</li><li>Do not sell it and do not charge for the seforim. Some of the texts were given for non-commercial use only.</li><li>Whoever changes a text: say that it was changed, and keep the name of the source and the same license.</li></ul>`
  },
  about: {
    he: `<h1>אודות הספרייה</h1><p>ספרייה תורנית שפועלת ללא אינטרנט. כל הספרים נמצאים בתוך התיקייה הזאת. הדף אינו פונה לשום כתובת ברשת ואינו שולח שום דבר. מה שנשמר (מקום אחרון, גודל אותיות) נשמר רק במחשב הזה.</p>
<ul><li>השמות הקדושים אינם כתובים במלואם בשום מקום בספרייה.</li><li>רוב הטקסטים הוקלדו או נקראו בידי אחרים, ויש בהם טעויות. אין לסמוך עליהם להלכה למעשה בלי לבדוק בספר מודפס ולשאול רב.</li><li>המקור והרישיון של כל ספר כתובים בעמוד "מקורות ורישיונות" ובתחתית כל עמוד לימוד.</li><li>הכול בחינם, ללא פרסומות.</li></ul><h2>מה צריך אינטרנט ואינו כאן</h2><ul><li>שיעורי שמע, חברותא, וצילומי הדפים של הדפוסים. הם נמצאים רק באתר Torah World.</li></ul>`,
    en: `<h1>About this library</h1><p>A Torah library that works without internet. All the seforim are inside this folder. The page never contacts any address on the network and sends nothing. What it remembers (last place, letter size) stays on this computer.</p>
<ul><li>The holy Names are not written out in full anywhere in the library.</li><li>Most texts were typed or read in by others and contain mistakes. Do not rely on them for practical halakhah without checking a printed sefer and asking a rav.</li><li>The source and license of every sefer are on the page "Sources and licenses" and under every page of learning.</li><li>Everything is free, without advertising.</li></ul><h2>What needs internet and is not here</h2><ul><li>Audio shiurim, the chavrusa (learning partner) and the photos of the printed pages. They are only on the Torah World website.</li></ul>`
  }
};
