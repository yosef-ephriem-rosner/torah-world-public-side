# Scripts in place of sessions: comparison, 28 December 2026
Test: `scripts/replacement/compare/planted.py` plants 21 known faults and looks which script finds them.

| Script | Does | Does not | Test |
|---|---|---|---|
| `scripts/auto_prep.py` | prepares and checks new Wikisource works; uploads only works that are named | decide whether an unknown author is acceptable; other sites | first version missed empty sections and contact details and stopped on broken JSON; repaired |
| `scripts/lead_check.py` (lead 3's script, enlarged) | site, 26 places, license ledger, failed runs, every waiting branch: does it merge, private data, holy names, broken files, faults in texts | merge, publish, judge the content | lead 3's version showed conflicts that do not exist in a partial clone and saw no license or author faults; repaired |
| `scripts/replacement/importer4/run.py`, workflow "Importer 4" | leaflets of Machon Hilchata from the open Drive links: download, build, check; uploads only with --publish | read the samples | built the same 24 leaflets as the AI session (2 of them differ by 0.1% in the text check), and 171, 182 and 407, which were too large for the Drive connector; 27 in 6 minutes |
| `scripts/replacement/importer5/run.py`, workflow "Importer 5" | shiurim of Rabbi Yitzhak Grossman from archive.org | new spellings, other accounts, licenses that are not CC | from nothing it made exactly the files of the AI session: 929 items, 1,117 recordings, 601 beside a page; 30 sound files tried, all answered; 22 minutes. The first test failed after 40 minutes, because the site refuses Python's own name; repaired |

Together the first two find all 21 planted faults and stay silent on a clean text. No script replaces: reading a license, reading samples, letters, visuals, merge conflicts.
