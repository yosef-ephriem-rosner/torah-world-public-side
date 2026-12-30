# Handoff: read this first (updated 2026-12-25, 03:35 Israel time)

**29 December 2026, second address, strict (order of the owner, for filtered internet):** https://olam-hatorah.yosefrosner39.workers.dev, worker `olam-hatorah`, wrangler.strict.toml. Reading and searching only: no notes, accounts, chavrusa, calls, shiurim, visuals, photos, votes or links to other sites; without the seforim that "Haredi, strict" in public/versions.js leaves out and a few more (scripts/strict/rules.mjs). The server itself refuses the rest and has no database. Built from the same sources at every deploy (scripts/strict/build.mjs; it stops if a cut no longer fits). New seforim of the main site appear there only after `python3 scripts/strict/publish.py --write`; the same after a withdrawal. The main site is unchanged. The lists are a draft made by software; a rav has not looked.

**29 December 2026, search error 503 (Worker error 1102, CPU limit):** every cold start took apart the list of all 330,000 places (search/manifest.json). Now `secs` and `n` are one string per book in the manifest, and worker/search.js splits only the books that a search meets; the older form still works. Cold search 170-300 ms before, 20-80 ms after (measured in Node; same results for 10 searches; 1.3 million places compared). app.js asks a GET again up to three times after a 503. Order: first deploy the worker, then upload the small manifest, never the other way round.

**Goals and rules of the owner: docs/GOALS.md.** This page holds the state of the work.

One long session (session_01HZLTof1j3RB4GJBs1Q6pM1) did all of this. A new session can continue from this page alone.

## The owner's decisions
1. Priorities: registering the NPO is first. Right under it: better search and other gains for this site, and finding more legal seforim.
2. Image-to-text (OCR): TWO threads are on (his word, 25 December). More only when he says so. About $0.20-0.30 a page at list price. His order: Baraita DeMelekhet HaMishkan and Likkutim Devarim Zuta (running), then Eliyahu Rabbah of the Vilna Gaon, Rishonim on the Megillot, Mishnat Rabbi Natan, R. Yedaiah on Midrash Tehillim, Mahari Kurkus; only then the other long ones (Ahavat Tzion, Yalkut HaMakhiri 1-2, Midrash HaGadol, Ohel Yaakov). A new text gets FULL integration: text, page photos beside it, search, links, topics, and its place on the page of the sefer it explains.
3. Holy names are never spelled out, in Hebrew or English: always through `scripts/divine_name` (names.py, names_en.py). Photos show the print as it is, with a note.
4. Steinsaltz (William Davidson) English for the Gemara: yes, with a switch to block all Steinsaltz material.
5. Versions: General (default), Haredi, Haredi strict, plus Lean. Hidden books are in two groups: "Mizrahi and disputed" and "not Torah". Works of Geonim, Rishonim and gedolim always stay. The lists are a DRAFT until a rav checks them.
6. Kabbalah is off by default in the main search, with a line that says so and a switch.
7. Dicta seforim: he left the decision to the session; published with a warning line.
8. New books go live only with his yes. Warn him before any very heavy use of his allowance. No work on Shabbat. Leave out Mendelssohn, Frankel, Weiss and missionary material.
9. Future idea: an AI chavrusa in the site (slim Tavi AI, Sonnet 5.6 and maybe DeepSeek through an API). Not started. If the site charges money or runs ads, all NC-licensed texts (Steinsaltz too) must come off.

10. Photos: every queued sefer is up at once as a photo-only sefer, and before any page photo a warning is shown that holy names may be written out and that some forbid using such pages; only a source known to be clean goes without it ("clean": true in scans/<book>.json; none so far).
11. His own OCR model later, free for the public, also for handwritten chiddushei Torah. No training on Claude's readings before Anthropic gives written permission (docs/OCR_TRAINING.md on the OCR branches). He may want the permission request drafted; he sends it himself.
12. At least two searchers look for new legal material all the time: A remembers, B starts fresh each round with only a short log. They prepare and prove; nothing goes live without his yes.
13. Rav Chaim Kanievsky on the Yerushalmi: he asked for it twice. No free license (the author died in 2022). A letter to the machon of his family is written and goes out on Motzei Shabbat 26 December; put nothing online before a clear yes.

## Live now
| Part | Code | Data in R2 |
|---|---|---|
| English, 641 books | scripts/import_en.py, pack_en.py, docs/ENGLISH_LAYER.md | enpacks/ (en/ holds an early partial copy) |
| Photos of the printed page | scripts/scans/, workflow scans.yml | img/, scans/ |
| Vilna-style page, separate mefarshim joined to their base sefer | public/app.js (TZ_BOOKS, TZ_DEFAULT), public/companions.js | none |
| Versions | public/versions.js, docs/VERSIONS.md, tests/versions.mjs | altbase/ (Gemara text without Steinsaltz) |
| 391 Dicta seforim (16 of them printed after 1929, but by authors who died before 1926: Beit Yaakov and Torat Gittin of the Netivot, Chefetz Hashem, Chidushei Rabbeinu Chaim HaLevi, Mahari Asad, Gevurot Shmonim, Minchat Netanel, Merkevet HaMishneh 1-2, Nachalat David 1-3, Panim Yafot, Torat Chaim 1-2, Vayizra Yitzchak) | scripts/dicta/import_dicta.py | packs/*-dicta-*, manifest/, catalog/dicta.json |
| Search: topic box, near-complete matches, Kabbalah switch | worker/search.js, topicInSearch in public/app.js, tests/search_questions.py, tests/search_compare.py | search/, topics/ |
| Chavrusa: match now, weekly times, scheduling, invite link, call inside the site with the same page on both screens | worker/chavrusa.js, public/chavrusa.js, tests/chavrusa_* | D1 tables chav_* (made on first use) |
| 372 Dicta mefarshim placed (270 whole, 102 only where they clearly quote a line) on the daf / siman / perek ("More mefarshim on this page") | scripts/tie/, public/companions.js, docs/tie/report.json | tie/ |
| Source crawler, weekly | scripts/sources/, workflow source_crawler.yml | docs/sources/registry.json |

## Undo
* The whole site: redeploy commit 27aebdf (before this session).
* The 16 later volumes: put the earlier list back (R2 `catalog/dicta.json`, without them) and `backups/search-manifest-1637-books.json` over `search/manifest.json`. * Mefarshim placed on the page: delete the R2 `tie/` keys. * Dicta: delete R2 `catalog/dicta.json`. * Search index: copy `backups/search-manifest-before-dicta.json` over `search/manifest.json`. * Steinsaltz English: re-run pack_en.py without the Davidson version.

## Running when this was written
| What | Where |
|---|---|
| OCR thread 1 | worktree /home/user/wt/ocr-b1 (branch claude/ocr-likkutim-devarim, pages to n42), then /home/user/wt/ocr-b3 (claude/ocr-eliyahu-rabbah, n10-n95) |
| OCR thread 2 | /home/user/wt/ocr-b2 (claude/ocr-baraita-mishkan, n18-n105), then /home/user/wt/ocr-b4 (claude/ocr-rishonim-megillot, n154-n104 and n90-n23, bound backwards) |
| Photo-only seforim | scripts/scans/photo_book.py, list data/scans/photo_books.json; can be run again, finished photos are skipped |
| Searcher A | session session_01HZLToeQbh3RUZGR5FucBJN, scheduled task trig_01NXSXXF63atqRyeAUU43XvW, Sunday-Thursday 02:17, 08:17, 14:17, 21:17; branch claude/seforim-finder. Never start its task by hand (that opens a session without the repository): send it a message |
| Searcher B | scheduled task trig_017xNuQ8JpNhaehHX7LVixLG, Sunday-Thursday 05:41, 11:41, 23:41, a new session each time; branch claude/seforim-fresh |
| Hizma walk-through, one small section | session session_01HZLToeRMLF7urWruwZQbqn, repo hizma, branch claude/hizma-walk-zone1 (Opus, high) |

OCR stops by itself on Friday 15:00 and does NOT start again by itself. To go on: in the worktree run `python3 ocr/run.py <slug> auto <pages> --push`; pages already done are skipped. Loop script: scripts/ocr_threads/chain.sh (change its deadline line first). If the machine was replaced: clone the branch; the page pictures are fetched again by themselves.

### Open with the owner (25 December, 05:00)
- Ask the rav whether page photos that show the explicit Name may stay behind the warning? (A rav answered him on 18 December about files with the Name: not to use them. The photos were not asked about.)
- Friedberg (1,423 texts) and On Your Way (239): stay up until they answer; the letters promise to take them down on a no.
- Hizma: the first walkable section is ready (its own session); two conflicts in the main model wait for him.

### Outreach (his word of 25 December: yes, send)
- Sent on 25 December 04:46 Israel time from his Gmail: permission letters to Friedberg and to On Your Way; a reminder to the office of the rav who had agreed on 16 December to send his writings. Look for the answers in Gmail.
- Mechabrim researcher: session_01HZLToiQhk5FaEd99CEZw1p looks for widely liked mechabrim, machonim and shiurim sites with public contact details. THIS REPOSITORY IS PUBLIC: contacts go only into a private Google Sheet, never here. He asked for the emails to be sent; the first ones go out one by one from Sunday morning 27 December (not on erev Shabbat), in his name, wording shown to him on 25 December.
- Sefaria's support answered him in writing on 16 December 2026: versions with license "unknown" may be treated as CC-BY-NC, no limit on the number. Searcher A prepares those of authors who died before 1956 and whose source does not forbid copying.
- One-time wake-ups on Friday 25 December 08:50: this session, searcher A, searcher B, the researcher.

### How a finished OCR sefer goes live (built 25 December; Likkutim is the first one, live)
1. All its pages are read (`data/ocr_work/<slug>/pages`). Its parser is in `scripts/ocr_book/books.py` (Likkutim and the Baraita have one; the next seforim need one each).
2. `scripts/ocr_book/suspects.py <ocr dir> --lex lex.json --sheet ...`: doubtful words cut from the photos. Most are misprints of the print and stay; only worn look-alike letters go into `<ocr dir>/fixes.json`.
3. `scripts/ocr_book/publish.sh <slug> <ocr dir> <work dir>` = trial; with `--go` it publishes text, notes, photos beside it, and links both ways (the links of other seforim are kept; it counts them).
4. Actions "Build search index" with only=<book id>, extra, force, merge. A rebuild with links_all.py would drop these links: run links.py --publish again after it.
The OCR threads now run from `scripts/ocr_threads/thread.sh <job file>`; queues: jobs1 = Likkutim, Gra on Taharot, Mishnat R. Natan; jobs2 = Baraita, Rishonim on Megillos, R. Yedaiah on Midrash Tehillim, Mahari Kurkus.
**The owner's standing word (25 December): "publish all good seforim, no need to ask".** Good = clear free license read on the source's own page and logged, 0 holy names left, no duplicate, a page read. Unclear license still waits (HaMeshiv 75, Gur Aryeh). After every import: `scripts/ledger/build_ledger.py` (his old workflow: every sefer's legal status checked and logged), then PROJECT_STATE.md.
The 35 seforim of searcher A: 7 reference works and 16 Rambam mefarshim (each comment on its halakhah, notice of Torat Emet at the head) are live; 12 from Wikisource follow.
Searcher B now lives in session_01HZLTognSQ5L6pP4CHhCwfE (has the repository, starts one fresh subagent every round), task trig_01CMyVfbz8TwChL6pQ5xCp6b; the old task is switched off.

## To do, in order
0. When an OCR sefer is finished: import its text in place of the photo-only book (same id: set "done": true in data/scans/photo_books.json and run photo_book.py so that its entry leaves catalog/zz-photos.json), keep the photos beside the text, rebuild search, links, topics and scripts/tie. The import script for this is not written yet.
1. Tur gaps: DONE on 25 December (scripts/gaps, docs/gaps/REPORT.md; R2 catalog/zz-gaps-tur.json). To undo: delete that catalog file and copy backups/tur-before-gaps/** back over packs/ and manifest/. The four reference seforim (Sefer HeArukh, Machberet Menachem, Shem HaGedolim, Devash LeFi) are live too, with his yes (R2 catalog/zz-gaps-reference.json). After any change of these books rebuild the search index with force for them.
2. 19 Dicta seforim are not placed on a page (list in docs/tie/report.json).
3. Chavrusa: about one call in ten may not connect directly, because of strict networks (estimate, not measured); then the page offers an outside room (meet.ffmuc.net, no login). A relay (Cloudflare TURN, free up to a limit) would fix it, but needs a key made by the owner.
4. 51 Dicta volumes printed in 1930 or later stay held back: the author died after 1925, is not surely identified (Birkat Avraham, Tiferet Banim, Chidud Halacha), or the edition itself is newer work (Tosafot HaRosh Kiddushin, 1952). Rav Hillman (d. 1953), Rav Elchonon Wasserman (d. 1941), Rav M. M. Epstein (d. 1933) and Rav Walkin (d. 1942) are probably free in Israel (70 years), but American law counts 95 years from printing for many of them, and the site is hosted by an American company: ask a lawyer before adding. The other ~690 Dicta volumes (responsa, halakhah, chasidut) are not imported.
5. More pages checked by eye; only a few of each kind were.
6. Permission letters (docs/sources/BEST_NEW.md table B): drafts only, he sends them himself.

## Good to know
* A push to main redeploys the live site; `[skip ci]` in the message avoids it.
* Cloudflare allows about 1,200 requests in 5 minutes for everything together; a job that seems stuck is usually waiting for that.
* OCR branches: claude/ocr-opus56 (runner, test result), claude/ocr-likkutim-devarim (3 pages), claude/ocr-baraita-mishkan (2 pages).

## 25 December, 08:55: usage and OCR (replaces "two threads")
- The user: searchers and importers matter much more than OCR. OCR is now ONE thread: `scripts/ocr_threads/thread2.sh jobs3.txt`. Before each page `gate.sh` asks for the official figures and waits while more than 45% of the 5-hour allowance (MAX5H) or 85% of the weekly one (MAXWK) is used.
- Cheaper pages: reader A is now Sonnet medium, short cache, no settings loaded (`ocr/run.py` in the OCR branches). Test on 5 pages: reading cost about $0.17 in place of $0.29 a page.
- `scripts/usage/usage.py probe` = official percentages plus this machine's spending at list price. Copy it to /home/user/tools_usage/ in a new container (its log stays out of this public repository).
- First estimate, with the holiday offer (use counts half until 3 January 2027, 16:00 Pacific): a full 5-hour window is about $86 at list price, a week about 7 full windows. Improve it with more measurements.
- The question about page photos went to another rav on 25 December; until he answers the photos stay behind the warning. Ask no one else about it without his word.
- Mechabrim researcher, round 1 done: 38 entries are in his private Google Sheet "Torah World: whom to ask for seforim and shiurim (private)". 8 letters wait as Gmail drafts; they go out from Sunday 27 December, one by one, only after his yes. Mark each one in the sheet (status, date, answer). For the other entries with an address, write drafts the same way.
- OCR queue: Eliyahu Rabbah was taken out on 25 December (typed text is live). Before starting any OCR book, check docs/gaps/unknown_license.json and Sefaria for typed text.
- Waiting for his decision: 108 held books (docs/gaps/REPORT.md, round 3, section 3).
- His priority (25 December, 09:20): more seforim AND shiurim first, above all base seforim with their mefarshim; then more mussar, including this generation's mashgichim. The site has only 34 mussar seforim. Asked for by name: R' Eber (spelling unknown), author of "Yesharim Darchei Hashem" and other mussar, with many shiurim; not found yet.
- Researcher round 2 is in the sheet. Five more letters are Gmail drafts and wait for his yes (Be'er HaParsha, Nefesh Shimshon, B'yam Darkecha, Tiv HaKehillah, Divrei Siach). The letters he approved go out by scheduled tasks on Motzei Shabbat 19:12 (Israel) and 02:14 (America). Bilvavi is on hold: the author's own notice is against using the internet even for Torah.
- HIS STANDING WORD (25 December, 09:25): "no need to ask" before sending permission letters to mechabrim and sites. Each letter is made for its receiver and is true in every detail; not on Shabbat (also not where the receiver lives); offer the version without internet alone, or both, to rabbanim who are against the internet. Fifteen letters go out on Motzei Shabbat 19:12, two to America at 02:14.
- Version without internet: did not exist; being built by session_01HZLToe7sbuCTphMx6bmeKU on claude/offline-version. Letters say "in preparation".

## STATE FOR THE NEXT SESSION OR AFTER A COMPACTION (25 December 2026, 09:35 Israel time) - the newest part of this page wins over older parts

**25 December, 14:15, state before Shabbat:**
- **Corrected live:** 1,047 letters in ordinary words that had been changed as if they were holy Names, and 224 places where a Name was still full (bold signs or a line break between the letters), in 164 seforim. names.py is corrected. Old packs stay in R2; old section files: backup/2026-12-25-words/sections.tgz.
- **Filled live, 19 seforim, about 4.8 million words** (scripts/gaps/fill.py; catalog/zz-zz-filled.json, which overrides the older entries: change those seforim THERE): Mishnah Berurah (now simanim 1-697, also beside the Shulchan Aruch), Arukh HaShulchan (all four parts), Shelah, Tur, Urim VeTumim, Teshuvot Maharam, Teshuvot Bach, Ben Ish Chai (derashot), Kav HaYashar, Shevet Musar, Likutei Moharan (Tinyana), Shulchan Arukh HaRav, Bereshit Rabbah and smaller ones. Undo: delete that catalog file, run merge_catalog.py (packs index of these seforim: the old .bin files are still in R2).
- **Answer from Rav Amram Fried's office (25 December, 14:14):** the gilyonos may be taken from their site gladly; for the other seforim: arrange through extension 950 of the beis hora'ah phone line. First new import after Shabbat: the gilyonos "Azamra LeShimcha" (log the answer as the permission, without private details).
- **An older offline version WAS there:** two public GitHub releases of 14 and 15 December (about 673 MB each, 3 and 4 downloads). The user was right when he said so. After Shabbat: look for full holy Names and wrong words in them, tell the user, and let him decide about taking them down; replace them by the new folders.
- **Holy names, open (25 December, 14:45):** (1) All 42 siddurim, machzorim and haggados live: Elokim and the four-letter Name are changed (the old public offline releases of 14-15 December were made before the change and hold the full names: take them out of view, never delete them). (2) NOT changed in Hebrew anywhere: Adnus (about 2,360 in the liturgy alone), Tzevakos (1,500), the two-letter name (660), some Ekyeh; the counts include some ordinary words. Form: ask the owner, then names.py + convert_move.py over all books. (3) On 25 December 227 section files were corrected by overwriting them, against the owner's rule; one of them (mishnah-zevachim) held a full name. Unchanged copies of all of them: backup/2026-12-25-words/sections.tgz, not to be deleted. From now on only convert_move.py. (4) The full name in the title "Beit Elokim" in the cross references of Berakhot.
- **Researcher 2, part 2:** Ohr LaYesharim (Yerushalmi, CC-BY-NC at Sefaria): look whether every tractate is on the page. To write to: Machon Maaliyot (Yad Peshutah on the Rambam), the publisher of Mishnayot Kehati (contact only second-hand). Put both in the private sheet first.
- **For the OCR list (mussar):** Rav Yerucham Levovitz, Chever Maamarim, Vilna 1939 (he died in 1936): probably free by age; the first form of Daas Chochmah U'Mussar 1-2. HebrewBooks 38055 may not be downloaded by a program: find another library's scan first, look at title page and introduction.
- **Left for Motzei Shabbat:** (a) Likutei Halachot, 2.1 million words: the versions come from orhaganuz.co.il, license unknown; its terms could not be read: read them first. (b) Siddurim (order of the parts needs care), Pardes Rimonim, Tikkunei Zohar, Hafla'ah ShebaArachin, Netivot Olam, Shabbat HaAretz, Ein Ayah (see also the Wikisource copy). (c) Search index for the 164 corrected seforim (only the 19 filled ones were done today). (d) The word "Beit Elokim" stands with the full Name in the cross references (xrefs) of 35 pages of Berakhot: find where these lists are stored and correct them. (e) Run scripts/gaps/coverage.py again. (f) Rebuild the offline folders after all this.

**25 December, 11:00:** 2,521 seforim live after finder round 4 (PROJECT_STATE.md, last entry); search index and ledger run started then: check both.

**25 December, 09:50:** (1) The live catalog gave error 503 at times since the 194 new books (CPU limit). Now `/api/catalog` streams a ready-made file `cache/catalog-<signature>.json`; `scripts/merge_catalog.py` makes it and `upload_pack.py` runs it by itself. After any other change to catalog files run it by hand. (2) Rav Dovid Grossman's daf shiurim stand on 35 masechtos (docs/shiurim/SOURCES.md). The user prefers self-hosting and later searchable transcripts. (3) Slim researcher 2 reported; its 9 finds are in the private sheet, letters not written yet. Update 09:55: letters are drafted for four of them and for Dafyomi.org (scheduled tasks hold the draft ids); left: Daf HaChaim (contact form), Chazarah MP3, Tanach Study Center (check first). Open question to the user: self-hosting 11.6 GB costs about $0.17 a month more (R2 already holds 24.4 GB). Workflow shiurim_probe.yml checks whether the Kesuvos and Erchin files of Dafyomi.org can be reached from GitHub: read its last run. Tavi AI (his own app, session_01HZLToeciCRpCcGEm99FDKx) does not get this work: same plan usage, page-closed mode untested for a day, Shabbat times not exact. (4) The weekly limit resets Monday 04:00 Israel time by the official figure; the user said Monday night.
**Site:** 1,898 books live. License ledger check passed. Search index run 51745979165 was still running: check it (`gh run list`). Undo of today's import: PROJECT_STATE.md, last entry.
**His order now:** 1. more seforim and shiurim, base seforim with mefarshim first; 2. mussar, also of this generation's mashgichim; 3. searchers and importers before OCR.
**His standing words:** publish all good seforim without asking; send permission letters to mechabrim without asking (each made for its receiver, true, never on Shabbat, also not where the receiver lives); the version without internet may be offered alone or together with the site; stop everything on Friday by 15:00.
**OCR:** one thread, `scripts/ocr_threads/thread2.sh jobs3.txt` in the scratchpad (log t3b.log), Baraita at about page 103 of 105, then Mishnat Rabbi Natan, Rishonim on Megillos, R. Yedaiah, Mahari Kurkus. It waits while over 45% of the 5-hour allowance is used and stops at 13:00 UTC on Friday; the shell also ends after 2 hours (about 10:52 Israel time): start it again from the first page that is not final, with a new OCR_DEADLINE after Shabbat. Searcher A was asked whether typed text of these four exists: read its answer BEFORE reading more pages. When Baraita is done: `scripts/ocr_book/publish.sh`.
**Usage meter:** `python3 /home/user/tools_usage/usage.py probe` (copy in scripts/usage). 09:30: 5-hour window 68%, week 28%. First estimate: a 5-hour window is about $86 at list price while the holiday offer runs (until 4 January 02:00 Israel time), about half after it; a week is about 7 windows. The user wants this estimate made more exact: use usage_log.jsonl together with the costs of the other sessions.
**Sessions working for this one**
| Session | Job | Next |
|---|---|---|
| session_01HZLToeQbh3RUZGR5FucBJN | searcher A: missing base seforim, mussar, OCR check, sofer-texts | reports today before 13:00; task Motzei Shabbat 18:00 |
| session_01HZLTognSQ5L6pP4CHhCwfE | searcher B, fresh helper each round | Sunday 05:41 |
| session_01HZLToiQhk5FaEd99CEZw1p | mechabrim researcher | round 4 Motzei Shabbat 20:07 (trig_01F9Aw81oGSE11t6fB1KfyKv; its stored text cannot be changed from here, so the new guide was sent as a message) |
| session_01HZLTodgX7YVKEi3RJ8jEDw | slim researcher 2: base seforim, whole-Shas shiurim | reports today before 13:00 |
| session_01HZLToe7sbuCTphMx6bmeKU | version without internet, branch claude/offline-version | stops 14:30, goes on Motzei Shabbat 18:30 |
Guide for both researchers: docs/outreach/RESEARCH_GUIDE.md. Contacts and the status of every letter: his private Google Sheet "Torah World: whom to ask for seforim and shiurim (private)".
**Letters (Gmail drafts, sent by scheduled tasks of this session):** 15 on Motzei Shabbat 19:12 (trig_01AYKnm1CPhZKWfm6NLd8Xr2), 3 at 19:14 (trig_01FncoCUtjzVEZWHtUZbCumc: Siach Emunah, Rav Efrati, Rav Vaye), 2 to America at 02:14 (trig_018XKFoLtDgywcFrjdVeGwxP). The draft ids stand in the tasks.
**Sent already:** Friedberg, On Your Way (only an automatic answer so far), Rav Amram Fried's office (reminder), and on 25 December the two halacha questions (photos with the Name behind a warning; AI work on Shabbat) to the rav of his family. Until that rav answers: photos stay behind the warning, all work stops for Shabbat.
**Other tasks:** Motzei Shabbat 18:20 check (trig_01XqPFGBU2TNqKkrEyjTTPMb; it still speaks of two OCR threads: one is right).
**Waiting for his decision:** 108 held books (docs/gaps/REPORT.md, round 3, section 3); 75 HaMeshiv books and Gur Aryeh; whether to write the detail sheets for each Hizma area (asked twice, no answer; the walk page's slow tour is fixed).



**25 December, 15:30, importer:** Birkon (Edot HaMizrach) from sofer-texts is live. The 12 Aderet Eliyahu on Nach are held: same text as the live tanakh-dicta-aderet-eliyahu-neviim-ketuvim (details: PROJECT_STATE.md). names.py does not cover, in text imported from outside: the short name after the prefix he, some forms without vowels, the Aramaic form of the Elokim family, and the Name written with two yods (the rules used for the Birkon are in scripts/sofer/import_sofer.py).

**29 December 2026, withdrawn permission:** one publisher took back its permission; its leaflets are off the site, the search and the catalog. The ids stand in R2 config/withdrawn.json: worker/index.js answers 404 for them and the offline build leaves them out. Do not import them again and do not write the name in this repository. Backup and details: private repository, branch backup/site-before-removal-20261229.

**28 December 2026, shiurim:** live: Rabbi Yitzhak Grossman, 929 more items (1,117 recordings) from archive.org, beside perek, parashah, daf, siman and on the Shiurim and download pages. docs/shiurim/SOURCES.md, scripts/shiurim/build_yitzhak.py. Open: 53 items of other uploading accounts (not proven his).

## 30 December 2026: download page and YUTorah links
* `#/download` (public/download.js) lists R2 `offline/list.json` ([{file, v, size, bytes, date}]) and serves `offline/<file>` (worker/download.js). The strict address lists and serves only the strict files. No list: "being prepared".
* public/yutorah.js: links only to YUTorah daf pages (the permission of 27 December). Temurah, Keritot, Meilah, Tamid, Niddah have no link: their page numbers were not verified.
* BHL allowed (29 December) only "הליכות שדה"; nothing imported yet. They were told so, and that each issue will show the name of the beis midrash, the date and a link to their site.
