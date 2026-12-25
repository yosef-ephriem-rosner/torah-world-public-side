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
| 9 Tur books (5,513 new sections), 4 reference books (599 sections) | 75 HaMeshiv books (6,214 sections), 5 Gur Aryeh books (186 sections) |

## Checks done
Files match the catalog lists; old ids, labels and order unchanged; 18 live sections of the Tur books compared with the prepared copy, all equal; one page per Tur mefaresh and one per other group read, not whole books.
