# AI connections (links session B) — method and measured precision

Branch `ai-links-work`. Code: `scripts/ai/` (`fetch_corpus.py`, `hebnlp.py`, `pasuk.py`, `halakha.py`, `dedupe.py`, `approve.py`, `publish.py`, `run_all.sh`, workflow `.github/workflows/ai_links.yml`).
Data: only the site's own R2 sections (Sefaria export), read through the public `/api/section`. No scraping, no external text, no API key.
All published links: `type: "suggested"`, `source: "model"`, `review: "unreviewed"`, extra field `kind`, `confidence` 0.68-0.88 (UI hides < 0.6).
Both directions: `links/` of the source book and `linksin/` of the target book (same pack format as the base pipeline; AI links are re-mergeable, see "Re-merge").

## Method (deterministic candidates, judged thresholds)
Text -> no nikud/tags/punctuation, final letters unified, one prefix letter (ו ה ב ל מ ש כ ד) stripped, ה׳ = יהוה (also with prefixes; the old string-match misses `לה׳`, `בה׳`).
| kind | candidate generator | publish rule |
|---|---|---|
| `pasuk` — paraphrased/split pasuk references (Bavli, Mishnah, Mishneh Torah, Shulchan Arukh, Tur -> any Tanakh verse) | all verse words (minus the 120 most common) matched in a segment window, order-free, gaps allowed; idf coverage of the verse >= 0.75, >= 4 matched key words, window <= 2.2x words + 4; identical wording in several verses (e.g. Numbers 7) kept only if one verse is clearly best | `nmatch >= 4`; conf 0.85 if full coverage + an introducer word (שנאמר/דכתיב...) else 0.75 |
| `halakha-gemara` — Bavli segment <-> Mishneh Torah halakhah / Shulchan Arukh seif / Tur | idf-weighted cosine of rare shared stems (stop = 250 most common, df <= 150), **mutual nearest neighbour** (each side in the other's top 2) | cos >= 0.22 and >= 5 shared rare stems; conf 0.88 (cos >= 0.4), 0.80 (>= 0.3), 0.68 |
| `halakha-mishnah` — Mishnah segment <-> Mishneh Torah / Shulchan Arukh | same | cos >= 0.30, >= 5 shared; conf 0.88 / 0.80 |
| `parallel-tosefta` — Tosefta <-> Mishnah (any masechta) | same | cos >= 0.30, >= 5 shared |
| `parallel-gemara-mishnah` — Gemara segment <-> Mishnah segment missed by the exact-run matcher | same | cos >= 0.30, >= 5 shared |
Candidates already present in the site's links (any type, `{work,sec,idx}` or a Sefaria ref string) are dropped (`dedupe.py`), so everything published is new.

## Measured precision (my reading of random samples of the NEW candidates)
Judged: the target really is the same passage / same halakhah / a real parallel (loose pasuk allusions counted correct when the right verse was the best match).
| kind | judged | correct | precision | notes |
|---|---|---|---|---|
| pasuk (rule `nmatch >= 4`) | 54 | 48 | **89 %** | wrong ones: a verse with the same words as the true one (Lev 27:9 vs 27:11), loose partial quotes. `nmatch == 3` was only ~35 % (name lists like ראובן שמעון לוי -> Exodus 1:2) and is NOT published |
| halakha-gemara | 56 | 50 | **89 %** | cos >= 0.4: 14/14; 0.3-0.4: 19/22; 0.2-0.3: 17/20 (so 0.22 is the floor; 0.15-0.2 not judged, not published) |
| halakha-mishnah | 14 | 14 | 100 % (small sample) | |
| parallel-tosefta | 38 | 33 | **87 %** | 0.25-0.3 band weaker (3/4 wrong), floor set to 0.30 |
| parallel-gemara-mishnah | 10 | 10 | 100 % (small sample) | |
Combined `halakha-*`: 70 judged, 64 correct (91 %). Combined `parallel-*`: 48 judged, 43 correct (90 %). Samples are small (the two small kinds are below the requested 50): treat their precision as indicative, confidences were set 0.08-0.2 below the measured value.

## Published (see counts in the final section of PROJECT_STATE.md)
pasuk 228, halakha-gemara 591, halakha-mishnah 900, parallel-tosefta 1016, parallel-gemara-mishnah 274 = 3,009 forward links (+ the same number of incoming links in `linksin`).

## Verification
Live via `/api/links` (random sample of 120 published links): 120/120 forward and 120/120 incoming present (e.g. `bavli-taanit 15a:9` -> `halakhah-mishneh-torah-fasts 4:6`, conf 0.8, `tosefta-bava-batra 7:10` -> `mishnah-bava-batra 8:4`). Upload notes: a first publish pass lost part of the incoming links (dedupe key ignored the other side's work/sec) and was redone with `--only-kind linksin`; a hang in the pack phase is resumable with `finish_upload.py`.
Related data fix done in the same session: `bavli-shabbat` Ran -> page level (`placement_restore.py`), see `docs/reports/qa-20261130.md`.

## Not done / ideas
- Commentary-to-base word anchors (idea 4): the dibur hamatchil highlight in the UI already covers the main case; no new data was produced.
- Recall of `pasuk`: a quote of only part of a long verse is not found when verse coverage < 0.75 (e.g. Joel 2:13 quoted inside a segment whose best match is Psalms 103:8).
- Midrash / Yerushalmi as sources, Gemara <-> Gemara parallels beyond the exact-run matcher, and Rishonim <-> Shulchan Arukh were not run (same scripts: `halakha.py --src ... --tgt ...`).

## Re-merge after the base pipeline rebuilds a book
`links_all.py` rewrites `linkpacks/<book>/links.*` and drops AI links. Re-run `scripts/ai/run_all.sh` (≈ 25 min; `DRY=1` first), or only `publish.py all_ok.jsonl --books <book>`. A canonical copy of every AI link per book is in R2 `reports/ai/links/<book>.json`.
