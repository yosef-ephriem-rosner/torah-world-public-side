# Search v2 report (relevance, misspelling tolerance, transliteration, query syntax)

Branch `search-work`. Index schema 2 (backward compatible: the v1 worker ignores the new files; the v2 worker degrades gracefully on a schema-1 index: no fuzzy, no prior).

## What changed
- **Relevance ranking** (default `sort=relevance`; `sort=reading` = old order): candidates are gathered by the index, ordered by a cheap prior (`prior.bin`: 1 byte per base segment = length class + number of commentators), then the best ones are verified against the text and scored: BM25 (idf from posting-list sizes, tf and length from the real text) × proximity (closest window of all query words) × order × "adjacent in query order = implicit phrase" × position (hit in the first ~10 words) × base-over-commentary × mild popularity (commentator count). Every hit has `score`.
- **Misspelling / variant tolerance**: consonant-skeleton dictionary (`d/` shards, 583k terms with df>=2; each term listed under 3 keys of its skeleton so an error in the first 2 letters is still found). Fires when the page is not full: words with <=2 hits get edit-distance (Damerau, 1–2) + same-skeleton expansion (top 4–6 terms); other words get only same-skeleton spelling variants (ktiv male/chaser). Exact hits always rank first; fuzzy hits carry `fuzzy:true`, `matched:[terms]`, `<mark class="fz">`.
- **Transliteration**: Latin words -> hand dictionary (~200 names/terms: parshiyot, masechtot, liturgy…) or rules -> skeleton(s) -> dictionary terms (closest expected length, then df).
- **Syntax**: unquoted words = AND ranked by closeness; `"…"` exact phrase; `-word` exclusion; `near:N` (first and last matched word at most N words apart); `phrase=1`/`pref=1`/`fuzzy=0` params. Phrase from memory with one wrong word: when nothing matches, each word of a >=3-word query is tried as a wildcard (`relaxed:true`, `missing:'<word>'`).

## Evaluation
150 queries generated from real segments of 30 books across all categories (`tests/search_eval_queries.json`, generator logic in this report's method section; relevant = result is the source segment, or its snippet contains the original words (contiguously for phrase classes)). Run with `node tests/search_eval.mjs <search.js> <index dir> <queries.json>`; before = v1 worker + v1 index, after = v2 worker + v2 index, same texts.

| Class | n | hit@3 before→after | hit@10 before→after | P@3 before→after | P@10 before→after | MRR before→after |
|---|---|---|---|---|---|---|
| exact phrase (3–4 words, half quoted) | 30 | 0.93 → **0.97** | 0.97 → **0.97** | 0.59 → **0.64** | 0.27 → **0.30** | 0.92 → **0.97** |
| rare single word | 10 | 1.00 → **1.00** | 1.00 → **1.00** | 0.93 → **0.93** | 0.70 → **0.70** | 1.00 → **1.00** |
| misspelled (1 typo: substitution, swap, deletion, insertion, first letter) | 35 | 0.00 → **0.51** | 0.00 → **0.69** | 0.00 → **0.38** | 0.00 → **0.31** | 0.00 → **0.51** |
| ktiv male/chaser variant | 15 | 0.00 → **0.73** | 0.00 → **0.80** | 0.00 → **0.56** | 0.00 → **0.34** | 0.00 → **0.74** |
| multiword AND (non-adjacent) | 20 | 0.90 → **1.00** | 0.95 → **1.00** | 0.65 → **0.77** | 0.42 → **0.55** | 0.86 → **0.97** |
| phrase from memory with one wrong word | 15 | 0.13 → **0.80** | 0.13 → **0.87** | 0.04 → **0.62** | 0.01 → **0.33** | 0.09 → **0.78** |
| Latin transliteration | 25 | 0.00 → **1.00** | 0.00 → **1.00** | 0.00 → **1.00** | 0.00 → **0.98** | 0.00 → **1.00** |
| ALL | 150 | 0.39 → **0.83** | 0.40 → **0.89** | 0.27 → **0.67** | 0.16 → **0.48** | 0.38 → **0.83** |

hit@k = a relevant result in the top k; P@k = relevant results / k (known-item queries have usually one true location, so P@10 is naturally low).
Remaining misses (17/150) are mostly typos that produce another real word (e.g. `אסוי`, `מניימ`, `שוראו`), words with two errors, 1-letter skeletons (`רעיי`), and one phrase of 4 hapax words.

## Speed / CPU
- Warm latency in production-like conditions is dominated by R2 reads of the verified section files; v2 verifies `limit+2` candidates (≈ 12 files) like v1 did (14). Live numbers: see the "live" section below.
- Worker CPU (node, `tests/search_cpu.mjs`, in-memory R2): warm **5–60 ms** per request (median ≈ 18 ms; almost all JSON.parse of the ~10–12 section files), cold isolate 20–420 ms (manifest 808 KB parse + first shards + dictionary shards up to 0.5 MB). **The free-plan limit of 10 ms CPU is exceeded by most requests (as for v1)**; the paid plan (30 s CPU) is comfortable. Mitigations if the free plan must be kept: `limit=5` (halves it), smaller section docs (verify from a text-only pack), trimming the manifest.
- Fuzzy/relaxed passes cost extra: dictionary shards (3 per word, cached per isolate) and a second pool verification (own 24-section budget); they only run when fewer than `limit` exact hits exist.

## Known limitations
- Relevance is exact for the candidates that are verified (the best ~`limit+2` per page by prior, from up to ~6000 candidates per layer, or 16 evenly spaced slices for very common words); `next=r:K` pages continue down that ordering, so page 2 can contain a hit scoring higher than the last of page 1.
- Skeleton folding is deliberately coarse (ח/כ/ק, ת/ט, ס/ש, ע/א, matres dropped): single-word typos on short words are ambiguous; ranking prefers frequent, closer words.
- `ה'`/divine-name spellings, 1-letter words, Aramaic/Hebrew morphology (beyond the 7 prefixes) are unchanged from v1.

## Tuning round 2 (hard misspelling set, 40 queries: `tests/search_eval_hard.json`)
Changes: typo detection also for words with <=50 hits whose best 1-edit neighbour is >=40x more frequent (full expansion + `suggest`); per-term idf (a rare typo-neighbour weighs by its own frequency); same-skeleton candidates always kept; canonical categories (Tanakh/Mishnah/Bavli…) boosted, liturgy slightly down, identical texts demoted (parallel siddurim); multiword query with a rare word that has a much more frequent neighbour: exact hits demoted ×0.5 and fuzzy hits un-penalised (`בראשת ברא` -> Genesis 1:1 first + `suggest`).
Result (hit@1 / @3 / @10): original 150 queries 0.80 / 0.84 / 0.90 (misspelled class 0.43 / 0.54 / 0.74); hard set 0.55 / 0.65 / 0.68. By class, hit@3 on the hard set: swap 1.00, confusable letters 1.00, missing letter 0.80, one substitution 0.80, ktiv 0.60, first-letter 0.60, two typos 0.17, dropped prefix 0.25 (use `pref=1`). **Misspelled hit@3 >= 0.85 was NOT reached** over the whole sets; excluding two-typo and dropped-prefix queries the hard set is 0.80. Remaining causes: the intended word is rare and a much more frequent real word is one edit away; two edits; first-letter errors in words whose skeleton has only 2 consonants (the dictionary keys cannot reach them); ktiv of rare words (df<2 terms are not in the dictionary).

## Live latency (workers.dev, curl from a cloud container, 10 typical queries, limit=10)
Second (warm) request: **0.34–0.78 s total, median ≈ 0.55 s; Worker-reported time 100–520 ms** (R2 reads for ~12 section files + shards). First request after idle/other isolate: 0.5–1.3 s (occasionally 2–3.6 s when a cold isolate also loads the manifest + dictionary shards). Queries: בראשית ברא אלהים .21 s server; שמע ישראל .10; בראשת ברא (typo) .20; bereshis bara elokim .36; mashiv haruach .52; ואהבת לרעך כמוך near:3 .32; תשובה .24; אמר רבי יוחנן .38; אהימ בציונ (fuzzy) .52; `ברוך אתה -השם` .41. All within the warm <0.8 s target. Worker CPU is not exposed to clients (see CPU section: node estimate 5–60 ms warm; check the Workers dashboard CPU p50/p99). Note: at measurement time the deployed worker was the previous commit (e01d7f2); the e282c3c tuning (suggest for typo-like words, demotion) was not live yet, cost is equivalent.

## Live evaluation (deployed worker = e282c3c, `LIVE=https://… node tests/search_eval.mjs …`)
Same queries sent over HTTP to workers.dev: original 150 → hit@1/@3/@10 = **0.80 / 0.84 / 0.90**, hard 40 → **0.55 / 0.65 / 0.68** — identical to the node harness, so there is no node-vs-live gap in ranking. Wall time per request incl. curl/TLS from the container: median 0.77 s (translit 0.53, multiword 0.76, misspelled 0.82, hard 1.0, phrase-with-wrong-word 1.4 s: it runs up to 8 relaxed passes), max 1.9 s (7.3 s once for a wrong-word query).
The `בראשת ברא` difference reported from live had two causes: (1) `worker/index.js` rebuilt the response and dropped `suggest` (fixed: passes `suggest` through); (2) my last tweak demoted exact hits only for words with <=2 hits (this word has a few) — now demotes for any typo-like word in a multiword query.
