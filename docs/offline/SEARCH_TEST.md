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
1. Search over everything: DONE, see part 6.
2. The search on one shelf: DONE with the same list. Full size, 11 questions each: Tanakh 2.1 s on average (slowest 4.2), Halakhah 1.9 s (slowest 4.2); before 10 to 25 s. Very common words alone are still read from the whole shelf. The times in part 3 are from before this change.
3. Results are in the order of the shelf, not by importance; only exact words come before scattered words.
4. Words that run over the end of a line (pasuk, segment) are not found together.
5. No search by meaning, by root, or from English words to Hebrew text; the site has the last one.
6. Not tested: Windows, Edge, an old computer, a memory stick (reading will be slower), search in the mefarshim of a whole shelf in full.

## 6. Search over everything (25 December, afternoon)
How: `scripts/offline/allindex.py` writes, for every word, the chapters in which it stands; one list for the texts, one for the mefarshim inside them. The reader opens only the pieces of the list and the chapters it needs, and checks every place in the text itself. `build.py` makes the lists by itself. Prefixes (also the Aramaic dalet), full or short spelling and gershayim do not matter.

| Measured in Chromium on this machine (4 cores, fast disk) | basic | full |
|---|---|---|
| Added to the zip | 22.6 MB | 94.2 MB (estimated from the packed lists; the full zip was not made again) |
| Added to the folder | 30 MB | 126 MB |
| First results on the screen | 0.3 to 0.7 s | 0.3 to 0.9 s |
| Until it stops, 22 questions | up to 4.4 s | average 1.9 s, slowest 4.6 s |
| With the mefarshim too (measured before the last change of the list) | not measured | average 1.8 s, slowest 4.4 s |
| Memory used while searching / really held afterwards | up to 270 MB / 6 MB | up to 800 MB / 12 MB |
| Time to make the lists | 70 s | 270 s |

It stops at about 100 places or after about 4 seconds, and says "the first places" with a button "search further". Order: main seforim first (Tanakh, Mishnah, Gemara, Rambam, Shulchan Arukh), inside them exact phrases before scattered words.

**Does it miss anything?** Compared in basic with reading every text, 21 questions: in 13 of them every place was found. In the others:
* Very common words (שם, הלכה alone): it asks for one more word. Where ALL the words are very common (לא בשמים היא, אם אין אני לי מי לי, על כן, שמע ישראל, אין עוד מלבדו) it finds them as a phrase, but not scattered in one line.
* Part of a word is not found (אצל does not find אצלך): 2 places of 153 in one question. The search inside one sefer does find these.
* One question (פתח ואמר) was not compared.
Not tested: a memory stick or an old computer, where reading is slower. The stop after about 4 seconds holds there too, with fewer results at once.

## 7. After Shabbat
* Rebuild with the newly filled and new seforim, and with the two newly decided forms of holy names (docs/GOALS.md): `names.py` does not know them yet, and `build.py` checks only what `names.py` knows.
* Test on Windows and from a real memory stick.
