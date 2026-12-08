# OCR workflow v2 (lean, near-zero errors) - design, 2026-12-08

Merges every idea from the OCR sessions: leader + hand-over by file, shared glossary, one page per unit, fresh context,
lean tools, two independent readers + checker on snippets, API/batch option, save after every page, page-by-page
publishing, training data for our own OCR model. Measured numbers are in docs/OCR_AGENT.md and ocr/STATE.md.

## 1. Why v1 was expensive (measured)
- Every chat session / sub-agent turn re-reads its whole context. A sub-agent starts at ~60-100k tokens (system prompt +
  ~70 tool definitions) and every zoomed image stays in it, so cost grows much faster than the work.
  v1 cost ~165k tokens per page (reader A 31k + reader B 48k + checker 85k); the leader session itself reached
  ~450k context and ~$59 list price.
- `claude -p` headless with `--strict-mcp-config --tools Read` starts at ~3.7k tokens and ends after one task.
  Test: 12 printed lines, Opus low = $0.05 list, ~10k tokens. Same quality as a sub-agent reader.
- Conclusion: the leader must stay tiny; all page work runs as short, fresh, tool-less calls driven by a script.

## 2. Engine (no LLM where code can do it)
`ocr/run.py` (to build) is a plain script; the LLM is only called for reading/deciding text. Two backends, same prompts:
- `cli`  : `claude -p --model <m> --effort <e> --strict-mcp-config --tools Read` per unit (uses the plan's usage; no key).
- `api`  : Anthropic Messages API + prompt caching on the fixed instructions/glossary + Batch API (50% off, no plan
           usage). Needs the user's ANTHROPIC_API_KEY (request_credential) - user's decision.
Usage-limit aware: on a 429 the script stops cleanly (state is on disk) and a scheduled wake-up (send_later /
trigger) restarts it after the reset. No session ever "waits".

## 3. Per-page pipeline
| Step | Who | Input | Output |
|---|---|---|---|
| 0 prep | code | scan image | text-area crop, deskew, grayscale, line boxes (lines.py), 3-6 strips of ~8-12 lines at the smallest legible size (x-height ~22-28 px). Image tokens ~ w*h/750, so tight crops + right size = the main compression. |
| 1 read A | Opus low | strips + glossary + last 2 lines of previous page | page text |
| 2 read B | Opus medium | same strips, different strip cut (offset by half a strip) to decorrelate errors | page text |
| 3 diff | code (dualread.py) | A, B | disputes ⟦A‖B⟧ (2-6% of words) |
| 4 snippets | code (snippets.py, to build) | each dispute | word crop: line box + horizontal position from the character offset in the RTL line, ±25% width, 2-3x zoom |
| 5 decide | Opus medium, ONE call per page | all snippet crops + A/B options | choice per snippet: A / B / other / [?] |
| 6 escalate | Opus high, snippet only | snippets still doubtful after 5 | final choice or [?] |
| 7 save | code | page | commit + push immediately (data/ocr_work/<slug>/...) |

Pages whose dispute rate is above ~8% (bad scan, small footnotes) get a full Opus-high read as reader C and a 3-way vote.

## 4. Catching errors both readers share (the residual risk)
- Book-level consistency pass (code, `consistency.py` to build): list words that occur once and are one confusable letter
  (ד/ר, ב/כ, ה/ח/ת, ו/ז, ג/נ, ט/מ, ס/ם) away from a frequent word of the same book, and numbers that break an ascending
  index sequence. Each hit becomes a snippet for step 5.
- Glossary: known readings and print quirks; every decision step appends new ones (file, not chat).
- QA sample: 2% of pages per book get a full independent Opus-high read; the difference to the final text is the book's
  measured error rate (stored, reported honestly, and those pages become the gold evaluation set).
- Machine OCR (djvu) is never shown to readers (it anchors them to its errors); it is only used for page/section mapping.

## 5. Jobs, sessions, coordination ("job hand-out")
- Job queue on disk: `data/ocr_work/<slug>/status.json` = per page state
  todo -> readA -> readB -> merged -> decided -> checked -> published, plus quality and cost. The script picks the next
  pages; parallel runners claim pages by committing the state change (git is the lock; conflicts = retry other page).
- Leader session: thin. Reads ocr/STATE.md, starts/monitors runs, answers the user, decides policy. Fresh leader at
  ~100k tokens; hand-over only through ocr/STATE.md. No page images ever enter the leader's context.
- Runner: a scheduled task (or a fresh short session) runs `ocr/run.py --book <slug> --pages N` and exits.
- Sessions do not chat about words; hard words go to ocr/GLOSSARY.md.
- Optional "OCR boss" session only if coordination grows (user approval first).

## 6. Saving and publishing
- After every page: commit + push the page files (A, B, merged, decisions, final). Nothing only in scratch.
- When all pages of a section are final: assemble.py -> data/ocr_fixes; dispatch the ia_books import every ~5 sections
  (site updates page by page, not per book).

## 7. Model/effort choice (measured, see docs/OCR_AGENT.md)
| Role | Choice | Why |
|---|---|---|
| Reader A | Opus 5.5 low | cheap; error pattern differs from B |
| Reader B | Opus 5.5 medium | best single reader in tests (0.8-1.6% word diff on clean pages) |
| Decider (snippets) | Opus 5.5 medium | small local decisions |
| Escalation / QA sample | Opus 5.5 high | only snippets and 2% of pages |
| Sonnet 5.5 | not used | 3.1-5.4% diffs, letter confusions, even at high effort |
| Haiku 5.5 | to test once on 3 pages | 40x cheaper; untested on old Hebrew print |

Expected cost (estimate, to be measured on the first 5 pages): ~25-40k tokens per page in total (vs ~165k in v1);
via API Batch about $0.10-0.25 per page.

## 8. Training data for our own OCR model (collected automatically)
Stored per book in data/ocr_train/ (images are NOT stored in git; archive.org URLs are stable):
| File | Content | Use |
|---|---|---|
| `<slug>.jsonl` | one line per page: image URL, final text, quality, passes, print type | page-level pairs (exists) |
| `<slug>.lines.jsonl` (to build) | one line per printed line: page, line index, bbox in original scan px, text, source (agreed / decided / escalated), print type (square / rashi / bold-index / latin) | line-level training for Kraken / Tesseract / TrOCR |
| `<slug>.disputes.jsonl` | every A/B disagreement + final reading | hard examples; reader-error statistics |
| `<slug>.readers.jsonl` (to build) | raw A and B texts per page | noisy labels; model comparison |
| `gold/<slug>.jsonl` | QA-sample pages with independent Opus-high reading | held-out evaluation set (character error rate) |
| `ocr/GLOSSARY.md` | lexicon of hard words, abbreviations, print quirks | language-model / post-correction resource |
Model plan: (1) fine-tune Kraken (CPU) on the line pairs per print type; evaluate CER on gold pages vs. djvu OCR and vs.
Claude; (2) with ~2-5k clean pages, fine-tune an open vision-language OCR model on a GPU; (3) use our model as reader A
(near-zero cost) and keep Claude only for disputes - the per-page cost then drops to the decider step.

## 9. Build list (in order)
1. `ocr/run.py` (cli backend first) + `status.json` queue; prompts in `ocr/prompts/`.
2. `snippets.py` (dispute word crops) and the one-call decider.
3. `consistency.py` (book-level suspicious words).
4. `train_export.py` (lines.jsonl, readers.jsonl, gold set).
5. Test on Leket Yosher n13-n22 (already read twice; decide step only) and measure cost/quality; then resume books.
6. `api` backend if the user provides a key.
