# The leading session: what it does, and what a script can do in its place
Written by the leading session itself, 28 December 2026, at the owner's request. Script: `scripts/replacement/lead/lead_check.py` (no AI, reads only), test: `test_lead_check.py` beside it. Not compared with any other version yet.

## What it does, how often, and who can do it
| Task | How often | Input | Output | Script or judgment |
|---|---|---|---|---|
| Look which branches hold new work, whether it merges, whether it is clean | every message of a worker, and every 3 hours | branches `claude/*` | list | **script** (`branches`) |
| Private data, holy names, broken JSON or code, changed workflows in that work | every merge | the merged files | list of places, counts only | **script**; what to do about a hit: judgment |
| Read the work itself: is it true, is the license right, is it good for the reader | every merge | texts, sources, pictures | yes, no, corrections | **judgment**. Today this found: a deploy step nobody needed, ten Pesach visuals that should not be shown yet |
| Resolve merge conflicts | about every third merge | two versions | one version | simple ones in PROJECT_STATE.md and HANDOFF.md by rule (keep both); the rest judgment |
| Publish: push to main, put a catalog part into R2, start the search index | 5 to 10 times on a full day | approved branch | live site | mechanical once somebody said yes; the script does **not** do it, on purpose |
| Test the live site after it | every publish | site | works or not | places, catalog, searches: **script** (`live`). Does the page look right: a browser test, then eyes |
| Failed GitHub runs | every 3 hours | GitHub | list | **script** (`actions`); the hourly watchdog already restarts some |
| Give workers jobs, choose the order, replace them | 5 to 10 times a day | goals, state, usage | briefs | judgment; a fixed queue in a file can replace a good part |
| Letters: read answers, write requests and thanks | a few a day | mail | drafts, private log | **judgment**, and the owner's yes before sending. A script may only tell that a new answer came; it belongs in the owner's own mail account, not in this public repository |
| Talk with the owner, keep the state files true | all day | everything | answers, docs/STATE.md | judgment |

## Rough usage
28 December 2026, one very full day: about 47 dollars at list price for the lead alone (a measure, not a bill), 200,000 tokens written, 122 million tokens read again from memory. **Nearly all of it is reading its own memory again at every small message.** The script's run costs nothing and takes 13 seconds.

## What a cheaper lead looks like
1. The script runs every 3 hours (GitHub or the owner's computer) and writes its report. Nothing wrong and nothing waiting: no AI is started.
2. Only when the report shows work waiting, a **fresh** session starts with the report and one branch to judge. It ends after that branch.
3. Workers write into their branch and never message a session with a large memory.
4. The owner sees one list a day: what waits for a yes.

## First run, 28 December 2026, 21:16 UTC
Exit code 1. 2,702 seforim, 6 places and 2 searches right; one failed GitHub run; 10 branches with work, 5 of them with a conflict. The report agreed with what the lead knew, and showed one old branch the lead had forgotten (`claude/importer-aderet-redirect`, waits for the owner).

## Limits
It does not open pages in a browser. It checks 6 places, not all. The names check finds vowelled text surely and unvowelled text only in part. Files over 8 MB are skipped. It cannot know whether a license is real.
