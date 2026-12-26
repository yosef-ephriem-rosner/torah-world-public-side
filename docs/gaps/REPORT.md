# Gaps filled: report (2026-12-25)

Prepared in a local folder and checked. **Nothing is published**: the live catalog, main and the storage are untouched. Rebuild with `scripts/gaps/import_gaps.py` (commands at the top of the file); then, only with the owner's yes, `scripts/upload_pack.py <out>`.

Holy names left after the rewrite: **0** in 16,304 files.

## 1. Tur and its mefarshim
Cause of the gap: the first import took one version per book, while Sefaria keeps each part of the Tur as its own version.

| Book | Simanim before | Now | Added | Words now |
|---|---|---|---|---|
| halakhah-tur-orach-chayim | OC 227 | OC 697 | OC 470 | 177,677 |
| halakhah-tur-yoreh-de-ah | YD 403 | YD 403 | - | 158,079 |
| halakhah-tur-even-haezer | EH 178 | EH 178 | - | 105,706 |
| halakhah-tur-choshen-mishpat | CM 425 | CM 426 | CM 1 | 264,500 |
| halakhah-beit-yosef | OC 696 | OC 696, YD 402, EH 178, CM 425 | YD 402, EH 178, CM 425 | 3,287,445 |
| halakhah-bach | OC 681 | OC 681, YD 401, EH 178, CM 426 | YD 401, EH 178, CM 426 | 2,300,803 |
| halakhah-darkhei-moshe | YD 337 | OC 541, YD 337, EH 160, CM 342 | OC 541, EH 160, CM 342 | 312,708 |
| halakhah-drisha | CM 351 | OC 335, YD 361, EH 169, CM 351 | OC 335, YD 361, EH 169 | 1,149,083 |
| halakhah-prisha | CM 398 | OC 550, YD 396, EH 177, CM 398 | OC 550, YD 396, EH 177 | 1,257,505 |

OC = Orach Chayim, YD = Yoreh De'ah, EH = Even HaEzer, CM = Choshen Mishpat. 5,513 sections added in all, among them the Tur's introduction to Even HaEzer.
* Source of all added text: Sefaria export, print of Vilna 1923, license field "Public Domain" (read from each version file). Tur CM 56 comes from Warsaw 1861, also Public Domain.
* Section ids, labels and texts already on the site are kept; new ids are like `oc128`, `yd87`.
* The Tur OC now has two prints: 227 old simanim from Warsaw 1861, 470 new ones from Vilna 1923. Each page names its print.
* Tur OC 511 looks cut short in the Vilna file (324 letters, against about 1,000 in another text). The other text, "OnYourWay", was not used: its own site shows no license.
* Simanim that stay missing are missing in the source too (for example Bach OC: 16 simanim); Bach, Drisha, Prisha and Darkhei Moshe do not comment on every siman.
* To show the new parts beside the Tur, `public/companions.js` needs its `halakhah-tur-` line extended to all four parts and to Drisha and Prisha. Not changed here, because the main session is working in that file.

## 2. Missing titles

| Book | Sections | Words | Source and license |
|---|---|---|---|
| reference-sefer-hearukh | 348 | 424,644 | Sefaria export, Public Domain, https://www.nli.org.il/he/books/NNL_ALEPH990020213750205171/NLI |
| reference-machberet-menachem | 107 | 118,009 | Sefaria export, Public Domain, https://www.nli.org.il/he/books/NNL_ALEPH001092125 |
| reference-shem-hagedolim | 103 | 79,230 | Sefaria export, Public Domain, https://www.nli.org.il/he/books/NNL_ALEPH000411346/NLI |
| reference-devash-lefi | 41 | 68,847 | Sefaria export, Public Domain, http://beta.nli.org.il/he/books/NNL_ALEPH001156963/NLI |
| Korban Aharon | 0 | 0 | Hebrew Wikisource holds only its introductions (3 pages, dump of 1 December 2026): not prepared |

The dictionaries are cut into sections of 25 entries. The Sefer HeArukh edition (Lublin 1883) has German glosses in Hebrew letters.

**Held apart, needs a decision: Gur Aryeh**, 5 books, 588,908 words. Sefaria marks it Public Domain, but it was typed from the Machon Yerushalayim edition of 1989-1995. The Maharal's words are free; the edition may not be. The editor's notes are not included.

## 3. HaMeshiv books (machine-read): held apart, needs a decision

HaMeshiv's [terms](https://hameshiv.com/terms), read 2026-12-25, allow copying of texts it shows as public domain: "הטקסטים בספרייה («עיון») שמוצגים בנחלת הכלל או ברישיון חופשי ... אינם כפופים להגבלות שבתנאים אלה: מותר להעתיק, להפיץ ולהשתמש בהם לפי תנאי הרישיון שלהם". But its [credits page](https://hameshiv.com/library/credits) counts 317 machine-read books, of which 273 are marked public domain and 44 "לא צוין במקור" (license not stated), and says its CC BY-SA license does not cover its own machine-read books. The label of each book is shown only after login, so which books here are among the 44 is not known. `docs/sources/BEST_NEW.md` row 3 ("Public domain") is therefore not fully proven.

| Group | Books | Sections | Words | Words with odd signs |
|---|---|---|---|---|
| Levush, 4 parts | 4 | 1,276 | 1,118,940 | 0.3% |
| Meromei Sadeh on Mishnah | 12 | 176 | 33,019 | 0.1% |
| Teshuvot HaRashba 1-3 | 3 | 2,081 | 693,099 | 0.2% |
| Yam Shel Shlomo BK, Tosafot R. Peretz BK, Tosafot HaRosh Sukkah | 3 | 706 | 491,571 | 0.1% |
| Meromei Sadeh on Gemara | 31 | 1,738 | 781,883 | 0.0% |
| Mordechai | 22 | 237 | 494,485 | 1.0% |

* Further evidence, [README of the folder](https://github.com/Otzaria/otzaria-library/blob/main/hameshivToOtzaria/README.md), read 2026-12-25: "הטקסטים נמסרו לאוצריא בלי תנאים. הבקשה היחידה היא קרדיט מפורש." Credit is written into every book. HaMeshiv's own repository could not be opened (it asks for a login).
* 196 simanim of the Levush came from Hebrew Wikisource and are marked CC BY-SA.
* Open point: the text was given to Otzaria; Otzaria's own additions are for personal use only. In the Mordechai and in Levush HaButz VeHaArgaman, Otzaria placed the chapter and siman headings.
* **Quality:** Meromei Sadeh, Levush, Rashba, Yam Shel Shlomo and the two Tosafot read well on the pages seen. The Mordechai is rough: some lines hold broken words and stray footnote letters. The odd-sign count does not catch wrong letters that still look like words.
* Overlap: the site already has part of the Levush (`halakhah-levush-malchut`) and Rashba responsa (`responsa-rashba-responsa`) from Wikisource, and one responsum in `responsa-teshuvot-harashba-part-i`.
* Left out: the three volumes of R. Shimon Shkop (posthumous editions).
* About ten books have two sections with the same heading, as in the source files.

## Where it stands
| Ready, only the owner's yes is missing | Held for a decision |
|---|---|
| Published on 25 December by the main session: 9 Tur books, 4 reference books. The 35 books of the second round, below, are live too | 75 HaMeshiv books (6,214 sections), 5 Gur Aryeh books (186 sections) |

## Checks done
Files match the catalog lists; old ids, labels and order unchanged; 18 live sections of the Tur books compared with the prepared copy, all equal; one page per Tur mefaresh and one per other group read, not whole books.

# Second round, 2026-12-25: 35 more books, live since 25 December (published by the main session; the owner said yes)
Holy names left: 0. No title or id is already in the live catalog (1,660 books). Same script; the Wikisource part needs the monthly dump.

| Group | Books | Sections | Words | License |
|---|---|---|---|---|
| Hebrew Wikisource | 12 | 268 | 796,330 | CC BY-SA 4.0 |
| Mefarshim of the Rambam, Torat Emet | 16 | 202 | 218,892 | CC BY-NC-SA 2.5 (site must stay without income) |
| Reference works, Sefaria | 7 | 250 | 392,967 | Public Domain |

* **Wikisource:** midrash-mishlei-buber, jewishthought-derashot-haran, kabbalah-avodat-hakodesh-ibn-gabbai, bavli-meiri-beit-habechirah-berakhot, bavli-meiri-beit-habechirah-eruvin, bavli-meiri-beit-habechirah-shevuot, bavli-meiri-beit-habechirah-makkot, mishnah-meiri-beit-habechirah-avot, mishnah-meiri-beit-habechirah-mikvaot, mishnah-meiri-beit-habechirah-shekalim, mishnah-meiri-beit-habechirah-challah, mishnah-meiri-beit-habechirah-middot. One page of ten of these was read. The Wikisource pages of the Meiri do not say which print they were typed from, and some were machine-read first. No prepared chapter carries Wikisource's "to be completed" mark; the unfinished tractates (Shabbat, Ketubot, Avodah Zarah and others) were left out. Midrash Mishlei has no perek 3 and 18 there. Avodat HaKodesh is Kabbalah.
* **Rambam:** hasagot-hara-avad / agents-and-partners, hasagot-hara-avad / divorce, hasagot-hara-avad / neighbors, hasagot-hara-avad / ownerless-property-and-gifts, hasagot-hara-avad / sales, hasagot-hara-avad / slaves, kessef-mishneh / sabbath, lechem-mishneh / divorce, lechem-mishneh / levirate-marriage-and-release, maggid-mishneh / divorce, maggid-mishneh / levirate-marriage-and-release, maggid-mishneh / neighbors, maggid-mishneh / ownerless-property-and-gifts, maggid-mishneh / sales, peirush / foundations-of-the-torah, peirush / repentance. Sefaria names Torat Emet as the source of these but leaves the license "unknown". [Torat Emet's page](https://www.toratemetfreeware.com/contents/copyrights2.html), read 2026-12-25: "כל שאר הספרים במאגר - אפילו אם לא כתוב למעלה ... הזכויות עליהם שמורות בכפוף לתנאי רשיון CC BY-NC-SA 2.5 לשימוש לא מסחרי", and "אין צורך לבקש רשות מאיתנו". Condition: the license notice at the head of every book (it is in each manifest note, and must be shown on the page). `attach/*.json` ties every comment to its perek and halakhah, so that they can stand beside the Rambam.
* **Reference:** reference-hafla-ah-shebaarakhin, reference-midbar-kedemot, reference-ayin-zokher, reference-sefat-yeter, reference-hagahot-menachem-tzion, reference-hagahot-she-erit-tzion, reference-kuntres-peleitat-sefarim.

**Checklist corrections.** `docs/checklist/missing.json` says "no source found" for many works that Sefaria does hold, with the license field "unknown": Noam Yerushalmi, Tziyun LeNefesh Chayah, Arukh LaNer (2 tractates), Chomat Anakh, Paaneach Raza, Nachalat Avot, Eliyahu Rabbah and others. They stay out until a license is shown. All 11,764 versions were read: of 6,220 Hebrew titles, only 13 with an open license were missing on the site (8 reference works, one of them only 180 words, and the 5 Gur Aryeh books).

**HaMeshiv.** Its public pages show the license of each book, but its own machine-read books are not in the public sitemap, and its robots file closes the lookup address. So the 44 cannot be named without a login; the 75 books stay held. Its Sefer HaMeorot, Sefer HaHashlamah and Sefer HaMikhtam are "by permission of the rights holder" (Rav Blau): not free to copy.


# Round 3 (2026-12-25): works without a stated license, and more from Wikisource

Prepared only; nothing was uploaded. Rebuild (about 4 minutes in all, no storage needed):

```
python3 scripts/gaps/import_gaps.py unknown --set new     --out r3/new
python3 scripts/gaps/import_gaps.py unknown --set overlap --out r3/overlap
python3 scripts/gaps/import_gaps.py unknown --set hold    --out r3/hold      # only after a decision
python3 scripts/gaps/import_gaps.py wikisource2 --out r3/ws --src hewikisource-latest-pages-articles.xml.bz2
```

**Ground for use:** Sefaria marks these versions "unknown". Its support answered the owner in writing on 16 December 2026 that they may be treated as CC-BY-NC. This is Sefaria's word, not a license from whoever typed a text; if a rights holder objects, the book must come down. Every book carries this note in its manifest. The full list, with author, year of death, print and source: `unknown_license.json`.

**Tests:** holy names left 0 in all sections; no id or Hebrew title is a double of a live book (except where the table "typed text" says so); all 300 books hold the same number of Hebrew letters as their source, within 0.4% (73,552,377 against 73,552,062); one passage of each new work read. Whole books were not read.

**Section ids** are those of the base sefer where there is one (daf `49b`, perek `3`, Yerushalmi `1.5`), and `at` holds the verse, line or se'if of each comment, so these mefarshim can also be shown on the page itself.

## 1. New on the site

| Work | Books | Sections | Words | Print | Author died |
|---|---|---|---|---|---|
| Pardes Yosef | 1 | 196 | 784,707 | Piotrkow, 1930 | 1942 |
| Seder HaDorot | 1 | 1,460 | 549,413 | Warsaw, 1878-1882 | 1746 |
| Sheilat Yaavetz | 1 | 380 | 423,106 | Sheilat Yaavetz, Altona, 1738-1759 | 1776 |
| Od Yosef Chai | 2 | 337 | 416,289 | Jerusalem, 1910 | 1909 |
| Eretz Chemdah | 1 | 528 | 404,039 | Vilna, 1913 | 1879 |
| Chanah Ariel | 1 | 132 | 377,304 | Berdychiv, 1912 | 1857 |
| Teshuvot Maharsham Volume III | 1 | 380 | 341,428 | Satmar, 1910 | 1911 |
| Teshuvot Maharsham Volume II | 1 | 278 | 292,009 | Piotrkow, 1904 | 1911 |
| Teshuvot Maharsham Volume I | 1 | 231 | 274,366 | Warsaw, 1902 | 1911 |
| Horeb | 1 | 719 | 228,965 | Vilna, 1895 | 1888 |
| Menot HaLevi | 1 | 47 | 210,441 | Lemberg, 1911 | 1584 |
| Teshuvot Meshiv Davar | 1 | 160 | 208,052 | Warsaw, 1894 | 1893 |
| Ta'amei HaMinhagim | 1 | 1,118 | 199,845 | Lemberg, 1928 | 1921 |
| Chakham Tzvi | 1 | 171 | 179,415 | Debrecen, 1942 | 1718 |
| Sidduro Shel Shabbat | 1 | 48 | 178,659 | Warsaw, 1872 | 1817 |
| Ahavat David | 1 | 39 | 170,268 | Ahavat David, Livorno 1799 | 1806 |
| Chiddushei HaRadal | 10 | 487 | 167,951 | Midrash Rabbah, Vilna, 1878 | 1855 |
| Haggahot Ya'avetz | 46 | 2,508 | 120,003 | Vilna Edition | 1776 |
| Derekh Pikudekha | 1 | 65 | 118,643 | Lemberg, 1914 | 1841 |
| Pirkei Moshe | 1 | 21 | 101,121 | Thessalonikē, 1563 | 1580 |
| HaAgur | 1 | 175 | 100,324 | Piotrkow, 1884 | 1493 |
| Rabbeinu Chananel | 1 | 295 | 98,660 | Vilna Edition | 1055 |
| Paaneach Raza | 1 | 55 | 94,938 | Paaneach Raza, Warsaw 1932 | 1300 |
| Shemirat HaLashon | 1 | 86 | 83,376 | Shemirat HaLashon -- Torat Emet 370 | 1933 |
| Ritva | 1 | 120 | 76,847 | Vilna, 1884 | 1330 |
| Sefer Charedim | 1 | 53 | 73,320 | Bardejov, 1925 | 1600 |
| Kol Yaakov | 1 | 29 | 71,861 | Jerusalem, 1910 | 1939 |
| Matteh Dan | 1 | 101 | 69,503 | Warsaw, 1865 | 1728 |
| Beit Yisrael (Ruzhin) | 1 | 118 | 63,976 | Piotrków, 1913 | 1850 |
| Tikvat Enosh | 1 | 43 | 60,664 | Berlin, 1868 | 1300 |
| Kinaat Sofrim | 1 | 33 | 58,352 | Sefer HaMitzvot, Warsaw 1883 | 1704 |
| Imrei Da'at | 1 | 32 | 50,402 | Vienna, 1871 | 1300 |
| Shomer Emunim | 1 | 20 | 49,254 | Vilna, 1875 | 1730 |
| Piskei Recanati | 1 | 589 | 48,920 | Piotrków, 1894 | 1310 |
| Ateret Zekeinim | 1 | 29 | 40,401 | Ateret Zekenim, Amsterdam, 1739 | 1508 |
| Meshiv Tzedek | 1 | 104 | 39,218 | Piotrkow, 1921 | 1900 |
| Sefer HaChaim | 1 | 44 | 38,307 | Berehove, 1921 | 1588 |
| Irin Kadishin | 1 | 56 | 38,172 | Warsaw, 1889 | 1850 |
| Cheshbon HaNefesh | 1 | 226 | 37,745 | Warsaw, 1894 | 1826 |
| Pilpula Charifta | 1 | 11 | 30,964 | Vilna. Romm, 1880 | 1654 |
| Irin Kadishin Tlita'a | 1 | 62 | 25,859 | Mielec, 1914 | 1850 |
| Hilkhot HaRamban | 1 | 114 | 24,614 | Vilna, 1884 | 1270 |
| Davar BeItto | 1 | 22 | 22,789 | Warsaw, 1895 | 1933 |
| Meshiv HaTa'anah | 1 | 5 | 21,758 | Warsaw, 1929 | 1900 |
| Alon Bakhut | 1 | 5 | 18,270 | Warsaw, 1871 | 1764 |
| Imrei Shefer | 1 | 22 | 17,704 | Lʹviv, 1884 | 1827 |
| Irin Kadishin Tinyana | 1 | 35 | 16,394 | Bardejov, 1907 | 1850 |
| Kuntres Chovat HaShemirah | 1 | 12 | 13,673 | Poltava, 1918 | 1933 |
| Ra'avad | 2 | 5 | 13,596 | Vilna, 1897 | 1198 |
| Chidushei Agadot | 1 | 29 | 13,337 | Vilna Edition - new | 1631 |
| Hilkhot Niddah of the Ramban | 1 | 10 | 8,437 | Ba'alei HaNefesh, Vilna, 1911 | 1270 |
| Kuntres Sefat Tamim | 1 | 7 | 8,150 | Warsaw, 1890 | 1933 |
| Rav Nissim Gaon | 1 | 78 | 6,651 | Wien, 1847 | 1062 |
| Sefer HaYirah | 1 | 2 | 6,140 | Sefer HaYirah, Vilna 1886 | 1263 |
| Ma'amar Tzipita LeYeshuah | 1 | 3 | 4,709 | Tzipita L'Yeshuah -- Torat Emet | 1933 |
| Ahavat Yisrael | 1 | 5 | 2,925 | Piotrkow, 1928 | 1933 |
| Megillat Eifah | 1 | 1 | 2,316 | Shevet Yehudah, Hanover, 1855 | 1662 |
| **Total** | **113** | **11,941** | **7,198,550** | | |

Shemirat HaLashon and Ma'amar Tzipita LeYeshuah are Torat Emet texts: CC BY-NC-SA, with its notice. Haggahot Ya'avetz are short by nature: he does not comment on every daf.

From Hebrew Wikisource (CC BY-SA 4.0): דעת תבונות (195 sections, 41,035 words); תיקון מידות הנפש (6 sections, 11,476 words). The Wikisource pages of Tikkun Middot HaNefesh carry the mark "in progress"; all five parts are there.

## 2. Typed text of works the site holds only by printed page (Dicta)

These are the same works as live books, but typed and divided by daf, perek or parasha. Publish them beside or in place of the page versions.

| Work | Books | Sections | Words | Print | Author died |
|---|---|---|---|---|---|
| Noam Yerushalmi | 39 | 829 | 990,045 | Vilna, 1869 | 1873 |
| Yam shel Shelomoh | 5 | 166 | 818,196 | Shtettin, 1861 | 1573 |
| Keli Chemdah on Torah | 1 | 396 | 765,911 | Piotrkow, 1906-1939 | 1928 |
| Tziyyun LeNefesh Chayyah | 10 | 352 | 602,181 | Prague, 1791 | 1793 |
| Dor Revi'i | 1 | 287 | 429,025 | Cluj-Napoca, 1921 | 1924 |
| Arukh LaNer | 2 | 264 | 249,097 | Warsaw, 1873 | 1871 |
| Minchat Ani on Torah | 1 | 61 | 215,081 | Altona, 1873 | 1871 |
| Marot HaTzoveot | 6 | 123 | 201,230 | Warsaw, 1862 | 1593 |
| Tiferet Yehonatan on Torah | 1 | 97 | 190,039 | Warsaw, 1873 | 1764 |
| Tosafot HaRosh | 1 | 114 | 54,016 | Warsaw, 1863 | 1327 |
| Eliyahu Rabbah | 12 | 123 | 52,717 | Vilna, 1901 | 1797 |
| **Total** | **79** | **2,812** | **4,567,538** | | |

## 3. Held, needs a decision

| Work | Books | Sections | Words | Print | Author died |
|---|---|---|---|---|---|
| Meiri | 28 | 3,991 | 3,165,122 | Meiri on Shas | 1316 |
| Abarbanel | 21 | 422 | 1,222,732 | Abarbanel, Tel Aviv 1960 | 1508 |
| Shita Mekubetzet | 1 | 285 | 1,051,575 | Shita Mekubetzet on Ketubot | 1592 |
| Yad Ramah | 1 | 352 | 558,643 | Yad Ramah on Bava Batra | 1244 |
| Radak | 21 | 379 | 486,702 | Radak on Nach | 1235 |
| Chomat Anakh | 34 | 703 | 257,884 | Chomat Anakh, Jerusalem 1965 | 1806 |
| Chomat Anakh on Torah | 1 | 166 | 74,411 | Chomat Anakh, Jerusalem 1965 | 1806 |
| Petach Einayim | 1 | 2 | 2,887 | Petach Einayim, Jerusalem 1959 | 1806 |
| **Total** | **108** | **6,300** | **6,819,956** | | |

Reason for each is in `unknown_license.json`: a print of 1959-1965, or no source named for the typed text. The words of these authors are free; whether the editions are is not known.

## 4. Left out

| What | Why |
|---|---|
| Friedberg edition (Kessef Mishneh, Lechem Mishneh, Hasagot HaRa'avad and others, 50 titles) | their own edition; permission was asked, no answer yet |
| Malbim (2), Da'at Tevunot (Sefaria copy) | from "On Your Way", whose site shows no license |
| Sirilio (12), Torat HaAdam, Bereshit Rabbati, Teshuvot Rashi, Pe'er HaDor, Sha'arei Torat Bavel (71), Mishnat Eretz Yisrael (36), Benayahu (12), Hoffmann, Hartman, Steinsaltz, Kehot | edited or modern editions, or living authors |
| Sulam, Zohar in the Sulam edition and Baal HaSulam's introductions | he died in 1954, but the print is of 1945 and may still be protected in the United States |
| Ma'amar Zohar HaRakia | the author died after 1955 |
| Abulafia and other Kabbalah texts from grimoar.cz (8), Breslov texts of rabenubook and breslovbooks (5) | terms of those sites not known |
| Teshuvot HaRashbash, Mahari Bruna, Mahari Weil, Orot HaTeshuvah, Tze'enah Ure'enah | Sefaria holds only a small part |
| Machzorim and siddurim (about 15), Immanuel of Rome, Cassuto, Leibowitz and academic works | source not named, or the content needs the owner's word first |

## 5. Wikisource against missing.json

All 349 works of missing.json that are not marked "have" were compared by title with the 284,702 pages of the dump of 1 December 2026. Complete and usable: the two above. Not used:

* Likutei Tefilot: complete, but the page says it was copied from breslev.eip.co.il; terms not known.
* Gur Aryeh: complete, but the page checked has 93% of its wording in common with the Machon Yerushalayim text held since round 1.
* Sefer HaTemunah: copied from grimoar.cz.
* Only in part there: Sefer Yuchasin, Toldot Adam VeChavah, Torat HaAdam, Sefer HaManhig, Eliyahu Zuta, Birkei Yosef on Orach Chayim, Torah Lishmah, Rosh Amanah, HaEmunah VeHaBitachon, Shaagat Aryeh, Avnei Nezer, Turei Even, Keren Orah, Josippon, Yalkut HaMakhiri, Sefer HaShorashim, Olat Reiyah, Derech HaChaim, Rabbeinu Yonah on Mishlei.
* Radak's Mikhlol: long, but built from color and layout marks; needs its own reader.
* Baraita DeMelechet HaMishkan is already live (missing.json still lists it as missing).

# Round 4 (2026-12-25): Pninim, more of Wikisource, more of Dicta

Prepared only; nothing was uploaded. Rebuild:

```
git clone --depth 1 https://gitlab.com/pninim.org/pninim.git
python3 scripts/pninim/import_pninim.py --src pninim --out r4/pn-new                  # 54 new books
python3 scripts/pninim/import_pninim.py --src pninim --out r4/pn-overlap --set overlap  # Zecher Yehosef, typed (live only by Dicta page)
python3 scripts/pninim/import_pninim.py --src pninim --out r4/pn-hold --set hold        # Megilat Sefer: needs a decision
python3 scripts/gaps/import_gaps.py wikisource3 --out r4/ws --src hewikisource-latest-pages-articles.xml.bz2
python3 scripts/dicta/import_dicta.py --out r4/dicta --threads 6 --categories "Jewish Thought and Ethics|Derashot (Homilies)|General Topics|Rabbinic Literature"
python3 scripts/dicta/import_dicta.py --out r4/dicta-halakha --categories "Halakha and Minhaggim|Chassidut|Kabbala"
python3 scripts/dicta/import_dicta.py --out r4/dicta-responsa --categories "Responsa"
```

## 1. Pninim (https://pninim.org): proofread text, GNU Free Documentation License 1.3

The license is stated in the library's README and LICENSE and in the index of every book used. It allows public use, also on a site, on conditions: the notice, the two cover texts, the sections "Pninim project" and "dedications" word for word, a statement of changes and a copy of the license. All but the last stand in the last section (`pninim`) of every book; the copy of the license is `public/licenses/gfdl-1.3.txt`. **The books must not go live without that file and that section.**

| Work | Books | Sections | Words |
|---|---|---|---|
| Kli Yakar (Laniado) | 6 | 309 | 1,367,835 |
| Yad David | 12 | 1,521 | 573,578 |
| Tzeidah LaDerech on Rashi | 1 | 208 | 476,947 |
| Siddur Otzar HaTefilot | 1 | 180 | 468,573 |
| Birkei Yosef on Shulchan Arukh, Orach Chayim | 1 | 538 | 422,279 |
| Midrash Talpiyot | 1 | 580 | 410,834 |
| Teshuvot Meshivat Nefesh | 1 | 117 | 320,492 |
| Migdal Oz | 1 | 94 | 282,206 |
| Teshuvot Maharatz Chajes | 1 | 120 | 254,338 |
| Tzon Kodashim | 6 | 751 | 250,212 |
| Artzot HaChaim on Shulchan Arukh, Orach Chayim | 1 | 125 | 241,349 |
| Birkat HaZevach | 7 | 704 | 212,141 |
| Birkei Yosef on Shulchan Arukh, Yoreh De'ah | 1 | 209 | 209,466 |
| Chok Natan | 2 | 370 | 168,900 |
| Ateret Tzvi | 1 | 60 | 126,771 |
| Ezrah LeHavin on Ibn Ezra | 1 | 118 | 121,411 |
| Tzafnat Pa'neach on Ibn Ezra | 1 | 63 | 112,117 |
| Torat Nevi'im | 1 | 34 | 110,517 |
| Chidushei HaRashba (Asifat Zekenim) | 1 | 133 | 105,826 |
| Panim Meirot | 1 | 222 | 100,674 |
| Kli Paz | 1 | 16 | 75,517 |
| Darkhei Hora'ah | 1 | 29 | 59,511 |
| Artzot HaShalom | 1 | 15 | 47,391 |
| Mayim Kedoshim | 2 | 147 | 38,003 |
| Aleh LiTrufah on Mishneh Torah, Human Dispositions 4 | 1 | 14 | 8,568 |
| **Total** | **54** | **6,677** | **6,565,456** |

* Tests: holy names left 0; letters compared with the source files: equal within 0.6% for all but three groups. Those three: Ezrah LeHavin (+1.2%) and Migdal Oz (+25%), where my count holds long headings that the first count of the source leaves out (Migdal Oz with headings: 1,150,551 in the source, 1,150,542 here); Zecher Yehosef (-4.3%), where the introductions are not included. One passage of each book read.
* Section ids are the daf, perek or siman of the base sefer; `at` = verse or se'if.
* The introductions of Yad David are not included. Pictures and drawings are left out. Siddur Otzar HaTefilot is marked "not yet completed" by Pninim itself.
* Held: Megilat Sefer, the memoir printed in the name of R. Yaakov Emden (27 sections): its text is disputed and it speaks sharply of people.
* **Credit for books already live:** Haggahot Ya'avetz (46 books) and Sheilat Yaavetz hold the same typing as Pninim: 98.6% and 99.7% of the abbreviation marks have the same of two possible signs, where chance would give 71% and 93%. Cheshbon HaNefesh and Imrei Da'at look the same way (100%, on fewer places). For Tikvat Enosh, Ateret Zekeinim, Eretz Chemdah, Horeb and Matteh Dan this test proves nothing either way, but Pninim has all five. Pninim's license is firmer than the "unknown" of Sefaria: replace the text, or at least credit Pninim.

## 2. Hebrew Wikisource, complete works (CC BY-SA 4.0)

| Work | Sections | Words | Pages missing there |
|---|---|---|---|
| Yad Ramah on Bava Batra | 352 | 558,937 | 0 |
| Ibn Nachmias on Proverbs | 7 | 17,197 | 0 |
| Kava DeKushaita | 102 | 19,402 | 0 |
| Toldot Yosef on the Megillot | 60 | 233,937 | 0 |
| UVacharta BaChaim on Rashi | 58 | 73,377 | 0 |
| Tochachat Chaim | 72 | 265,552 | 12 |
| Kaf HaChaim (Palagi) | 43 | 136,410 | 0 |
| Moed LeKol Chai | 41 | 134,266 | 0 |
| Teshuvot Chaim BeYad | 143 | 252,380 | 0 |
| Saba Eliyahu | 120 | 173,615 | 1 |
| Keter Rosh (Orchot Chaim) | 2 | 6,608 | 0 |
| Mishmeret HaKodesh | 21 | 69,548 | 0 |
| Beit Moed | 31 | 89,640 | 3 |
| Emunat Chachamim | 38 | 80,228 | 0 |
| Shushan Sodot | 18 | 102,184 | 0 |

Tochachat Chaim lacks 12 pages (among them the parshiyot Shemot, Vaera, Bo, Beshalach and Yitro). Yad Ramah on Bava Batra takes the place of the Sefaria copy that was held in round 3 because its source was not named.

## 3. Dicta (CC BY-SA 4.0): the categories left out until now

Machine-read text with errors, one section a page, as in the 391 volumes already live. Rule as before: printed by 1929. Volumes whose work is on the site as typed text are skipped (`dicta_skip.json`). The years of death of the authors were not checked one by one.

| Set | Books | Pages | Words | Failed |
|---|---|---|---|---|
| Mussar, thought, derashot, various | 52 | 7,854 | 5,345,848 | 0 |
| Halakhah, Chasidut, Kabbalah | 163 | 23,968 | 21,064,393 | 0 |
| Responsa | 345 | 61,650 | 66,402,013 | 1 |


These cover many works of missing.json, among them Torat HaAdam (Ramban), Sefer HaIttur, Yad Malachi, Sdei Chemed, Mateh Moshe, Teshuvot HaMabit, Beit Ephraim, Nachal Yitzchak, Oneg Yom Tov and Yitav Lev.

## 4. Looked for and not found

* No typed text with a free license: Chochmah UMussar (Kelm), Madreigat HaAdam, Sefer HaMusar (Kalatz), Musar HaSekhel, Sefer HaMiddot (other than Breslov, live).
* This generation's mashgichim: three web searches found free listening, but no permission to copy. This needs letters to the people themselves.
* Maharam of Lublin: the file at Dicta is empty.
* Otzaria's own files: its license now forbids public use without written permission; it says that a non-profit gets permission gladly on request. "Yam HaChochmah": copying to free Torah libraries is allowed, but only of ALL its books, among them works still protected.

# Round 5 (2026-12-25): sofer-texts (https://github.com/soferbooks/sofer-texts, CC BY-SA 4.0)

License read in its README and LICENSE on 25 December 2026: "All except `daat-corrected` (public domain) are released under CC BY-SA 4.0". The library names the print and source of every base text, and says that the vowels began with Dicta's tool, used with permission. Prepared only; rebuild with `scripts/sofer/import_sofer.py` (commands at its top).

| Set | Books | What |
|---|---|---|
| new | 13 | Birkon, nusach Edot HaMizrach (30 parts); Aderet Eliyahu (Gra) on 12 seforim of Nach by perek and pasuk. The Gra's work is live only by printed page (`tanakh-dicta-aderet-eliyahu-neviim-ketuvim`); this one can stand beside the pasuk |
| better | 8 | Corrected text, with vowels, abbreviations written out and sources in round brackets, for Moreh BeEtzba, Tziporen Shamir, Kesher Gudal, Kaf Achat, Yosef BeSeder, Sansan LeYair (Chida), Sefer HaHiggayon (Ramchal) and Nefesh HaChaim. Same book ids, section ids and labels. Every section was compared with the live one; the paragraphs are the same in number except Moreh BeEtzba 206 (1 became 2) |

The better set REPLACES live text: keep the old files first.

Not taken: the English (made with AI; the owner left such versions out), Pinot HaMerkavah and Moreh Nevuchim (base text from On Your Way, terms not known), Tanach and Targumim (the site has them). Worth a later look: Shemot Rabbah, Ibn Ezra and Rashbam from Daat with typing errors corrected (public domain); Yerushalmi Shekalim with vowels after the Vilna Shas; the lines of the Vilna daf for all 37 masechtos; the labels of question and answer in the Gemara (made by computer).

## Correction to the tests of rounds 1 to 4: "holy names left 0"

That count comes from `scripts/divine_name/names.py`. By design it changes the short name and the name with shin only where the text has vowels, because without vowels the letters can be ordinary words. So "0 left" means "0 of the kind the tool looks for". Counted on 25 December 2026 in the files of rounds 3 and 4: the letters of the name with shin stand 6,360 times without being changed; in 627 of these places they come right after "Kel" or "the name", so there they are surely the Name. The short name without vowels was not counted. In round 5 the 37 places were read one by one, and `scripts/sofer/import_sofer.py` changes those that are the Name.

# Round 6 (2026-12-25): Kaufmann Mishnah and Or HaYashar

Prepared only, for publishing after Shabbat. Rebuild (about 1 minute):

```
python3 scripts/gaps/import_kaufmann.py --out r6/kaufmann
python3 scripts/dicta/import_dicta.py --out r6/hayashar --max-year 1949 --only ohrhayashartahorot,ohrhayasharzeraim,ohrhayasharyerushalmi
```

| Set | Books | Sections | Check |
|---|---|---|---|
| Mishnah after the Kaufmann manuscript, Rabbi Dan Be'eri | 63 (all masechtot) | 525 perakim, 4,192 mishnayot | number of mishnayot equal to the live Mishnah in all 524 perakim that both have; Bikkurim 4 is only here |
| Or HaYashar (R. Shmuel Yitzchak Hillman) on Tohorot, Zeraim and Yerushalmi | 3 | 484 pages, 198,027 words | machine-read, page by page, with the line "may contain errors" |

* **Kaufmann, license**, read 25 December 2026: file page on Wikimedia Commons (Mishna_corrected_Kaufman_00_WHOLE.pdf): "אני מרשה לכל אחד להשתמש בפרי עמלי ולהפיצו ללא שום סייג, וגם ללא ציון שמי", and CC BY-SA 3.0; the archive.org item has the same license. The typed text is Sefaria's version of that file (there "PD" for 61 masechtot, "unknown" for 2). It is marked CC-BY-SA here.
* **Hillman** died on 1 June 1953 (English Wikipedia, seen through a web search; its page could not be opened from here). The prints are of 1944-1948: free in Israel since 2024, but such prints may still be protected in the United States. That is why the Dicta importer held them until now; the main session asked for these three.
* Neither is live already. Only Or HaYashar on Bekhorot is.

# Round 7 (2026-12-26, Motzei Shabbat): vowelled Tosefta, open scans, new searches

## 1. Ready: the vowelled Tosefta of Rabbi Dan Be'eri, 16 masechtot

`python3 scripts/gaps/import_tosefta_beeri.py --out r7/tosefta --src hewikisource-latest-pages-articles.xml.bz2`

| Masechet | Perakim | Words |
|---|---|---|
| תוספתא ביצה | 4 | 3,466 |
| תוספתא ברכות | 6 | 6,861 |
| תוספתא דמאי | 8 | 7,025 |
| תוספתא הוריות | 2 | 1,379 |
| תוספתא חגיגה | 3 | 2,933 |
| תוספתא חולין | 10 | 6,146 |
| תוספתא ידים | 2 | 1,730 |
| תוספתא יומא | 4 | 5,086 |
| תוספתא כלאים | 5 | 3,303 |
| תוספתא מגילה | 3 | 3,022 |
| תוספתא מכות | 5 | 3,370 |
| תוספתא סוכה | 4 | 3,275 |
| תוספתא פאה | 4 | 3,232 |
| תוספתא פסחים | 10 | 8,356 |
| תוספתא ראש השנה | 2 | 2,310 |
| תוספתא שביעית | 8 | 5,609 |
| **Total** | **80** | **67,103** |

* Source: Hebrew Wikisource, "תוספתא (בארי)", which says that the text rests on files of Rabbi Dan Be'eri. License CC BY-SA 4.0. Wikisource has only these 16 masechtot with text.
* Why it helps: the Tosefta seen on the site has no vowels (Berakhot and Chullin looked at). This one has vowels, line by line, with short notes on hard words in ‹ ›.
* Tests: 0 holy names left (names.py of 26 December); the number of perakim equals the live Tosefta in all but Makkot, where Be'eri divides into 5 perakim and the live text into 4. So **Makkot must not be tied to the live Makkot perek by perek**. Every perek of the other masechtot compared with the live text: the same passage, about 74% to 89% of the letter groups alike (another manuscript text and fuller spelling). Passages read from each masechet.

## 2. Free scans of works that are still missing (page photos without any reading)

From the index openseforim/defus (41,506 editions): 227 works of the checklist still look missing by title; 54 of them have an edition there, but most only at HathiTrust, which blocks automatic reading, or the National Library. Openly readable at the holding library:

| Work | Hebrew | Print | Item | Pages |
|---|---|---|---|---|
| Kitzur Piskei HaRosh | קיצור פסקי הרא״ש | 1515 | https://www.digitale-sammlungen.de/en/details/bsb10140164 | 232 |
| Toldot Adam VeChavah (Rabbeinu Yerucham) | תולדות אדם וחוה | 1553 | https://www.digitale-sammlungen.de/en/details/bsb10140201 | 476 |
| Yefeh Mareh on the Yerushalmi | יפה מראה | Berlin 1725 | https://www.digitale-sammlungen.de/en/details/bsb10209925 | 430 |
| Vikuach HaRamban | ויכוח הרמב״ן | 1860 | https://www.digitale-sammlungen.de/en/details/bsb10240030 | 26 |
| Ginnat Egoz | גינת אגוז | 1615 | https://www.digitale-sammlungen.de/en/details/bsb10140253 | 150 |
| Maarekhet HaElokut | מערכת האלקות | 1558 | https://www.digitale-sammlungen.de/en/details/bsb10151180 | 416 |
| Emek HaMelekh | עמק המלך | 1648 | https://www.digitale-sammlungen.de/en/details/bsb10209909 | 354 |
| Seder Rav Amram Gaon, part 1 | סדר רב עמרם גאון | 1865 | https://www.digitale-sammlungen.de/en/details/bsb10239652 | 110 |
| Masoret HaMasoret | מסורת המסורת | 1538 | https://www.digitale-sammlungen.de/en/details/bsb00038123 | 87 |
| Pachad Yitzchak (Lampronti), one volume (5-6) | פחד יצחק | 1864 | https://archive.org/details/seferpaadyitsayi561lamp | 652 |

* Rights as the library states them: bsb00038123 Public Domain Mark; the other Bavarian items "No Copyright, Non-Commercial Use Only" (rightsstatements.org NoC-NC 1.0): fits this site, credit "Bayerische Staatsbibliothek". The archive.org item states no license; printed 1864.
* Not taken: Chemdat Yamim (disputed), Mevo HaYerushalmi (Frankel: left out by rule).
* The 31 works with a sure archive.org scan stand in docs/checklist/REPORT.md.

## 3. Searches of this round

* Crawler scripts/sources/discover.py (run here without GitHub): 768 requests, 3 new records, none a new library of seforim. The registry is updated.
* 21 ordinary web searches, 2 with Exa, 1 Nimble run (8 searches, 38 pages): one site with a written permission, Mikraot Gedolot HaKeter (https://www.mgketer.org/home/rights), and it covers articles and lesson material, not taking over the text: ask.
* Sefaria and Dicta: no new text since 25 December.
* Zenodo: automatic readings of the Cairo Geniza (CC BY 4.0, 444 MB). Their makers call them "very preliminary and imperfect": not usable as seforim.
* Fewer web searches than the 60 planned: the last 8, from new angles, gave no new source. Free typed text is nearly used up; what is left needs permission, scans or OCR.
