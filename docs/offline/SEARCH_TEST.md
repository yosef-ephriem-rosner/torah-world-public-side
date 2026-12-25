# Search test of the library without internet, 25 December 2026

Tests: `scripts/offline/test_search.js` (names and places), `test_words.js` (words, also against the site), `test_use.js` (speed, keyboard, back button). All with real texts, Chromium on Linux; the reader itself also in Firefox. The corrections are in `scripts/offline/reader/app.js`. **The zips handed out before 14:30 on 25 December do not have them: rebuild.**

## 1. A sefer or a place typed by name
| | basic | full |
|---|---|---|
| Before, first 60 questions, right answer among the first three | 23 | 22 |
| New list of 29 questions, not used for the first correction | 24 | 24 |
| Now, all 89, right answer in FIRST place | 89 | 89 |

The last line is not an independent measure: I corrected the search on these questions. New questions will find new gaps.
Works now: משנ"ב, שו"ע או"ח, רמב"ם הלכות שבת, ב"מ נט ב, ש"ך; with and without yud and vav (שלחן, תהלים, ארחות); Berachos / Berakhot, Kesubos, Mesilas Yesharim, Bereishis; שבת כא ע"ב, שבת כא:, פסחים י., Shabbos 21b, או"ח סימן קי, בראשית פרק א פסוק ג, Genesis 1:3 (opens at the pasuk). The answer comes in less than about 0.05 seconds.

## 2. Words with a known place, inside one sefer (basic)
Right place first: 24 of 26 real questions. The site's own search looks through ALL seforim, a harder question, so the two are not equal: it had the same place first 16 times and among its first ten 22 times.

| Words | Expected | Found | Rank | Time | Live site |
|---|---|---|---|---|---|
| מאימתי קורין את שמע | bavli-berakhot 2a | yes | 1 | 0.0 s | rank 1 of 10, 0.6 s |
| קורין מאימתי שמע | bavli-berakhot 2a | yes | 1 | 0.0 s | rank 1 of 10, 0.2 s |
| "מאימתי קורין את שמע" | bavli-berakhot 2a | yes | 1 | 0.0 s | rank 1 of 10, 0.4 s |
| שנים אוחזין בטלית | bavli-bava-metzia 2a | yes | 1 | 0.0 s | rank 1 of 10, 0.3 s |
| המפקיד אצל חבירו | bavli-bava-metzia 33b | yes | 1 | 0.0 s | rank 2 of 10, 0.2 s |
| לא בשמים היא | bavli-bava-metzia 59b | yes | 1 | 0.1 s | rank 5 of 10, 0.3 s |
| מאי חנוכה | bavli-shabbat 21b | yes | 1 | 0.1 s | rank - of 10, 0.6 s |
| דעלך סני לחברך | bavli-shabbat 31a | yes | 1 | 0.1 s | rank 3 of 10, 0.3 s |
| ארבעה אבות נזיקין | bavli-bava-kamma 2a | yes | 1 | 0.1 s | rank 1 of 10, 0.3 s |
| אור לארבעה עשר | bavli-pesachim 2a | yes | 1 | 0.0 s | rank 3 of 10, 0.5 s |
| בראשית ברא | tanakh-genesis 1 | yes | 1 | 0.0 s | rank 1 of 10, 0.4 s |
| בְּרֵאשִׁית בָּרָא | tanakh-genesis 1 | yes | 1 | 0.0 s | rank 1 of 10, 0.2 s |
| אלקים את השמים | tanakh-genesis 1 | yes | 1 | 0.0 s | rank 1 of 10, 0.5 s |
| שמע ישראל | tanakh-deuteronomy 6 | yes | 2 | 0.0 s | rank 1 of 10, 0.3 s |
| ואהבת לרעך כמוך | tanakh-leviticus 19 | yes | 1 | 0.0 s | rank 1 of 10, 0.3 s |
| כמוך לרעך | tanakh-leviticus 19 | yes | 1 | 0.0 s | rank 1 of 10, 0.3 s |
| צדק צדק תרדוף | tanakh-deuteronomy 16 | yes | 1 | 0.0 s | rank - of 10, 0.3 s |
| צדק צדק תרדף | tanakh-deuteronomy 16 | yes | 1 | 0.0 s | rank 1 of 10, 0.2 s |
| אשרי האיש | tanakh-psalms 1 | yes | 1 | 0.0 s | rank 1 of 10, 0.5 s |
| משה קבל תורה מסיני | mishnah-pirkei-avot 1 | yes | 1 | 0.0 s | rank 1 of 10, 0.4 s |
| אם אין אני לי מי לי | mishnah-pirkei-avot 1 | yes | 1 | 0.0 s | rank 1 of 10, 0.4 s |
| באמצע שואל מפני היראה | mishnah-berakhot 2 | yes | 1 | 0.0 s | rank 1 of 10, 0.2 s |
| יתגבר כארי | halakhah-shulchan-arukh-orach-chayim 1 | yes | 1 | 0.1 s | rank - of 10, 0.5 s |
| איזו היא תשובה | halakhah-mishneh-torah-repentance 2 | NO | - | 0.0 s | rank - of 10, 0.4 s |
| יסוד החסידות | musar-mesillat-yesharim 2.1 | yes | 1 | 0.0 s | rank 2 of 10, 0.4 s |
| והחי יתן אל לבו | tanakh-ecclesiastes 7 | yes | 1 | 0.0 s | rank 3 of 10, 0.4 s |
| קקקקק | tanakh-genesis nothing | yes | - | 0.1 s | rank - of 0, 0.1 s |
| ב | tanakh-genesis nothing | yes | - | - | rank - of 0, 0.0 s |

Not found: איזו היא תשובה, because the text writes אי זו in two words.

## 3. Use, full size
```
ok   memory at the start 6 (really held: 4) MB
ok   keyboard: name, Enter, page
ok   back button: the typed name is still there
ok   last place
     shelf Tanakh, time 1: 179 מקומות נמצאו · 10.7 שניות, memory 234 (really held: 14) MB
     shelf Tanakh, time 2: 179 מקומות נמצאו · 10.9 שניות, memory 215 (really held: 14) MB
     shelf Talmud, time 1: 64 מקומות נמצאו · 15.8 שניות, memory 311 (really held: 19) MB
     shelf Talmud, time 2: 64 מקומות נמצאו · 14.8 שניות, memory 344 (really held: 19) MB
     shelf Halakhah, time 1: 206 מקומות נמצאו · 24.6 שניות, memory 432 (really held: 25) MB
     shelf Halakhah, time 2: 206 מקומות נמצאו · 23.6 שניות, memory 376 (really held: 25) MB
ok   a result opens at the exact line, on the screen, with the words: #/read/halakhah-rif-eruvin/66/6
ok   back button: the results are still there
     part of a word | אשר | 352 מקומות נמצאו, מוצגים 300 · 0.0 שניות
     gershayim left out | רשי | 5459 מקומות נמצאו, מוצגים 300 · 1.1 שניות
     gershayim written | רש"י | 5459 מקומות נמצאו, מוצגים 300 · 1.1 שניות
     sign inside a word | שלו"ם | 11 מקומות נמצאו · 0.0 שניות
     prefix | וישלח יעקב מלאכים | 1 מקומות נמצאו · 0.0 שניות
     without the prefix | שלח יעקב מלאכים | 1 מקומות נמצאו · 0.0 שניות
     holy name as on the site | ד' אלקיך | 198 מקומות נמצאו · 0.0 שניות
     very long | xxxxxxxxxxxxxxxxxxxx | 0 מקומות נמצאו · 0.0 שניות
     signs | <b> | נא לכתוב לפחות שתי אותיות.
     only dots | ... | נא לכתוב לפחות שתי אותיות.
ok   phone width
ok   no errors
```
## 4. Corrected
* בראשית ברא and שמע ישראל were NOT found: a large first letter cut the word in two.
* Names, abbreviations, English spellings, pasuk and siman (part 1).
* Another spelling (תרדוף for תרדף) is tried when nothing is found, and the page says so.
* Quotes = exact words in this order; without quotes any order inside one line is found too.
* גרשיים may be left out (רשי finds רש"י).
* Back button: the typed name, the results and the place in the list come back.
* Enter pressed at once opened the wrong sefer.

## 5. Not simple; proposals
1. **Search over everything in full**: missing. Reading all the text would take about 1 to 1.5 minutes on this machine (estimate from the shelves above), longer on an old one. Measured: a word list per SEFER is 12 MB packed (482,000 word forms), but common words still leave 100 to 570 MB to read, so it does not help enough. Proposal: a word list per CHAPTER, split by first letter so that only the needed pieces are opened. Estimate, not measured: 100 to 200 MB more in the zip, 1 to 5 seconds a question, about half a day of building and testing.
2. The same list would speed up the shelves (now 10 to 25 seconds).
3. Results are in the order of the shelf, not by importance; only exact words come before scattered words.
4. Words that run over the end of a line (pasuk, segment) are not found together.
5. No search by meaning, by root, or from English words to Hebrew text; the site has the last one.
6. Not tested: Windows, Edge, an old computer, a memory stick (reading will be slower), search in the mefarshim of a whole shelf in full.
