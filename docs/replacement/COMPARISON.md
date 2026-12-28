# Scripts in place of sessions: comparison, 28 December 2026
Test: `scripts/replacement/compare/planted.py` on branch claude/youthful-gates-7v1g1k plants 21 known faults and looks which script finds them.

| Script | Does | Does not | Test |
|---|---|---|---|
| `scripts/auto_prep.py` | prepares and checks new Wikisource works; uploads only works that are named | decide whether an unknown author is acceptable; other sites | first version missed empty sections and contact details and stopped on broken JSON; repaired |
| `scripts/lead_check.py` (lead 3's script, enlarged) | site, 26 places, license ledger, failed runs, every waiting branch: does it merge, private data, holy names, broken files, faults in texts | merge, publish, judge the content | lead 3's version showed conflicts that do not exist in a partial clone and saw no license or author faults; repaired |
| `scripts/replacement/importer4/run.py` (work branch) | leaflets of Machon Hilchata from the open Drive links: download, build, check; uploads only with --publish | read the samples | see the run "Importer 4" |
| `scripts/replacement/importer5/run.py` (branch claude/grossman-shiurim) | shiurim of Rabbi Yitzhak Grossman from archive.org | new spellings, other accounts, licenses that are not CC | see the run "Compare the replacement scripts" |

Together the first two find all 21 planted faults and stay silent on a clean text. No script replaces: reading a license, reading samples, letters, visuals, merge conflicts.
