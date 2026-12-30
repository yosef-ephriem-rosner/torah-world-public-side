# Workflows and scripts: what runs, and where (30 December 2026)
Rule of the owner: fewer and better scripts, run on GitHub (Actions) or his PC, not in Claude sessions. The site's own code runs on Cloudflare.

## On Cloudflare (the site itself)
| What | Where | Notes |
|---|---|---|
| Main site `torah-world` | Worker `worker/` + static assets `public/` | Site files are static assets (free, not counted in the 100,000 Worker requests a day). The Worker answers only `/api/`, `/img/`, `/offline/`. |
| Strict address `olam-hatorah` | Worker `scripts/strict/worker.js` + static assets `build/strict/public/` | Built by `scripts/strict/build.mjs` at each deploy. |
| AI inside the site | Workers AI | Only shiur transcription (Whisper, on request) and topic search (bge-m3 vectors). English search and the phone line use no AI since 30 December 2026 (word list in `worker/enquery.js`; the phone line reads the nearest sources). |

## On GitHub Actions: runs by itself (8)
| Workflow | When | What |
|---|---|---|
| `deploy.yml` Deploy site | each push to main | deploys both addresses, smoke tests |
| `backup.yml` Nightly backup | daily 02:30 UTC | D1 user data to R2 |
| `ledger.yml` License ledger | daily 03:23 UTC | license check of each sefer |
| `torah_all.yml` Torah scripts | daily 01:17 UTC | tests + auto_prep of up to 3 new works (no AI) |
| `site_check.yml` Site check | every 3 hours; QA crawl weekly (Sunday 00:41 UTC) | smoke test of both addresses, issue if broken, reruns of failed imports; weekly browser QA. Replaces `watchdog.yml` and the daily `qa.yml`. GitHub often skips scheduled runs: expect a few runs a day, not 8. |
| `source_crawler.yml` Source crawler | weekly, Tuesday | looks for new free seforim sites |
| `toras_avigdor_weekly.yml` | Wednesday, retries Thursday and Friday | weekly booklets by script |
| `wake.yml` Wake | every 3 hours | scripts look for work; a small Claude session runs only if the secret `CLAUDE_CODE_OAUTH_TOKEN` is set (it is not) |

## On GitHub Actions: by hand (Actions page > Run workflow) (12)
`search_index.yml` (text search index, after new books), `import_all.yml` (Sefaria books), `import_more_b.yml` (Midrash, Halacha), `import_wikisource.yml`, `ia_books.yml` (archive.org books), `layouts.yml` (page layouts after a new Gemara book), `links_all.yml`, `clauses.yml`, `scans.yml` (Vilna page scans), `topics.yml`, `shiurim_discover.yml`, `wikisource_discover.yml`.

## Removed or archived on 30 December 2026 (13)
- Removed (never run, replaced, or one-off checks of old branches): `links.yml` (replaced by `links_all.yml`), `auto_prep.yml` (runs inside `torah_all.yml`), `ocr_prepare.yml` (never run), `ws_probe.yml` (one-off, failed 7 Dec), `compare_scripts.yml` and `importer5.yml` (one-offs of 28 Dec; they still run from their own branches if those are pushed again).
- Merged: `watchdog.yml` + `qa.yml` into `site_check.yml`.
- Archived (done imports, can be brought back): see `.github/workflow-archive/README.md`.
- `scripts/embed.py` and `worker/assets.js` removed: static assets replace them.

## Script folders
Workflows call: `import_*.py`, `upload_*.py`, `build_*.py`, `links/`, `ledger/`, `ia/`, `wikisource/`, `topics/`, `scans/`, `clauses/`, `gilyonos/`, `wake/`, `strict/`, `sources/`, `shiurim/`, `replacement/` (lead check), `ai/qa_crawl.js` (QA, no AI despite the folder name), `smoke.sh`.
Tools run by hand when needed (no schedule): `divine_name/` (holy-name run), `gaps/`, `sofer/`, `dicta/`, `pninim/`, `tie/`, `authors/`, `checklist/`, `visuals/`, `outreach/`, `audit_licenses.py`, `merge_catalog.py`, `altbase.py`, `sefaria_gap.py`, `publish_catalog.py`, `build_hier.py`, `precompute_layouts.js`.
Paused by the owner (25 December): OCR (`ocr/`, `ocr_agent/`, `ocr_book/`, `ocr_threads/`).
Old first-prototype tools, kept for history: `fetch.py`, `build_sql.py`, `upload_r2.sh`, `content_c_families.py`, `content_d_families.py`.

## Running a script on the PC (Windows 11) instead of a Claude session
Long runs that used to run in a Claude container (the holy-name run, OCR, big imports) can run on the PC:
1. Install Git and Python 3.12, then `git clone https://github.com/yosef-ephriem-rosner/torah-world-public-side`. Most scripts need only the standard library; a script that needs a package says so in its first lines.
2. For scripts that write to R2: set `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` in the PowerShell window (`$env:CLOUDFLARE_API_TOKEN="..."`), never in a file.
3. Run it as written in its first lines, e.g. `python scripts\divine_name\convert_move.py --help`. Most scripts remember what is finished and can be started again.
