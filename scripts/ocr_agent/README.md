# OCR re-read helper tools (see docs/OCR_AGENT.md)

Work dir per book: `<bookdir>` holding `djvu.txt`, `djvu.xml` (from archive.org `<id>_djvu.txt/.xml`), `pages/n<k>.txt`, `pages_meta.json`.
Run every script with `python3 -I scripts/ocr_agent/<x>.py ...` from inside `<bookdir>` (paths are relative).

1. `map.py djvu.txt djvu.xml map.json` - maps import_ia.py sections to scan pages. Needed when the djvu.txt has no \f page breaks
   (import_ia then cuts 45-line pseudo-pages, 3 per section). Output: from/to = (page, line-in-page).
2. `spec.py .` -> spec.json: per section, a list of [page, all|pre|post].
3. `prep.py . <archive_id> <k> 2 [--ocr]` - downloads page/n<k>_w2400.jpg into img/, makes 2 horizontal crops (img/n<k>_0.jpg, _1.jpg), and with --ocr prints the djvu lines with their indexes.
4. `zoom.py img/n<k>.jpg out.jpg y0 y1 [x0 x1]` - zoomed crop (fractions) for pass-2 checks of doubtful words.
5. Transcribe each page to `pages/n<k>.txt` (one printed line per line). On a page shared by two sections put a line `|SPLIT|`
   exactly where the section boundary falls (the djvu line index `a` from map.json `from` of the later section: the split goes before printed line a).
   CHECK the split with the difflib check (see the commit history: compare dl[a] to the line after |SPLIT|). I made off-by-one errors here; they were fixed later.
6. `pages_meta.json` = {"<k>": {"quality":0.93,"passes":2,"print":"square|mixed|latin|blank"}}.
7. `assemble.py . <slug> <archive_id> <repo_root> 0001,0002,...` - writes data/ocr_fixes/<slug>/<sec>.json and rebuilds data/ocr_train/<slug>.jsonl from all pages.

data/ocr_work/<slug>/ keeps pages/, meta, spec, map so the work can continue in another session.

## Added by the second session
- `zl.py <bookdir> <k> <line_from> <line_to> <out.jpg> [x0 x1]` - crops djvu lines (by their xml coordinates) from img/n<k>.jpg.
  Use it to see WHERE djvu line `a` is printed when the djvu text is useless (e.g. Leket Yosher: Google scan, Latin-script garbage OCR).
- assemble.py now accepts several `|SPLIT|` lines on one page (index pages cut into 2-3 sections); it then needs map.json.
- Two-column pages: djvu line order is not always the reading order (sometimes left column first). Transcribe in reading
  order (right column, then left) and put `|SPLIT|` before the printed line on which djvu line `a` sits (check with zl.py).
  Each section then stays contiguous in reading order; the total text is unchanged.
- Leket Yosher index pages: the bold digits 3/8 and 5/6 look alike at scan resolution. Where an entry's page numbers are
  ascending, the order decides; a lone ambiguous number is typed as it looks. Those pages are rated 0.84-0.86.
- `lines.py <img> [outprefix i,j]` - finds printed lines by ink projection; lists them, or crops the listed ones (for checking disputed words).
- `dualread.py merge|log` - two-reader workflow (see ocr/STATE.md and docs/OCR_AGENT.md).

## v2 tools (2026-12-08, leader session_01HZLToeW8ZdKJDyyaNy41GP) - driven by ocr/run.py
- `snippets.py merged.txt page.jpg djvu.xml k outdir` - crops every ⟦A‖B⟧ dispute (row +-1 row, ~1000 px wide, letters ~30 px)
  onto numbered sheets <= 1.15 MP + snippets.json. Rows/words by ink projection (column-aware), aligned to text lines by word counts.
- `splitpos.py bookdir djvu.xml imgdir k [--write]` - places |SPLIT| from map.json using the djvu line's position on the scan.
- `consistency.py bookdir` - book-level rare-word / confusable-letter and number-order check (errors both readers share).
- `train_export.py slug` - data/ocr_train/<slug>.lines.jsonl (line boxes), .readers.jsonl, gold/<slug>.jsonl.
- `ocr/run.py` - job runner: init/prep/readA/readB/merge/decide/escalate/final/status, `--push` saves after every page.
