# OCR work - state file (the leader session keeps this current; continuation sessions start here)

Leader session: session_01HZLTohfF5XkfjJVBinA1oC ("OCR leader v3", started 2026-12-08). Retired: session_01HZLToeW8ZdKJDyyaNy41GP (v2), session_01HZLToeocHgoimaKNZQ6dHN (v1).
Leader commits while a runner is active: use a separate git worktree (never the runner checkout).
Rules: docs/OCR_AGENT.md. Glossary: ocr/GLOSSARY.md. Tools: scripts/ocr_agent/README.md.

## Workflow
CURRENT DESIGN: ocr/WORKFLOW.md (v2, 2026-12-08) - lean script-driven pipeline; it replaces the list below where they differ.

### v1 (adopted 2026-12-07)
1. One page per unit of work. Input: page image + ocr/GLOSSARY.md + last ~2 printed lines of the previous page. Nothing else.
2. Two independent readers per page (tested best pair: Opus low + Opus medium; Sonnet medium/high scored worse).
3. scripts/ocr_agent/dualread.py merge -> the checker (Opus high) resolves only the ⟦A‖B⟧ disputes on tight crops.
4. dualread.py log -> data/ocr_train/<slug>.disputes.jsonl; assemble.py -> data/ocr_fixes + data/ocr_train/<slug>.jsonl.
5. Hard words found -> append to ocr/GLOSSARY.md (this is how sessions share them).
6. SAVE AFTER EVERY PAGE (user rule, 2026-12-08): as soon as a page file exists (reading A, B, merged or checked), copy it to
   data/ocr_work/<slug>/ and commit + push to main (git pull --rebase first). Nothing may live only in a scratch dir.
   Assemble + push sections as soon as their pages are checked; dispatch the ia_books workflow after each batch of sections
   (not only when the whole book is done), so the site updates page by page.
7. Start a fresh continuation session at about 100k tokens; hand over ONLY through this file (progress + open questions).
8. Keep context lean: load only the files above; add tools only when needed. Max 2-4 parallel readers (6 hit the 5-hour usage limit).
9. Planned: run readers through the Anthropic API from a script (prompt caching on glossary/instructions, Batch API at 50% off,
   no chat usage limit). Needs the user's decision and an ANTHROPIC_API_KEY (via request_credential) - OPEN QUESTION.

## v2 status (2026-12-08)
Built: ocr/run.py (cli backend, status.json queue, --push saves every page), ocr/prompts/{read,decide}.txt,
scripts/ocr_agent/{snippets,consistency,train_export,splitpos}.py. API backend NOT built (needs user's key + decision).
Measured (Leket Yosher, list prices, plan usage via claude -p):
- decide+escalate only, n13-n22: $2.07 for 10 pages ($0.13-0.30/page, 31-48k tokens); 148 disputes, 101 escalated,
  24 changed by Opus high, 85 still "unsure" (mostly ג/נ identical in the bold font + 927 px scan: real ambiguity).
- full v2 pipeline n28-n29: $0.36 and $0.57 per page (69k / 89k tokens). n30-n32: first run wasted (bug: 927 px images
  -> thumbnails; fixed in prep: upscale to 3360 px; readers correctly refused to guess).
- Tesseract 5 heb on n23-n27: 38-57% words wrong vs checked text (Opus low 2.4-6%, Opus medium 1.7-2.7%): useless here.
Known issues: run.py runner and manual commits in the same checkout collide (don't commit by hand while a run is active);
dualread splits a moved word into two disputes (e.g. "110"/"" + ""/"110"); decider "sure" flag over-fires on this scan.
Done 2026-12-08: n13-n22 final (decider), n23-n27 from v1 checker; sections 0006-0020 assembled, pushed, import dispatched.
n28-n32 read+decided+escalated by v2 (full pipeline ~$0.36-0.57/page clean, 69-90k tokens) - NOT yet final/assembled
(sections 0021+ also need pages after n32). Spot check of 10 decisions: 7 right, 1 wrong (n19 #10 "1)" is printed "ו)"),
2 undecidable from the scan.
n28-n32 final (pages/) too; not yet assembled (section 0021 = n28-n30 pre, see spec.json).

## Decisions 2026-12-08 (user: "do whatever you think")
- Whole books: GO. Use the SUBSCRIPTION (claude -p, cli backend) - user: within the weekly/5-hour limits it is far
  cheaper than the API. No API backend unless the limits make the work too slow (ask first).
- No Opus-high escalation: `run.py <slug> auto <pages> --push` (prep, readA, readB, merge, decide, final per page).
- On a usage limit the runner exits with code 3: schedule a wake-up (send_later) after the reset; never wait in a loop.
- Never commit by hand while a runner is active (same checkout); the runner pulls with --autostash.
- Assemble + push sections as their pages become final (splitpos.py --write first), dispatch import every ~5 sections.
- Open improvements: dualread splits a moved word into two disputes; look for a higher-resolution Leket Yosher scan.

## v3 log (leader session_01HZLTohfF5XkfjJVBinA1oC)
- Fixed: snippets.rows_from_ink treated black scan borders as ink (n30: 1 row instead of 49) -> decider snippets and
  splitpos were wrong on such pages; borders are now blanked. splitpos scales djvu coords to the enlarged image.
- Section 0021 assembled (split n30 before "ח״ב סי׳ כ״ו דבמקום"). Leket Yosher has 366 scan pages (n0-n365), 152 sections.
- n33, n34 final ($0.46, $0.40; dispute rate n34 1.7%). PAUSED BY THE USER 2026-12-08 after n34 ("pause all ocr work
  after the parts in progress"). Resume only when the user says so: `python3 ocr/run.py leket-yosher auto 35-365 --push`.
  Next section to assemble: 0022 (n30 post, n31, n32, n33 pre) - needs splitpos.py --write on n33 first.
- Runner gap: git_save commits only data/ocr_work/<slug>; data/ocr_train/<slug>.disputes.jsonl must be committed by hand.
- dualread.py: a moved word is now one non-dispute (was delete+insert = 2 disputes).
- Higher-resolution Leket Yosher scan: searched once (archive.org, web): none found; NLI + HebrewBooks block scripted
  access (403), so they are unchecked - the user could look there in a browser.
- Book 2/3 archive ids (from ia_books run logs): rashba-meyuchasot-laramban = teshuvotharashba00adreuoft
  ("Teshuvot HaRashba attributed to the Ramban (1883)", "תשובות הרשב״א המיוחסות להרמב״ן", responsa/Responsa; djvu.txt has
  no \f breaks, 142 pages); kovetz-teshuvot-harambam = ovetsteshuvothar008800 ("Kovetz Teshuvot HaRambam (1859)",
  "קובץ תשובות הרמב״ם ואיגרותיו", responsa/Responsa; 308 pages). docs/ia/unsure/ is NOT in git; map.py/spec.py not run yet.
- Site QA: low session session_01HZLTohYVXKqsk8wswMAFsX stopped (user); continued by session_01HZLToftbSt9ETwdQkTHKyN (Sonnet 5.5 medium), report in
  docs/reports/site_qa.md; told not to touch OCR files.

## Progress
| Book | slug | Status |
|---|---|---|
| 1 | teshuvot-geonim-kadmonim | done, published |
| 4 | leket-yosher | sections 1-5 pushed. n13-n27 read by A and B; n23-n27 checked; n13-n22 check unfinished (see data/ocr_work/leket-yosher/README.md). PAUSED by the user 2026-12-08 |
| 2 | rashba-meyuchasot-laramban | not started (154 sections) |
| 3 | kovetz-teshuvot-harambam | not started (197 unsure of 218) |

## Open questions
- API/batch path (item 9): user decision + key.
- Leket Yosher is the 1904 edition (not pre-1900); public domain in the US.

## Next (when the user un-pauses)
Build list in ocr/WORKFLOW.md section 9, in a FRESH session (this leader's context is ~450k tokens: too expensive to continue).

## 2026-12-25 (user un-paused the OCR work)
- Models: the runner asks for `opus`, which always means the newest Opus. Checked 2026-12-24: it answers as claude-opus-5-6. The table in
  WORKFLOW.md section 7 was measured with 5.5, so pages n23-n27 (already checked) are re-read first as an accuracy test.
- The runner now pushes its own work branch, never main (a push to main redeploys the live site). Decisions record the model that answered.
- One checkout per book: status.json is not safe for two runners in the same checkout.
- PRIORITY (user, 2026-12-25): image-to-text goes first to seforim the site does NOT have that are base seforim or mefarshim on them: Tanakh, Mishnah, Gemara,
  Yerushalmi, Tosefta, Midrashim and every sefer from the time of the Tannaim and Amoraim with its commentaries, Tur, Shulchan Aruch, Rambam, Rif.
  Queue: data/checklist/ocr_queue.json (branch claude/seforim-checklist). Leket Yosher and the other two responsa books wait.
- Accuracy test of claude-opus-5-6 (2026-12-25): on n25 the final text differs from the old checked text in 7 words; all 7 were compared with the scan by eye and
  the NEW reading is right each time (e.g. גידעמאנן, not נידעמאנן). So checked/n25 has 7 errors and the old "0.8-1.6%" figures were measured against an imperfect
  reference. A and B now disagree on 1-2% of words (before: 2-6%), about 53k tokens / $0.27 per page (before 69-90k). n23 also differs mostly on the same letters
  (ג/נ, ד/ר), not adjudicated word by word. Pages n24, n26, n27 were not finished.
- Session rules of the owner add a "Reply #N" line to every answer; run.py removes it (clean_reply) and refuses a page that still has it.
