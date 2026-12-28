# Offline version: report of 28 December 2026

## Result
| | basic | full |
|---|---|---|
| Seforim | 399 | 2,687 (with English) |
| Folder / download | 325 MB / 245 MB | 1,552 MB / 3 files of 386 MB |
| Full holy names left, by the builder's check | 0 | 0 |
| Chapters missing | 0 | 0 |

File names and SHA-256: README.md. Not published: see "Release" below.

## New since the trial build
* **The page as in the Vilna print**, for the Bavli and for Tanakh, Mishnah, Rambam, Shulchan Arukh and others. The reader measures each page itself, so no stored layout can be out of date.
* Bava Batra from daf 29: Rashbam in Rashi's place. Last lines no longer lie on the lines under them.
* 85 seforim more than the trial build of full. A sefer that is only partly typed says so (5 seforim).
* The search index is made from the texts of the build itself, so it is always the newest.
* Plain notice "needs internet" for all shiurim and leaflets of the site (also Real Clear Daf, on the site since today).
* Names Shmuel, Lemuel and Shevuel are right again (names.py was corrected, with a test).

## Tested on Linux, network off, on the files extracted from the zips
| Test | basic | full |
|---|---|---|
| test_reader.js (Chromium, computer and phone) | 58 of 58 | 58 of 58 |
| test_firefox.py (Firefox ESR 140) | 28 of 28 | 28 of 28 |
| test_page.js, every daf and samples of others | 5,405 pages, 0 faults | 5,418 pages, 0 faults |
| test_search.js, finding a sefer | 89 of 89 | 89 of 89 |
| test_words.js | 27 of 28 | 27 of 28 |
| test_use.js, keyboard, back button, phone width | pass | pass |
| compare_live.py, 30 random seforim | same words | same words |
| First page opens | 0.3 s | 0.5 s |
| Search over everything, slowest / average | 4.8 s / 1.1 s | 4.3 s / 2.0 s |

After these tests only the list of shiurim (notice "needs internet") was made again for Real Clear Daf; then test_reader.js was run once more on the final zips: pass.

## Not tested
Windows, Edge, Safari, a real memory card, an old computer. Steps for a person: TEST_WINDOWS.md.

## Held back
| Sefer | Why |
|---|---|
| halakhah-azamra-lishmecha, chasidut-likutei-tefilot, talmud-imrei-bemaarava | the permission does not clearly cover copies on memory cards |
| 11 seforim that are only photos | no text; the scans need internet |

## Not in the offline version
Links between seforim, comparison of editions, visuals (charts and drawings), personal notes, chavrusa, scans, shiurim, leaflets.

## Places without vowels
`places-without-vowels.csv.gz` (sefer, chapter, where, line, kind; never the word itself). names.py leaves these words as they are, on the site too, because the letters alone do not decide.

| Kind | Places |
|---|---|
| short name, likely | 25,874 |
| name with shin, possible | 18,535 |
| two letters, possible | 18,924 |
| Adnus, possible | 9,214 |

Counted on the build of the same morning (2,680 seforim). They need a decision by a person.

## Known small things
* 13 amudim have too little Rashi and Tosafos for the printed shape (for example Moed Katan 29a); they open with the mefarshim at the side.
* One word search of 28 finds nothing: SEARCH_TEST.md.
* Me'ilah 18b has no text in basic; its mefarshim are there.

## Release
One ordinary try on 28 December was refused: "Creating, editing, or deleting releases is not permitted for this session type." (HTTP 403). Nothing was created. The files are handed to the owner in the builder's chat.
