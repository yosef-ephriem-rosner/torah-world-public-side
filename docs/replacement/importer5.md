# importer5: shiurim of Rabbi Yitzhak Grossman beside the right place

## What the job is
List the archive.org account, keep only Creative Commons items proven to be his, place each by its own title, show them beside the sefer, on the Shiurim page and in the mass download, note the licenses.

| | |
|---|---|
| Inputs | archive.org search and item records (creator exactly "Yitzhak"); his two feeds on feeds.transistor.fm; the live /api/catalog |
| Outputs | public/yg/, docs/shiurim/yitzhak_grossman.json; hand-written once: public/yg.js, lines in app.js, index.html, sw.js, shiurim-dl.js, docs/shiurim/SOURCES.md |
| Replacement | `python3 scripts/replacement/importer5/run.py CACHE_DIR [--refresh] [--heads]`; uploads nothing |
| Time | records: about 45 minutes for 1,148 items, one request at a time; build: under a minute |
| AI usage | one session, about one hour wall time, mostly waiting; tokens not measured |

## Needs judgment (a script does not decide these)
1. New spellings of a parashah or masechta in a title (the script prints candidates).
2. Whether an uploading account other than the proven one is his (53 items wait).
3. Whether a license that is not CC (Public Domain Mark, 3 items) may be used.
4. Halachos of the Daf titles in a new form (not to be taken twice).
5. Looking at the pages at 390 and 1200 px, Hebrew and English, after a change of the code.

## Handover (28 December 2026)
* State: finished, tested locally, not in main, not live. 929 items, 1,117 recordings, 601 beside a page.
* Stopped at: nothing half done; paused on the owner's instruction, passed on by the session "Session and cloud limits".
* Open: the 53 items of 4 other uploading accounts; the 3 Public Domain Mark items; merge to main; no audio was listened to; a full mass download was not run.
* Branches: the work is on claude/grossman-shiurim. The requested branch claude/replacement-importer5 was not made: this session may push only to claude/grossman-shiurim without the owner's own yes.
* Not used: claude/youthful-gates-7v1g1k.
