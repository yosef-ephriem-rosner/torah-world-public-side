# Re-reading OCR with Claude (archive.org book scans)

Machine OCR of old Hebrew print is often poor. Every imported scan has per-section `quality` (share of clean Hebrew words); sections < 0.88 are listed in `manifest.unsure` (R2) and `docs/ia/unsure/<slug>.json`.

Agent (scheduled Claude Code task, **Opus, effort high**) prompt:
> For book `<slug>` (archive.org id in the unsure file): for each unsure section, download the page images (`https://archive.org/download/<id>/page/n<k>_w1000.jpg`, k = scan page - 1, or use the `_jp2.zip`), read them, and type the text exactly (keep line order; nikud only if printed). Pass 1: transcribe. Pass 2: compare with the machine OCR and re-check every word that differs or looks doubtful; for sections you still judge unsure (smudges, abbreviations, rare words) do a pass 3 on just those lines. Write `data/ocr_fixes/<slug>/<sec>.json` = `{"segments":[lines...],"quality":0-1 (your honest estimate),"passes":N,"model":"Claude Opus (high effort)"}`; set quality < 0.9 if unsure so it stays listed. Commit to main, then run workflow "Import archive.org book" with the same id/slug (it merges the fixes).
Never invent text for illegible words: write `[?]`.

## Training data for our own OCR model (later replaces Opus)
Every page the agent corrects becomes a training pair. For each fixed section the agent also appends one JSON line per scanned page to `data/ocr_train/<slug>.jsonl`:
`{"archive_id":"...","page":N,"image_url":"https://archive.org/download/<id>/page/n<N>_w1500.jpg","text":"<final corrected text of that page>","quality":0.97,"passes":2,"print":"rashi|square|mixed"}`
(no images are stored in git; they are fetched from archive.org at training time).
Plan for the model: (1) cheap first: fine-tune **Kraken** or **Tesseract (heb)** on these pairs (CPU, Hebrew square + Rashi script); (2) later, if we want near-Claude accuracy: fine-tune an open vision-language OCR model (e.g. Qwen2-VL / TrOCR) on a GPU with the same JSONL (needs ~2-5k clean pages). Claude cannot train a model inside a session; this dataset is what makes it possible. Evaluate against held-out pages the agent corrected (character error rate) before trusting it.

## Workflow (from 2026-12-07): two independent readers + one checker
Tested on 3 pages (2 clean 1848 pages, 1 low-resolution 1904 page with footnotes), scored against a checked reference:

| Reader | Words differing from the checked text (n128 / n129 / n100) |
|---|---|
| Opus, high effort (main session) | made 4 errors on n128-129: typed the expected word instead of the printed one |
| Opus, medium | 1.6% / 0.8% / 2.7% |
| Opus, low | 3.0% / 1.1% / 1.4% |
| Sonnet, medium | 3.7% / 3.6% / 5.4% (real letter confusions: ד/ר, ב/כ, מ/ט) - not used |

Every reader makes some errors, but different readers make *different* errors, so:
1. Two sub-agents read the same pages independently (Opus low + Opus medium), each with the rule
   "type the printed letters, never the expected word; illegible = [?]". They write `pages_A/n<k>.txt`, `pages_B/n<k>.txt`.
2. `dualread.py merge A B OUT` marks every disagreement as ⟦A‖B⟧ (about 2-4% of words).
3. The checker (main session, Opus high) resolves each ⟦..⟧ on a tight zoomed crop and writes `pages/n<k>.txt`.
   Words both readers agree on are not re-checked (residual risk: errors both share).
4. `dualread.py log ...` appends each dispute and its final reading to `data/ocr_train/<slug>.disputes.jsonl`
   (evaluation data for a future OCR model), next to the page-level training file.
5. Quality per page: 0.97 if <2% disputes and all resolved clearly; lower when disputes stay doubtful; [?] counts as an error.
The checker's own context stays small (it reads disputes, not whole pages), which is what makes 300+ page books possible.
