# Researcher 2, round 2: typed mefarshim the live catalog lacks (28 December 2026)

**Result: no significant new free typed mefaresh found.** Nothing imported.

## Checked
- Live catalog (2,694 books) and the mefarshim on sample pages of Shulchan Aruch, Bavli and Mishnah (`/api/section`). Ritva, Rashba, Ramban, Ran, Rosh, Shita Mekubetzet, Penei Yehoshua, Nimukei Yosef and Melekhet Shelomoh are on the pages. Magen Avraham, Mishnah Berurah, Shach, Beit Shmuel, Chelkat Mechokek are separate books shown beside the page by `public/companions.js`.
- Not found typed and free, not on the pages sampled, not found as a book by name: Chavot Daat, Peri Toar, Tevuot Shor, Minchat Yaakov (Yoreh De'ah), Peri Chadash on Shulchan Aruch.
- Hebrew Wikisource, public dump of 1 December 2026, page titles under about 80 mefarshim names (the scan of 27 December had left out commentaries under a main text): none of Chavot Daat, Peri Toar, Tevuot Shor, Minchat Yaakov. Peri Chadash: 63 pages, 133,000 characters including R. Yisrael Meir Mizrachi's notes on it: fragments only. Keren Orah: 10 pages. No gap worth an import.
- 5 web searches (Hebrew, English) for living authors or new typing projects with a permission to copy: none found.

## Verdicts
| Source | What | Sentence, link, read | Verdict |
|---|---|---|---|
| Otzar HaSefarim HaYehudi HaShitufi, wiki.jewishbooks.org.il | about 223,000 pages | "התוכן זמין לשימוש אישי (לא ציבורי ולא מסחרי) אלא אם נאמר אחרת", https://wiki.jewishbooks.org.il/mediawiki/wiki/אוצר:אודות , 28.12.2026. The same page says some imported first versions are marked public domain on the page itself | **no** (registry had "ask"). Pages marked public domain one by one: not checked |

Note: I made one request to that site's `api.php` before reading its robots.txt closely; robots.txt disallows it. No further request to it.

## Not checked
- Dicta volumes of mefarshim printed after 1929 by authors who died long ago (`import_dicta.py` holds them back by year). Dicta's list is in Dicta's GitHub repository, which this session may not open. The importer can count them: run `scripts/dicta/import_dicta.py` with a higher `--max-year` and look at what is added; each author's year of death still needs checking.
