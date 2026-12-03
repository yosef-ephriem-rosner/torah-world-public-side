# Content C report (extra legal texts)

## Audit (2026-12-02)
Method: Range-read of the `license` field of all 11,757 non-merged version files in Sefaria's export (`books.json`), compared with the R2 manifests (818) and `/api/catalog` (808 books).
- Hebrew titles: 6,220. With at least one allowed version (PD/CC0/CC-BY/CC-BY-SA/CC-BY-NC/-SA): 5,562. No allowed Hebrew version at all: 658 (unknown/None/CC-BY-NC-ND) - cannot be imported.
- The "skipped" lists in manifests are mostly *other versions* of titles that were imported from an allowed version, so there was no big hidden gain for Kessef Mishneh etc.: Kessef Mishneh, Sifra etc. have only `unknown` Hebrew versions (not importable). Real gain = works never imported at all: 534 allowed titles (241 standalone works, ~290 commentaries on works not in the catalog).
- Imported now (210 titles, `docs/content_c/titles.json`): Mishnah Berurah (allowed version 'On Your Way', partial), Peninei Halakhah (19), Halakhah Rishonim (Abudarham, Kol Bo, Ohr Zarua, Machzor Vitry, Sefer Chasidim, ...), Acharonim (Arukh HaShulchan, Chayei Adam, Kitzur SA, Ben Ish Hai...), Shulchan Arukh/Tur commentaries (Magen Avraham, Beit Shmuel, Bach, Beit Yosef, Prisha, Drisha...), Sifrei Mitzvot (Minchat Chinukh...), Midrash Rabbah (Bamidbar, Devarim, Esther, Vayikra), Lekach Tov, Minor Tractates (15) with their haggahot, Rishonim on Talmud (Hasagot HaRa'avad on Rif...), Tanakh mefarshim as standalone books (Chizkuni, Bekhor Shor, Rabbeinu Bahya, Tur HaArokh, Mizrachi, Siftei Chakhamim, Ralbag Esther/Ruth, Meshekh Chokhmah, Chida works, Jonathan Sacks...), Mishnah acharonim.
- Not imported: Tosefta Lieberman titles (already used as Tosefta base), Reference works (Shem HaGedolim, grammar/dictionary), ~45 commentaries with naming mismatches on existing MT/Midrash books (case differences like "Those who/Who"), listed for a later pass.
- Placement: extras are standalone books (`halakhah-*`, `midrash-*`, `tanakh-*`, `mishnah-*`, `bavli-*`; non-halakhah/midrash in `catalog/extra.json`), commentaries on them attached when the export has them.

## English layer (proposal, not yet uploaded)
Allowed English versions: Tanakh = JPS 1917 (Public Domain, 39 books; also JPS 1985 CC-BY-NC, Koren CC-BY-NC excluded by rule); Mishnah = Mishnah Yomit (Kulp, CC-BY, 126 tractates), Sefaria Community Translation (CC0), Open Mishnah (CC-BY-SA); Bavli = Sefaria Community Translation (CC0, partial), Soncino Minor Tractates (CC-BY); William Davidson English (Steinsaltz, CC-BY-NC) deliberately NOT used.
Proposed shape: parallel file `en/<book-id>/<sec>.json` = `{schema:1, work, sec, version, license, source, segments:[...]}` with segments aligned 1:1 to the base `segments`; the Worker serves it on demand and the reader adds a toggle.

## Result (2026-12-02)
- 210 new books live in R2 + catalog (808 -> 1018): Halakhah 115, Talmud (minor tractates, Rishonim, guides) 39, Tanakh mefarshim 38, Mishnah 10, Midrash 8; 32,691 sections; 67 attached commentaries (most new works are standalone texts).
- Links (Sefaria official + string-match) and link packs built for all of them (linksin pass run), clauses built (`clausepacks/`), search index extended (workflow search_index 'extra').
- Live check (Playwright): Mishnah Berurah, Chizkuni, Tractate Soferim, Bamidbar Rabbah, Peninei Halakhah Shabbat render with text, no page errors.
- Known limits: Mishnah Berurah is only the allowed 'On Your Way' version (other versions licence unknown); Kessef Mishneh, Sifra, Ba'al HaTurim etc. have no allowed Hebrew version, so they stay skipped; Tosefta/Reference works not added; ~45 commentaries on existing MT/Midrash books not matched by title (case/naming) - todo; validation/placement skipped for extras.
- NOT done: AI links for new books; English translation layer (needs data-shape agreement, no parent session was reachable; proposal above).
