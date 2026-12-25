# Our own Hebrew OCR model

Goal (owner, 25 December 2026): later a model of our own that reads old Hebrew print by itself. Every page that Claude reads now also saves what that model will need.

## What is saved for every finished page (`ocr/run.py ... auto` does it by itself)
| File in data/ocr_train | Holds | Used for |
|---|---|---|
| `<slug>.pages.jsonl` | whole page text, picture address, picture size and checksum, print type, quality, doubtful and unreadable words, which model read it, split | tuning a vision-language model |
| `<slug>.lines.jsonl` | every printed line: text, its box in the picture, whether the box is sure, doubtful words, words to mask | Kraken / Tesseract / TrOCR |
| `<slug>.readers.jsonl` | the two raw readings before correction | learning which letters get mixed up |
| `<slug>.disputes.jsonl` | every disagreement, its place and the decision | hard examples |
| `gold/<slug>.jsonl` | test pages with an independent third reading | honest measurement |

* **Split by page number, fixed for ever:** pages ending in 0 = test, in 5 = choosing between models, the rest = training. A test page is never trained on.
* **Holy names** are never written out in these files. The print has them in full, so such words are listed in `mask_words`, and those lines are left out of training. The model therefore never learns to write them; its output must still go through `scripts/divine_name`.
* `checked_by_person` is false everywhere. Before trusting a result, a person should check at least 20 test pages letter by letter: two readings by the same model can share a mistake.

## Build the set
`python3 scripts/ocr/build_dataset.py --out ds` -> line pictures with their text, and page files in the question-and-answer form that open vision-language models take. `ds/report.json` says what was left out and why.

## Steps to the model
1. **300 or more pages for each kind of print** (square letters, Rashi script, small notes). Until then keep reading different kinds of books, not 1,000 pages of one book.
2. First model: Kraken or Tesseract on the line pictures (an ordinary computer is enough). Measure with `scripts/ocr/cer.py` on the test pages.
3. With 2,000 to 5,000 pages: tune an open vision-language OCR model on a rented graphics card with the page files.
4. Use it for the first reading only when its mistakes on test pages are close to Claude's; Claude then checks only what the model is unsure of.

## A second, large source without any AI reading
The site has photos of 5,347 pages of the Shas and the text of the Gemara, Rashi and Tosafot for each. Matching them line by line (linecut.py and the text) would give far more training lines than we can read with Claude, in square letters and in Rashi script. Use the Gemara text without the Steinsaltz edition (`altbase/`), because that one is non-commercial only. Not built yet.

## Rights
* Pictures and old texts: public domain (each record names the source).
* **No model is trained on Claude's readings before Anthropic gives written permission.** Its page (https://support.claude.com/en/articles/12326764, read in full on 25 December 2026) says: "We prohibit customers from using our services to train or develop AI models without our written permission." It allows specialised tools that do not compete, such as information extraction, but lists "Using Outputs as training targets for models" as forbidden, and a page text read by Claude is exactly such a target. That the tool is free does not change this: the page speaks of competing, not of price.
* Reading seforim for the site is a normal use and needs no permission. `made_by` in every record shows what came from Claude, so those pages can be left out.
* **Training that needs no permission from Anthropic:** pictures with texts that did not come from Claude: the Shas photos with the texts the site already has, open data sets, and pages typed or corrected letter by letter by people.

## Handwriting
The owner wants a free public tool: handwritten chiddushei Torah to text. Printed pages do not teach a model handwriting; it needs handwritten pages with their text, from many writers who agreed to it (`train_ok` in the site's upload form). The best source is the writers themselves: each one corrects the text of his own page, and says yes to its use.
