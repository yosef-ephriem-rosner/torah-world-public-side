# Log of searcher A (keeps its memory). At most 6 lines a round.

## 2026-12-25 (Friday, before Shabbat)
* Searched: licenses of all 11,764 Sefaria versions against the live catalog; original sources of the 629 titles without a license; HaMeshiv sitemap and terms; Torat Emet license; Wikisource dump of 1 December; 2 web searches for shiurim.
* Found, now live: 35 books (Meiri on 9 tractates, Midrash Mishlei, Derashot HaRan, Avodat HaKodesh, 16 Rambam mefarshim from Torat Emet, 7 reference works). Details: docs/gaps/REPORT.md.
* Rejected: HaMeshiv machine-read books (label of each book only after login); Rav Blau's rishonim there (by permission only); Rabbi Zweig's shiurim (all rights reserved); no new open shiurim archive found.
* Sefaria is used up for openly licensed Hebrew titles: do not search it again, only new versions.
* Next leads: (1) the Wikisource dump against ALL of missing.json by title; (2) Torat Emet's own files for works Sefaria lacks; (3) Pninim (GNU FDL): Yad David, Birkat HaZevach, Birkei Yosef, Chok Natan; (4) Dicta volumes still missing, starting with mefarshim on Shas.

## 2026-12-25, second round (Friday 08:50-09:07)
* Searched: 609 Hebrew titles of Sefaria without a stated license; the Wikisource dump against all 349 missing works, by title.
* Ready: 113 new books + 2 from Wikisource; 79 typed books of works that are live only by printed page. Held: 108 (Radak, Abarbanel, Meiri, Chomat Anakh and others). Details: docs/gaps/REPORT.md, round 3.
* Rejected: Friedberg edition, On Your Way, edited and modern editions, texts copied from sites with unknown terms, works present only in part.
* Used up: Sefaria's Hebrew titles and Wikisource by title. Search them again only for new versions.
* Next leads: (1) Torat Emet's own files for works Sefaria lacks; (2) Pninim (GNU FDL): Yad David, Birkat HaZevach, Birkei Yosef, Chok Natan; (3) Dicta volumes still missing; (4) a reader for Radak's Mikhlol on Wikisource.

## 2026-12-25, third round (Friday 09:22-10:10)
* Searched: Pninim (gitlab, GNU FDL), all large Wikisource works against the live list, Dicta's current list, Otzaria's sources and licenses, Ben Yehuda, 3 web searches for mussar and mashgichim; typed text for the OCR queue.
* Ready: 54 Pninim + 15 Wikisource + 560 Dicta volumes (mussar and derashot 52, halakhah, Chasidut and Kabbalah 163, responsa 345); typed Zecher Yehosef (11) for works live by page. Details: docs/gaps/REPORT.md, round 4.
* Rejected: Otzaria's own files (written permission needed), Yam HaChochmah (all or nothing), Megilat Sefer (held).
* Not checked: github.com/soferbooks/sofer-texts (this session may not open other repositories without the owner's yes).
* Next leads: (1) sofer-texts; (2) Torat Emet's own files for works Sefaria lacks; (3) Dicta volumes printed after 1929 by authors who died before 1956; (4) a reader for Radak's Mikhlol on Wikisource.

## 2026-12-25, fourth round (Friday 14:51-15:00)
* Made data/authors.json (scripts/authors/build_authors.py): author, years, land and explained sefer of the live books, each fact with its source. Run it again after new books go live.
* Torat Emet: its own site answers automatic readers with a waiting page, so its files were not read (a block: not gone around). Its books have to come from its own program, downloaded by a person, or from Sefaria.
* Likutei Halachot: orhaganuz.co.il and the web archive did not answer; or-breslev.co.il shows no license of its own. Needs a letter.

## 2026-12-25, fifth round (Friday 15:00-15:10)
* The owner allowed sofer-texts and other sources that searcher A judges good. Ready: 13 new books, 8 better texts for live books. Details: docs/gaps/REPORT.md, round 5.
* Next leads there: line data of the Vilna daf, corrected Shemot Rabbah, Yerushalmi Shekalim.

## 2026-12-25, sixth round (Friday 15:28-15:35)
* Ready: Mishnah after the Kaufmann manuscript (63 masechtot, typed, from Sefaria's copy of Rabbi Be'eri's file) and Or HaYashar on Tohorot, Zeraim, Yerushalmi (3, Dicta). Details: docs/gaps/REPORT.md, round 6.

## 2026-12-26 (Motzei Shabbat, 18:00-18:15)
* Ready: vowelled Tosefta of Rabbi Be'eri, 16 masechtot (Wikisource). Listed: 10 open scans of missing works from the defus index. Details: docs/gaps/REPORT.md, round 7.
* Searched: crawler (768 requests), 21 web searches, Exa, Nimble, Zenodo, new Sefaria and Dicta texts: no new library.
* Next leads: Mikraot Gedolot HaKeter and the works of the scan list; a reader for Radak's Mikhlol; permission letters matter more now than searching.
