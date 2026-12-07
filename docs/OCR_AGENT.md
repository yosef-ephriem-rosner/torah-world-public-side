# Re-reading OCR with Claude (archive.org book scans)

Machine OCR of old Hebrew print is often poor. Every imported scan has per-section `quality` (share of clean Hebrew words); sections < 0.88 are listed in `manifest.unsure` (R2) and `docs/ia/unsure/<slug>.json`.

Agent (scheduled Claude Code task, **Opus, effort high**) prompt:
> For book `<slug>` (archive.org id in the unsure file): for each unsure section, download the page images (`https://archive.org/download/<id>/page/n<k>_w1000.jpg`, k = scan page - 1, or use the `_jp2.zip`), read them, and type the text exactly (keep line order; nikud only if printed). Pass 1: transcribe. Pass 2: compare with the machine OCR and re-check every word that differs or looks doubtful; for sections you still judge unsure (smudges, abbreviations, rare words) do a pass 3 on just those lines. Write `data/ocr_fixes/<slug>/<sec>.json` = `{"segments":[lines...],"quality":0-1 (your honest estimate),"passes":N,"model":"Claude Opus (high effort)"}`; set quality < 0.9 if unsure so it stays listed. Commit to main, then run workflow "Import archive.org book" with the same id/slug (it merges the fixes).
Never invent text for illegible words: write `[?]`.
