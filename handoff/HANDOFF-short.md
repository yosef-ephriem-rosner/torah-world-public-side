# Handoff, short: importer5 (shiurim of Rabbi Yitzhak Grossman). 28 December 2026
Session: session_01HZLToi66Z8Jni6ejC1EwyX (state: paused)

**Goal:** put his recorded shiurim, other than Halachos of the Daf, beside the right place on the site, as links to archive.org.

**Done** (branch claude/grossman-shiurim; not in main, not live):
* dec1c1f: 929 items, 1,117 recordings, 601 beside a page, all on the Shiurim page and in mass download.
* aebf59c: docs/replacement/importer5.md and scripts/replacement/importer5/run.py (uploads nothing; reproduced the committed output).

**In progress:** nothing. Next step only after the owner's answer.

**Open questions for the owner**
1. Also push the description and script to a new branch claude/replacement-importer5? (asked, not answered)
2. 53 items from 4 other uploading accounts: not proven his, left out.
3. 3 items marked Public Domain Mark (not a CC license), left out.
4. Merge to main?

**Run again:** `python3 scripts/replacement/importer5/run.py CACHE_DIR --refresh` (CACHE_DIR outside the repository; about 45 minutes with an empty cache)
**Setup needed:** none beyond python3, node, Playwright (preinstalled). No keys or logins.
**More:** HANDOFF-full.md, DECISIONS.md.
