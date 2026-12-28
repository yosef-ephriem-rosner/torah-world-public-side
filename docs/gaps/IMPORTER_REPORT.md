# Importer report, 27 December
- 04:10: group 1 is live and tested (Likutei Tefilot, Hishtapchut HaNefesh). Grossman "Halachos of the Daf": data built, player waits for approval (see "Waits for approval" in WIKISOURCE_SCAN_2026-12-27.md). Going on with list A.
- Group 2 live, tested at both widths: HaRikmah 55, Maaseh Efod 39, Yikra DeShabbta 30 sections. Held: Alim LiTerufah, Megaleh Amukos (reasons in the scan file). Look at: Likutei Tefilot's source site states no permission.
- Group 3 live, tested at both widths: Sefer HaPliah 411, Sefer Michlol 45 sections. Seven books of list A are only partly typed and held (list in the scan file); the owner may want some published as partial.
- Group 4 live: Refuah LaMakkah, 105 sections. Next: list B.
- List B, first group live: Imrei BeMaarava 55, Neta BeTokhenu 16, Orah Shel Rut 18 sections; permission words recorded. Next: Chevel Nachalato, Mikra Mevoar.
- Chevel Nachalato live: 33 volumes, 2,171 sections, by the author's permission written on Wikisource; the source has no footnotes. Next: Mikra Mevoar.
- Mikra Mevoar live: 26 books, 377 chapters (Yeshayahu only chapters 40-66). List B is done; list C stays held.
- Yedei Moshe on Midrash Rabbah (Torah) live: 5 books, 217 parashot. Lists A and B are finished; held as partial: Levush, HaManhig and the seven named above.
- Totals today from the scan: 75 books, 3,858 sections (live catalog 2,694). Search checked by phrase on 11 of the new books: all found; some single phrases are not, and one query answered 503 three times (the known Worker CPU limit).

# Importer 3, 28 December
- Live, tested at computer and phone width: Esther Rabbah (11 parashot), Kohelet Rabbah (12), Shir HaShirim Rabbah (8), full Torat Emet text (CC BY-NC) with 16 public-domain mefarshim (Etz Yosef, Matnot Kehunah, Maharzu, Yedei Moshe, Yefeh Anaf / Kol / To'ar, Mishnat DeRabbi Eliezer). The live Wikisource books of the three are partial and stay. Script: scripts/gaps/import_rabbah_te.py. Undo in its head.
- Not yet in the search index, the author pages and the finder.
- coverage.py run again: the large gaps were filled on 25 December. Open with open licenses: Bekhor Shor, Netivot Olam, Peri HaAretz, Ben Sira and smaller ones.
- Second group live, tested at both widths: missing parts added to 16 seforim (Bekhor Shor 77 new sections, Ha'amek She'alah 45, Metsudah in Siddur Ashkenaz 60 and Sefard 6, Shabbat HaAretz 51, Peri HaAretz 28, Karati Bekhol Lev 20, and small ones). Catalog file catalog/zz-zz-importer3-fill.json (overrides zz-zz-filled for these ids). Undo: delete it, restore packs index and manifest from R2 before-importer3-20261228/, run scripts/merge_catalog.py.
- Shabbat HaAretz: Sefaria "unknown" version of the 1937 print, taken as CC BY-NC (docs/LICENSE_GUIDE.md exception).
- Held: Netivot Olam parts (Machon Yerushalayim edition with Rabbi Hartman's notes, like Gur Aryeh); Ben Sira (the lead: the owner decides).
- Search: per-book indexes of the 19 books started on GitHub; the merge step is still to run. Author and finder data rebuilt; needs a merge into main to go live.
- Partly typed seforim (the owner, 28 December, to importer 3: judge the worth yourself). Live, labelled "(חלקי)", tested at both widths: HaManhig 6 sections (7 of 43 parts), Megaleh Tzefunot 88 (12 parshiyot missing), Asarah Maamarot 302, Teshuvot Chakhmei Tzarfat 76. Levush Orach Chaim (152 of about 697) and Yoreh Deah (75 of about 403) were already live in halakhah-levush-malchut: labelled partial. The notice under the title needs public/app.js of this branch in main. Undo: delete catalog/zz-zz-importer3-wspart.json and -partial.json, run scripts/merge_catalog.py.
- Still held: Kuntres HaSfeikot (marked as OCR conversion), Me'ah She'arim (a modern editor's additions, no clear permission), Korban Minchah (modern editor to check), Siddur Beit Yaakov (16 of 16 linked parts missing, pages unfinished).

## Where importer 3 stands, 28 December evening (for a fresh session)
- Jobs 1 and 2 of the task are used up: the open-licensed gaps found by coverage.py are filled or held, the live free finds are in. Held items: see above.
- Search index with today's books: run 52370778206 finished (merge included). Phrases found for HaManhig, Megaleh Tzefunot, Tzarfat; two phrases from Asarah Maamarot were not found although its partial index was built: look again.
- Names Shmuel / Lemuel / Shevuel: the 23 books imported or filled today hold none spelled with a kuf.
- Next, given by lead 3: the free recordings of R. Yitzhak Grossman's archive.org account (branch claude/researcher, docs/research/researcher2, round 1).
- public/app.js (partial notice), public/finder.json and data/authors.json are in main.
- Lead 3's later order (19:41 UTC), not started: (1) more gaps in base seforim and mefarshim from docs/gaps, not Ben Sira, in groups; (2) other partly typed seforim, same label and care (no OCR, no modern editors). No second search index run on 28 December.
