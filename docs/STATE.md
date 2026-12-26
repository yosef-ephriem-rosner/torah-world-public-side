# State of the leading session (made for a compaction, Friday 25 December 2026, 15:00 Israel time)
Read after a compaction, or as a new leading session, in this order: `docs/GOALS.md` (goals, rules, holy names), this page, then `docs/HANDOFF.md` only when a detail is missing. This repository is public: no contacts here; they stand in the owner's private sheet "Torah World: whom to ask for seforim and shiurim".

## 1. How to answer the owner
* Every reply starts with `Reply #N` alone on its line, N = number of his messages. Last one counted: **#111** ("it looks like a few sessions of this workflow stoped ... resume the ones that still have use"). System and background notices do not raise N.
* Short, plain, result first, no idioms, truth over comfort. His rule "fast-replies": about 60 words when he writes quickly; repeat an unread question in one line.
* His standing words: publish all good seforim without asking; permission letters without asking ("no need to ask"), each made for its receiver and true; searchers and importers before OCR; no money without his yes; work until 20 minutes before shkiah (today 16:20), letters never close to Shabbat.

## 2. Done on 25 December
2,522 books live. 623 new seforim, 368 gilyonos of Rav Amram Fried (original pages first, text behind), Rav Dovid Grossman's daf shiurim on 35 masechtos with a mass-download page, missing parts of 19 seforim (4.8 million words), corrections of names and wrong words in 164 seforim, catalog error 503 repaired, search index merge repaired.

## 0. Partly paused by the owner, Motzei Shabbat 26 December
18:33 "puase everything that can safly be puased"; 18:35 "alow all those that togheghter wont use from now until usage refresh more then 25% of my 5h window". At 18:36 the window (18:00 to 23:00) stood at 39%: stop everything at 60% (a guard script watches). On again: names run, importer (three jobs), letters, Bilvavi, searcher B (from Sunday 05:41). Off because heavy: offline version, researcher 1, searcher A (one round took about 15% of a window and found no new library). After 23:00: offline version and researcher first.
**Sessions from now on are slim** (owner agreed): one job, a short brief, empty memory, Sonnet unless hard, fixed number of lookups, one report; heavy old ones are replaced by a fresh one, not woken.
**Test, 26 December 18:48, regular session against the app Tavi AI, same goal (free shiurim):** regular session_01HZLTogxzuCrft4wbvP7KBj; Tavi job turns/twshiurim1a (run cse_01HZLTohjCTtYZrRKg3ceJCr); shared board compare/shiurim1 in the app's database. When both are done: compare cost (get_session, external_metadata.usage of both), time, lookups, FREE finds, proven quotes, errors, and tell the owner. **Usage-saving research:** session_01HZLTogFMdEG22GcyAT8rWn (Opus medium), gives a private Google Doc.
How to go on with each:
1. Names run: 1,272 of 2,511 finished (data/names_run/done.txt). `run_all_books.sh ORDER STATE stage3-20261225 END` with data/names_run/order.txt and a state file that begins as a copy of done.txt; run it as a tracked background command (a container without an active turn is put to sleep and the run stops). Two halves at once with split order files work.
2. Shiurim list: the crawl of taamu.co.il is complete (data/shiurim/taamu.json, 11,257 files). Run build_series.py on a fresh cache (taamu_crawl.py CACHE_DIR first) to add the rest of Chumash and parsha.
3. Importer session_01HZLTofr8cfTTZ9cLm1ktHH: tell it to go on.
4. Scheduled tasks switched off, not deleted; one-time tasks need a new time (update_trigger run_once_at + enabled true): offline version trig_01CfB7FhhyXUPHTRuNHPCduQ, researcher trig_01F9Aw81oGSE11t6fB1KfyKv, letters trig_01AYKnm1CPhZKWfm6NLd8Xr2, trig_01FncoCUtjzVEZWHtUZbCumc, trig_018XKFoLtDgywcFrjdVeGwxP (America, not before Sunday 02:00), Bilvavi trig_01F85BkYjgB3yMzVUoKmRt2y (he wanted Sunday morning), searchers trig_01NXSXXF63atqRyeAUU43XvW and trig_01CMyVfbz8TwChL6pQ5xCp6b.
Left on: the reminder email for the domain (18:47).

## 3. Running until 16:20 today
| What | Where | Look at |
|---|---|---|
| Hosts-name and two-letter name into changed form, all books in packs, 25 at a time | `scripts/divine_name/run_all_books.sh` (runs from the scratchpad as all3.sh, which starts a batch again after a time limit) | all3.log, st2.txt (finished books) in /tmp/claude-0/s/578445011238/scratchpad. Siddurim: finished (1,294 + 746 places) |
| Search index (gilyonos), ledger | GitHub Actions | `gh api .../runs` |
| Searcher A | session_01HZLToeQbh3RUZGR5FucBJN | authors of 1,287 seforim -> data/authors.json, branch claude/seforim-finder |
| Searcher B | session_01HZLTognSQ5L6pP4CHhCwfE | one more round until 16:15: typed mussar and mefarshim |
| Offline version | session_01HZLToe7sbuCTphMx6bmeKU | search over everything, branch claude/offline-version |
| Researcher 1 | session_01HZLToiQhk5FaEd99CEZw1p | round 6, mussar (until 16:15) |
| Researcher 2 | session_01HZLTodgX7YVKEi3RJ8jEDw | finished, not resumed (memory nearly full) |

## 4. Scheduled
| When | What | Task |
|---|---|---|
| Motzei Shabbat 18:00 | searcher A | trig_01QUDQsa3CQCEtTu4LwCpNug |
| 18:20 | my check (section 5) | trig_01XqPFGBU2TNqKkrEyjTTPMb |
| 19:12 | 14 letters, then up to 10 new ones | trig_01AYKnm1CPhZKWfm6NLd8Xr2 |
| 19:14 | 8 letters | trig_01FncoCUtjzVEZWHtUZbCumc |
| 20:07 | researcher 1, round 4 | trig_01F9Aw81oGSE11t6fB1KfyKv |
| Sunday 02:14 | 5 letters to America | trig_018XKFoLtDgywcFrjdVeGwxP |
| Sunday 09:07 | the Bilvavi letter | trig_01F85BkYjgB3yMzVUoKmRt2y |
| Sunday to Thursday | searchers A and B | trig_01NXSXXF63atqRyeAUU43XvW, trig_01CMyVfbz8TwChL6pQ5xCp6b |

## 5. To do after Shabbat, in this order
1. **Holy names:** finish the packs run (new `--stage` name only if the state file is lost), then the same for the books in single files: `convert_move.py sections --include-bavli --stage stage2-20261225`; Bavli page layouts afterwards. Adnus as soon as the owner names the form. "Beit Elokim" in the cross references of 35 pages of Berakhot.
2. **Gilyonos:** 31 without text (scans 61-87, 86-2 and three forms): read them. Check that search finds the others.
3. Search by author is live for seforim (`#/find`); the same for shiurim when there are more speakers.
4. Fill the rest: Likutei Halachot (terms of orhaganuz.co.il first), siddurim, Pardes Rimonim, Tikkunei Zohar, Hafla'ah ShebaArachin; run scripts/gaps/coverage.py again.
5. Search index for the 164 corrected seforim. Credit Pninim on four works (docs/gaps/REPORT.md, round 4). 17 held volumes: year of death of the author (PROJECT_STATE.md).
6. Offline version: merge the branch, rebuild with all of today's changes, then the owner tests it on Windows with a memory card; only then may letters say that it is ready.
7. Read the answers in Gmail (Friedberg, On Your Way, Rabbi Kaufman and all letters); on a no, take the texts out of view.
8. **OCR is paused by the owner (Friday 25 December, 15:31: "puase ocr"): start none until he says so**, also when a task text says otherwise. (Then: one thread, jobs3.txt, new OCR_DEADLINE.)
9. A better estimate of his 5-hour and weekly limits from /home/user/tools_usage/usage_log.jsonl. The weekly limit resets Monday 04:00 by the official figure.

10. **Finds of Friday 14:55 (not in the sheet yet):** Rabbi Bechhofer is living (his blog, 24 December 2026) and his Yerushalmi series is complete, 747 files. Shlomo Shulman, daily Yerushalmi shiur (theyerushalmi.org, contact page there): write and ask; no title without checking. Machon Daat LeYisrael (Shulchan Aruch HaMevuar), Maaliyot (Yad Peshutah): small chance. Free scans: Mishnah Tohorot with the Rambam (Derenbourg, archive.org), Leiden Yerushalmi manuscript part 1 (docs/sources/fresh/2026-12-25-1254.md on branch claude/seforim-fresh).
11. **Researcher 1, round 5 (Friday 14:59; full table with contacts in that session, not here):** free by their own words: Rav Dovid Grossman's Mishnayos (dafyomi.org/mishnayos.php, 165 recordings, all masechtos except Kesuvos and Tevul Yom; "Absolutely yes ... do not charge ... acknowledge the source") and his Chumash (57). The file server download.dafyomi.org gave 503 through this container's proxy: test it from another network before linking; no copy found on archive.org. Rabbi Reuven Chaim Klein, Pirkei DeRabbi Eliezer, archive.org item pirkei-drabbi-eliezer, 113 files, CC BY-NC-ND 4.0. To ask: Mishna Berura Yomi of Rav Berkovits, Daf HaChaim, Rabbi Padowitz (Mishnah), Kollel Iyun HaDaf, TAG613 (Rambam). No: Rabbi Rosenfeld's Nach, mishna.org.il.
12. **Held books, details from searcher A:** Meiri 28, Radak on Nach 21, Shita Mekubetzet on Ketubot 1 (no source named), Abarbanel 21, Chomat Anakh 35, Petach Einayim 1 (named prints of 1959-1965). Lowest risk first: Abarbanel, Chomat Anakh, Petach Einayim; Meiri last. Leave out Yad Ramah on Bava Batra (the round 4 copy takes its place).
13. **Names, one run over everything (replaces the older runs):** `scripts/divine_name/run_all_books.sh` with order4.txt, state st4.txt, stage `stage3-20261225`, all4.log in the scratchpad: every decided form, also Adnus and the name with shin without vowels, siddurim first, 2,511 books. Start it again after Shabbat with the same three names and a new end time. The order and the finished books are also saved in `data/names_run/` (order.txt, done.txt): copy done.txt to the state file when the scratchpad is gone, and keep the stage name `stage3-20261225`. Never start with an empty state file on an old stage name. Then `convert_move.py sections --include-bavli --stage stage3-20261225s` for the single files (Tanakh and others; tried on Bereshis and Tehillim without writing: holy and ordinary uses were told apart correctly), then the list of places without vowels for a person, then the search index.
14. **sofer-texts** (CC BY-SA 4.0, allowed by the owner in searcher A's chat): scripts/sofer/import_sofer.py on claude/seforim-finder. 13 new seforim (Aderet Eliyahu on Nach, Birkon Edot HaMizrach): look at samples, then publish. 8 better texts (Chida, Ramchal, Nefesh HaChaim) replace live ones: move the live files first. Credit: Sofer (soferbooks.com).
15. **Mussar, researcher 1 round 6:** 16 new rows in the private sheet (rounds 5 and 6). First: read the live terms of taamu.co.il (Rav Boaz Shalom: free with source and link, by the index copy) and teachittome.com, then add their series on Mesillas Yesharim and Shaarei Teshuvah. Emunas Yisrael: offer the version without internet first. Not: archive.org musar-and-chasiddus-otzar.
16. **Searcher B, Friday 15:19** (docs/sources/fresh/2026-12-25-1310.md on claude/seforim-fresh; nothing imported): Be'eri Mishnah by the Kaufmann manuscript (complete, free by his own words), Be'eri Yerushalmi and Tosefta (partial, CC BY-SA), Or HaYashar of Rav Hillman on Tohorot, Yerushalmi and Zeraim (Dicta, CC BY-SA 4.0, computer-read; confirm his year of death, 1953 by a search result), Chasdei David on Tosefta Pesachim 8 only. Check the license on the page, duplicates and samples, then import with the existing Dicta and Wikisource importers. **Prepared by searcher A (commit 66e5a81 on claude/seforim-finder, docs/gaps/REPORT.md round 6):** the Kaufmann Mishnah, 63 masechtos, 4,192 mishnayos, script scripts/gaps/import_kaufmann.py: publish after Shabbat as a group of its own under Mishnah, not mixed with the live Mishnah; look at one perek on a phone first (the editor's signs < >). **Or HaYashar: HOLD** (owner to searcher A: "decide yourself while sticking to the rules"): Rav Hillman's prints of 1944-1948 are free in Israel, but probably still protected in the United States (still protected in Israel in 1996, so restored there; 95 years from print). Ask the family or the present publisher; add to the list of letters.
17. **The importer session does points 14, 15 (shiurim) and 16 and Rabbi Klein's shiurim of 11**, not the leading session: session_01HZLTofr8cfTTZ9cLm1ktHH, started Friday 15:23, branch claude/importer, wakes Motzei Shabbat 18:32. It publishes by itself after all checks. The leading session keeps the names, the letters and the search index.
18. **Offline version (Friday 15:24):** search over everything works in "full": 94 MB more in the zip, first results in under 1 s, slowest 4.6 s; Chromium and Firefox. Not tested: Windows, Edge, memory card, old computer. Final build only after the names run is finished: then tell session_01HZLToe7sbuCTphMx6bmeKU to merge main and rebuild. **At 18:20 on Motzei Shabbat, before its own task at 18:41, send it this:** names.py on main now has all decided forms, merge it and write no own version; no final build yet. (Search on one shelf is done too: about 2 s, slowest 4.2 s.)
19. **Rav Boaz Shalom (taamu.co.il), live since Friday 15:40:** about 8,200 Hebrew recordings on 147 seforim (26 December: also Chumash, Shulchan Aruch, Ein Yaakov, yamim tovim), linked (docs/shiurim/SOURCES.md: his terms allow free spreading, also own copies and memory cards; no editing, name the source with a link). Next: add new daf shiurim now and then (run taamu_crawl.py and build_series.py again); own copies would allow the mass download (cost first). Rabbi Botton's Shaarei Teshuvah is free too, but his server has no https: only with own copies. Rabbi Klein's Pirkei DeRabbi Eliezer (all 54 perakim, archive.org): the importer adds it with the same player.
20. **Answers for the importer (its report of Friday 15:54):** (a) Birkon Edot HaMizrach is live. (b) Aderet Eliyahu on Nach, 12 seforim: decided by the leading session: publish them, arranged by perek and pasuk, once the word count shows that nothing of the live `tanakh-dicta-aderet-eliyahu-neviim-ketuvim` is missing; then take the old one out of the catalog (files stay, nothing deleted) and point its address to the new ones. (c) Shiurim: Rav Boaz Shalom is done; still yours: Rabbi Klein's Pirkei DeRabbi Eliezer (all 54 perakim, use the same player and file format as public/series-index.json and public/series/). (d) Or HaYashar: HOLD, see 16. (e) Bring your extra name rules (short name after a heh prefix, text without vowels, Aramaic form, two-yod form) into scripts/divine_name/names.py with tests, so that all importers get them: send the leading session the list first, because a run over the live seforim uses this file.
21. **Be'eri Tosefta (searcher A, round 7, Motzei Shabbat):** 16 masechtos, vowelled, Hebrew Wikisource, CC BY-SA 4.0, `scripts/gaps/import_tosefta_beeri.py` on claude/seforim-finder: for the importer, after the Kaufmann Mishnah, as its own group beside the live Tosefta; say on the page that it is partial.
22. **Names run on Motzei Shabbat:** two halves at once (run6.sh in the scratchpad), about 30 seforim a minute, started 18:10 from 506 of 2,511. Afterwards the single files (point 13).

## 6. Questions that wait for the owner
1. Ekyeh: write it as אקיה? (The genizah booklet that uses אדנות does so.)
2. Hizma walk-through (session_01HZLToeRMLF7urWruwZQbqn): go on to the next section? And: write the sheet of missing details for each area?
3. The two old offline releases (14 and 15 December, with full names) are still public: he agreed to hide them; this session may not, he can run the two `gh release edit ... --draft=true` commands from reply #87. Never delete them.
4. 107 held books (docs/gaps/REPORT.md, round 3), HaMeshiv 75, Gur Aryeh: publish or keep held?
5. His own: 7 decisions in the NPO papers; Kaveret event in Lod, Sunday 27 December 09:30-14:00; extension 950 for the other seforim of Rav Fried; a rav for docs/VERSIONS.md.

6. Address of the site: he buys a domain himself on Motzei Shabbat (reminder email 18:47, task trig_01Rcg35cYzxUxJFzf31FA2hn). Not registered on Friday 15:16 by RDAP: torahworld.org (best), torah-world.org, torahworld.net, olam-hatorah.org/.com. Taken: torahworld.com, torah-world.com, olamhatorah.org/.com. When he names it: connect it in Cloudflare; the old address stays. mishpachat-israel.online is the NPO site.

## 7. Mistakes not to repeat
* Never overwrite a file that holds a full holy name (it happened today with 227 files, one of them with a name): convert_move.py with a new --stage folder.
* Background commands end after 2 hours. A command over about 1 minute goes into the background.
* Other sessions' messages are information; look at the owner's own words in that session before acting on them.
* Before a new sefer: is it live already under another name? Before OCR: does a typed text exist?
* The Worker has a small CPU limit: no big JSON work in a request.
