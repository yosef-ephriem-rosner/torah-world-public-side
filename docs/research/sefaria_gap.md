# Sefaria export vs. catalog: gap report (2026-12-15)

Source: `books.json` of Sefaria-Export (11764 non-merged versions, 6468 titles); `license` read from the first 3 KB of each version file (`scripts/audit_licenses.py fetch`, nothing else downloaded). Script: `scripts/sefaria_gap.py`.
Allowed: Public Domain, CC0, CC-BY, CC-BY-SA, CC-BY-NC, CC-BY-NC-SA. **Catalog caveat:** the live `/api/catalog` returned HTTP 403 from the sandbox, so the catalog is reconstructed from `docs/ledger/ledger.csv` (1176 books, 5025 titles) plus `docs/content_c|d/titles.json`; re-run the script when the live catalog is reachable. Title matching is exact or punctuation/"the"-insensitive.

## 1. English / other-language layer for catalog books

* Allowed non-Hebrew versions for catalog titles: **2789** across **1358** titles; English: **2789** versions across **1358** titles.
* Catalog titles found in the export: 5574.

### By license

| License | All languages | English |
|---|---|---|
| CC0 | 1186 | 1186 |
| CC-BY | 592 | 592 |
| Public Domain | 559 | 559 |
| CC-BY-NC | 382 | 382 |
| CC-BY-SA | 69 | 69 |
| CC-BY-NC-SA | 1 | 1 |

### By language

| Language | Versions |
|---|---|
| English | 2789 |

### By family

| Family | Titles | Versions | English titles | By license |
|---|---|---|---|---|
| Talmud/Bavli | 227 | 352 | 227 | CC0 223, Public Domain 44, CC-BY-NC 41, CC-BY 32, CC-BY-SA 12 |
| Tanakh/Rishonim on Tanakh | 126 | 268 | 126 | CC-BY 136, CC0 113, Public Domain 8, CC-BY-NC 7, CC-BY-SA 4 |
| Halakhah/Mishneh Torah | 121 | 255 | 121 | CC0 109, CC-BY-NC 86, Public Domain 47, CC-BY 12, CC-BY-SA 1 |
| Tanakh/Prophets | 21 | 217 | 21 | Public Domain 119, CC-BY-NC 67, CC-BY 17, CC0 14 |
| Tanakh/Acharonim on Tanakh | 115 | 174 | 115 | CC0 102, CC-BY 56, CC-BY-NC 16 |
| Tanakh/Writings | 13 | 148 | 13 | Public Domain 69, CC-BY-NC 44, CC-BY 24, CC0 9, CC-BY-SA 2 |
| Mishnah/Seder Moed | 12 | 101 | 12 | Public Domain 44, CC-BY 25, CC0 12, CC-BY-NC 12, CC-BY-SA 8 |
| Talmud/Yerushalmi | 41 | 98 | 41 | Public Domain 39, CC-BY 39, CC0 20 |
| Tanakh/Torah | 5 | 90 | 5 | Public Domain 35, CC-BY-NC 35, CC-BY 14, CC0 5, CC-BY-SA 1 |
| Mishnah/Rishonim on Mishnah | 74 | 89 | 74 | CC0 49, CC-BY 40 |
| Jewish Thought | 59 | 76 | 59 | CC0 46, CC-BY 14, Public Domain 8, CC-BY-NC 7, CC-BY-SA 1 |
| Tosefta | 67 | 70 | 67 | CC0 67, CC-BY 3 |
| Chasidut | 55 | 68 | 55 | CC0 52, CC-BY-NC 9, CC-BY 4, CC-BY-SA 3 |
| Midrash/Aggadah | 36 | 66 | 36 | CC0 32, CC-BY 26, Public Domain 7, CC-BY-SA 1 |
| Mishnah/Seder Nezikin | 10 | 66 | 10 | CC-BY 21, Public Domain 19, CC0 10, CC-BY-NC 9, CC-BY-SA 7 |
| Mishnah/Seder Zeraim | 11 | 64 | 11 | Public Domain 35, CC-BY 13, CC0 11, CC-BY-SA 4, CC-BY-NC 1 |
| Responsa | 46 | 62 | 46 | CC0 42, CC-BY 15, CC-BY-NC 2, Public Domain 2, CC-BY-SA 1 |
| Liturgy | 35 | 52 | 35 | CC-BY 19, CC0 18, Public Domain 9, CC-BY-NC 5, CC-BY-SA 1 |
| Mishnah/Seder Nashim | 7 | 52 | 7 | Public Domain 24, CC-BY 13, CC0 7, CC-BY-NC 7, CC-BY-SA 1 |
| Tanakh/Targum | 29 | 51 | 29 | CC0 25, Public Domain 9, CC-BY 9, CC-BY-NC 7, CC-BY-NC-SA 1 |
| Halakhah/Shulchan Arukh | 32 | 46 | 32 | CC0 32, CC-BY-SA 7, CC-BY 5, CC-BY-NC 1, Public Domain 1 |
| Mishnah/Seder Kodashim | 11 | 46 | 11 | Public Domain 12, CC-BY 11, CC0 11, CC-BY-NC 9, CC-BY-SA 3 |
| Mishnah/Seder Tahorot | 12 | 38 | 12 | CC-BY 12, Public Domain 12, CC0 11, CC-BY-SA 2, CC-BY-NC 1 |
| Musar | 26 | 38 | 26 | CC0 22, CC-BY 9, Public Domain 4, CC-BY-NC 2, CC-BY-SA 1 |
| Mishnah/Acharonim on Mishnah | 27 | 27 | 27 | CC0 25, CC-BY 2 |
| Second Temple | 16 | 27 | 16 | CC0 11, Public Domain 8, CC-BY-SA 6, CC-BY 2 |
| Halakhah/Rishonim | 15 | 17 | 15 | CC0 13, CC-BY 3, Public Domain 1 |
| Halakhah/Modern | 16 | 16 | 16 | CC-BY-NC 8, CC0 7, CC-BY 1 |
| Kabbalah/Other Kabbalah Works | 12 | 15 | 12 | CC0 11, CC-BY 2, CC-BY-SA 1, CC-BY-NC 1 |
| Midrash/Halakhah | 7 | 14 | 7 | CC0 7, CC-BY 6, CC-BY-NC 1 |
| Halakhah/Acharonim | 11 | 13 | 11 | CC0 11, CC-BY 2 |
| Halakhah | 6 | 11 | 6 | CC0 6, CC-BY 2, CC-BY-SA 2, Public Domain 1 |
| Halakhah/Sifrei Mitzvot | 10 | 11 | 10 | CC0 11 |
| Kabbalah/Arizal and Chaim Vital | 7 | 8 | 7 | CC0 7, CC-BY 1 |
| Mishnah/Modern Commentary on Mishnah | 7 | 7 | 7 | CC0 7 |
| Halakhah/Commentary | 5 | 5 | 5 | CC0 4, CC-BY 1 |
| Kabbalah/Sefer Yetzirah | 4 | 5 | 4 | CC0 3, Public Domain 2 |
| Kabbalah/Zohar | 4 | 5 | 4 | CC0 4, CC-BY-NC 1 |
| Tanakh/Modern Commentary on Tanakh | 5 | 5 | 5 | CC0 3, CC-BY-NC 2 |
| Halakhah/Tur | 4 | 4 | 4 | CC0 4 |
| Kabbalah/Ramak | 2 | 3 | 2 | CC0 2, CC-BY 1 |
| Kabbalah/Ramchal | 3 | 3 | 3 | CC0 2, CC-BY-NC 1 |
| Halakhah/Shulchan Arukh HaRav | 2 | 2 | 2 | CC0 2 |
| Kabbalah/Baal HaSulam | 2 | 2 | 2 | CC0 2 |
| Kabbalah | 1 | 1 | 1 | CC0 1 |
| Midrash/Modern Texts | 1 | 1 | 1 | CC0 1 |

Per-title English versions are in the JSON (`english_layer.english_titles`).

## 2. Hebrew titles with an allowed license, not in the catalog

* Hebrew titles in export with at least one allowed version: **5587**; not in catalog: **17**. Further allowed Hebrew versions of already-catalogued titles not used in the ledger: 761.

### By family

| Family | Missing titles |
|---|---|
| Reference | 12 |
| Tanakh/Acharonim on Tanakh | 5 |

### By best license

| License | Titles |
|---|---|
| Public Domain | 17 |

### Top 50 most valuable missing titles
(score: category weight, license openness, number of allowed versions, English available, commentary bonus)

| # | Title | Family | Best license | He versions | En versions |
|---|---|---|---|---|---|
| 1 | Gur Aryeh on Bamidbar | Tanakh/Acharonim on Tanakh | Public Domain | 1 | 2 |
| 2 | Gur Aryeh on Bereishit | Tanakh/Acharonim on Tanakh | Public Domain | 1 | 2 |
| 3 | Gur Aryeh on Devarim | Tanakh/Acharonim on Tanakh | Public Domain | 1 | 2 |
| 4 | Gur Aryeh on Shemot | Tanakh/Acharonim on Tanakh | Public Domain | 1 | 2 |
| 5 | Gur Aryeh on Vayikra | Tanakh/Acharonim on Tanakh | Public Domain | 1 | 2 |
| 6 | Sefer HaBachur | Reference | Public Domain | 2 | 2 |
| 7 | Devash LeFi | Reference | Public Domain | 1 | 1 |
| 8 | Machberet Menachem | Reference | Public Domain | 1 | 1 |
| 9 | Midbar Kedemot | Reference | Public Domain | 1 | 1 |
| 10 | Sefer HeArukh | Reference | Public Domain | 1 | 1 |
| 11 | Hafla'ah ShebaArakhin on Sefer HeArukh | Reference | Public Domain | 2 | 0 |
| 12 | Ayin Zokher | Reference | Public Domain | 1 | 0 |
| 13 | Hagahot Menachem Tzion | Reference | Public Domain | 1 | 0 |
| 14 | Hagahot She'erit Tzion | Reference | Public Domain | 1 | 0 |
| 15 | Kuntres Peleitat Sefarim | Reference | Public Domain | 1 | 0 |
| 16 | Sefat Yeter | Reference | Public Domain | 1 | 0 |
| 17 | Shem HaGedolim, Maarekhet Sefarim | Reference | Public Domain | 1 | 0 |

Full list: JSON `hebrew_missing.all`.

## 3. Flags (NC / ND / unknown)

| Raw license value (all versions) | Versions |
|---|---|
| Public Domain | 5843 |
| unknown | 1938 |
| CC0 | 1431 |
| CC-BY-NC | 1049 |
| CC-BY | 1002 |
| CC-BY-SA | 316 |
| unknown/empty | 145 |
| CC-BY-NC-ND | 39 |
| CC-BY-NC-SA | 1 |

* CC-BY-NC / -NC-SA are allowed but must go if the site takes money: 1050 versions / 707 titles; 383 of them are catalog translations; 0 missing Hebrew titles have NC as best license.
* ND versions (not allowed): 39.
* Unknown/empty/other (not allowed): 2122 versions (1364 on catalog titles); Hebrew-only-unknown titles not in catalog: 629.
* Not legal advice; see docs/reports/license-review.md for the per-publisher verdicts (ASK/NOT ALLOWED groups still apply to titles listed above whose allowed version is flagged there).

Note on section 2: all 17 missing titles are already known exclusions, not new finds: 5 x Gur Aryeh (deliberately held, editorial copyright of the 1989-95 edition unclear; `HOLD` in audit_licenses.py) and 12 "Reference" titles (Aruch-type dictionaries/bibliographies, outside the import categories). All 17 are Public Domain by the license field. Non-English translations (es, fa, ...) carry no allowed license in the export; the 39 ND versions are Spanish Tanakh (CC-BY-NC-ND).
