# OCR work - state file (the leader session keeps this current; continuation sessions start here)

Leader session: session_01HZLToeW8ZdKJDyyaNy41GP ("Torah World: OCR leader v2", started 2026-12-08). Old leader session_01HZLToeocHgoimaKNZQ6dHN is retired.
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
