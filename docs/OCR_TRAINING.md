# Our own Hebrew OCR model

1. Data: the Opus OCR session (docs/OCR_AGENT.md) writes `data/ocr_train/<book>.jsonl` (page image URL + corrected text + quality).
2. Prepare: workflow **OCR training data** (`scripts/ocr/prepare_lines.py`) cuts each page into line images with line-projection segmentation and pairs them with the corrected lines. A page is used only if detected line count == corrected line count and quality >= 0.93 with no `[?]`; everything else is skipped and counted in `report.json` (check the skip rate; if most pages skip, improve segmentation or have the agent store line breaks that match the print).
3. Train (first model, CPU): download the `ocr-lines` artifact, then either
   - Tesseract: `tesstrain` with `MODEL_NAME=heb_tw START_MODEL=heb` on the train folder; or
   - Kraken: `ketos train -f path -d cpu -i heb.mlmodel ...` on the same pairs.
   Aim for 300+ pages of the print style you care about (square vs Rashi script separately).
4. Evaluate: run the model on `ocr_data/eval/*.png`, then `python3 scripts/ocr/cer.py ocr_data/eval predictions/` and compare with stock Tesseract and with Claude on the same lines. Use it for bulk OCR only if CER is acceptable; keep Claude for low-confidence sections.
5. Later: with 2-5k clean pages, fine-tune an open vision-language OCR model on a GPU using the full-page JSONL directly.
Tested so far: line segmentation on a real archive.org page found 36 line bands; no model has been trained yet (waiting for corrected pages).
