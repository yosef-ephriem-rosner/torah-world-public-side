# Topics: search by idea (report)

Branch `topics-work`. Design: [docs/TOPICS_DESIGN.md](../TOPICS_DESIGN.md). Code: `scripts/topics/` (taxonomy validation, tag build, AI tier, embeddings), `worker/topics.js`, `public/topics.js`, workflow `.github/workflows/topics.yml`, tests `tests/topics_*`.

## What exists (live in R2: 580 objects under `topics/`; UI/API need the branch merged and deployed)
- **Taxonomy**: 343 topics in 10 files (`data/topics/*.json`), 13 roots (belief, service of God, character, interpersonal, Shabbat/festivals, family, kashrut/purity, monetary law, Temple, land mitzvot, courts, Tanakh themes, figures), Hebrew + English names, **3,830 aliases** (synonyms, ktiv variants, transliterations, common phrasings), parent/child, description, 1,194 seed anchors. Written by hand for this project (drafted with AI help, then validated against the live catalog and sampled against the text). **No outside topic list was used** (Sefaria's topics data was not touched, so no outside licence applies); all passages and headings come from the site's own R2 texts (per-text licences unchanged).
- **Tags** (build of 2026-12-03): **6,307 tags** on 235 works. Per provenance: anchor 1,376 · heading 1,002 · link 3,929 · ai 0. Per corpus: Halacha 2,107 · Tanakh 2,089 · Talmud 1,810 · Mishnah 216 · Rishonim 85 · Other 0. 221 of 330 non-root topics have >= 10 tags, average 18.4 per topic, minimum 1 (figures such as Isaac, Jonah have only their Tanakh narrative).
  | corpus | anchor | heading | link |
  |---|---|---|---|
  | Tanakh | 390 | - | 1,699 |
  | Mishnah | 94 | - | 122 |
  | Talmud (Bavli) | 283 | - | 1,527 |
  | Halacha (MT, SA, Tur, Kitzur) | 604 | 1,002 | 501 |
  | Rishonim (Chinukh, Rif, Rosh, ...) | 5 | - | 80 |
- **Mefarshim**: tags point at the base passage (verse, mishnah, daf/amud, siman); the reader shows it with all its commentaries (Rashi, Ramban, Ibn Ezra, Sforno, Tosafot, Rashba ...). The mefarshim are therefore covered through the passage they comment on; they are not tagged separately.
- **Storage**: `topics/index.json` (taxonomy + counts + works, 0.2 MB), `topics/by-topic/<id>.json` (343 shards, <= 700 tags each), `topics/by-work/<work>.json` (235 shards), `topics/emb.json` (1,029 int8 vectors, 1.4 MB). Total 6.0 MB. **Incremental builds verified on the real bucket**: changing one topic (`--topics iyov`) wrote 3 objects (its by-topic shard, its by-work shard, the index) and re-embedded 3 vectors; a local test with a new topic (`TOPICS_DIR` + `--topics`) wrote 4 objects; `--works bavli-berakhot` rewrote 27 objects.
- **API / UI**: `GET /api/topics?q=`, `/api/topics/tree`, `/api/topics/:id`, `POST /api/topics/suggest` (login required, D1 table `topic_suggestions` created on first use, shown as "community suggestion", never merged into the shards). Browse page `#/topics`, topic page `#/topics/<id>`, topic cards above the normal search results, a tile on the home page and a nav link; English and Hebrew (strings registered in `HE.E`).

## How a query finds a topic
1. **Words**: names and aliases in he/en. Exact -> token coverage weighted by rarity -> one-edit typos; Hebrew: one prefix letter, ktiv male/chaser skeleton; Latin: transliteration collapsing (kibud/kibbud, tz/ts, kh/ch, trailing h). Pure CPU, no model call.
2. **Meaning** (only when the word match is weaker than 0.85): the query is embedded with Workers AI (`@cf/baai/bge-m3`, multilingual) and compared with 3 precomputed vectors per topic (English text, Hebrew text, name). This is what makes `when will the messiah come`, `i found a wallet on the street`, `giving money to poor people` work. If the AI binding fails the API silently falls back to words only.

## Measured quality (all numbers are mine, from hand-checked samples; small samples, read them as indications)
**Tag precision** (a tag is correct when the passage really deals with the topic; for a range, when the range contains the topic):
| tier | judged | correct | precision | confidence used |
|---|---|---|---|---|
| anchor (seed locations) | 42 | 41 | 98 % (a wide range, e.g. a whole tractate, also contains pages that are not on the topic: precision per amud is lower) | 0.95 narrow ... 0.65 very wide |
| heading (SA / Kitzur siman heading matches a topic name) | 50 (final) | 36 | 72 % (earlier iterations: 25/45 = 56 % before the generic-word filter, 33/45 = 73 % after it; errors are mostly one-word aliases such as "שכר", "דין", "הקידוש") | 0.70 |
| link (follows quotation / ein-mishpat / own-string-match links from verse-precise anchors) | 40 + 40 | 27 + 25 | 62-68 % | <= 0.55 |
| ai | - | - | **not measured: no Anthropic API key was available to this session** (see below) | - |
Thresholds: show anchors and headings by default; link tags are labeled "Linked" and sorted after the other tiers; the UI shows every tag with its badge and confidence tooltip. The generic Sefaria "parallel"/"commentary"/"midrash" links were left out on purpose (hand check ~60 %).

**Idea matching** (`node tests/topics_eval.mjs <shards> [queries.json] [--words]`):
| query set | words only hit@1 / hit@3 | words + meaning hit@1 / hit@3 |
|---|---|---|
| 155 queries written from the aliases (optimistic by construction) | 94 % / 99 % | 96 % / 100 % |
| 52 held-out paraphrases / questions (`tests/topics_heldout.json`, not copied from aliases) | 33 % / 35 % | **69 % / 90 %** |
Remaining held-out misses: `הגאולה העתידה`, `king from the house of david redeemer`, `what is forbidden to do on saturday`, `wedding ceremony` (returns the neighbouring wedding topics), `the golden rule`.

## Example queries (live data, local harness serving the same shards; 44 queries)
Top passage per corpus (anchor = seed location, link = linked). Score 1 = exact name/alias, "meaning" = embedding match.

| query | matched topics (score, how) | top passages |
|---|---|---|
| honoring parents | Honoring parents (1, words) | Tan: Exodus 20:12 (anchor); Mis: Mishnah Peah 1:1 (anchor); Tal: Kiddushin 30b–32b (anchor); Hal: Mishneh Torah, Rebels 6 (anchor) |
| כיבוד אב ואם | Honoring parents (1, words) | Tan: Exodus 20:12 (anchor); Mis: Mishnah Peah 1:1 (anchor); Tal: Kiddushin 30b–32b (anchor); Hal: Mishneh Torah, Rebels 6 (anchor) |
| free will | Free will (1, words); Divine foreknowledge and free will (0.73, words) | Tan: Deuteronomy 30:11–20 (anchor); Tal: Bava Metzia 59b:1 (link); Hal: Mishneh Torah, Repentance 5 (anchor) |
| בחירה חפשית | Free will (1, words) | Tan: Deuteronomy 30:11–20 (anchor); Tal: Bava Metzia 59b:1 (link); Hal: Mishneh Torah, Repentance 5 (anchor) |
| lost objects | Returning lost objects (0.869, words) | Tan: Deuteronomy 22:1–3 (anchor); Mis: Mishnah Bava Metzia 2 (anchor); Tal: Bava Metzia 21a–33b (anchor); Hal: Mishneh Torah, Robbery and Lost Property 11–18 (anchor) |
| השבת אבידה | Returning lost objects (1, words) | Tan: Deuteronomy 22:1–3 (anchor); Mis: Mishnah Bava Metzia 2 (anchor); Tal: Bava Metzia 21a–33b (anchor); Hal: Mishneh Torah, Robbery and Lost Property 11–18 (anchor) |
| ביאת המשיח | The Messiah (0.97, words) | Tan: Isaiah 11 (anchor); Tal: Sanhedrin 97a–99a (anchor); Hal: Mishneh Torah, Kings and Wars 11 (anchor) |
| the messiah | The Messiah (0.97, words); King David (0.713, words) | Tan: Isaiah 11 (anchor); Tal: Sanhedrin 97a–99a (anchor); Hal: Mishneh Torah, Kings and Wars 11 (anchor) |
| kiddush hashem | Sanctifying God's name (0.97, words) | Tan: Leviticus 22:32 (anchor); Tal: Sanhedrin 74a–75a (anchor); Hal: Mishneh Torah, Foundations of the Torah 5:1–11 (anchor) |
| קידוש השם | Sanctifying God's name (1, words) | Tan: Leviticus 22:32 (anchor); Tal: Sanhedrin 74a–75a (anchor); Hal: Mishneh Torah, Foundations of the Torah 5:1–11 (anchor) |
| martyrdom | Sanctifying God's name (0.97, words) | Tan: Leviticus 22:32 (anchor); Tal: Sanhedrin 74a–75a (anchor); Hal: Mishneh Torah, Foundations of the Torah 5:1–11 (anchor) |
| lashon hara | Evil speech (slander) (0.97, words) | Tan: Leviticus 19:16 (anchor); Tal: Arakhin 15a–16a (anchor); Hal: Mishneh Torah, Human Dispositions 7 (anchor) |
| gossip | Evil speech (slander) (0.97, words) | Tan: Leviticus 19:16 (anchor); Tal: Arakhin 15a–16a (anchor); Hal: Mishneh Torah, Human Dispositions 7 (anchor) |
| לשון הרע | Evil speech (slander) (1, words); Tzara'at (leprosy) (0.825, words); Miriam (0.791, words) | Tan: Leviticus 19:16 (anchor); Tal: Arakhin 15a–16a (anchor); Hal: Mishneh Torah, Human Dispositions 7 (anchor) |
| shabbat candles | Shabbat candles (1, words); Muktzeh (0.663, words) | Tan: Psalms 92:1 (link); Tal: Shabbat 25b (anchor); Hal: Mishneh Torah, Sabbath 5 (anchor) |
| interest on loans | Interest (usury) (0.95, words+meaning); Loans (0.95, words+meaning); Collecting debts (0.66, meaning) | Tan: Exodus 22:24 (anchor); Tal: Bava Metzia 60a–75b (anchor); Hal: Mishneh Torah, Creditor and Debtor 4–8 (anchor) |
| ריבית | Interest (usury) (1, words) | Tan: Exodus 22:24 (anchor); Tal: Bava Metzia 60a–75b (anchor); Hal: Mishneh Torah, Creditor and Debtor 4–8 (anchor) |
| resurrection of the dead | Resurrection of the dead (0.95, words+meaning); Autopsy and honor of the dead (0.801, meaning); Redemption (0.761, meaning) | Tan: Ezekiel 37 (anchor); Tal: Sanhedrin 90a–91b (anchor); Hal: Mishneh Torah, Gifts to the Poor 10:6 (link); Ris: Sefer HaChinukh 491:7 (link) |
| תחיית המתים | Resurrection of the dead (1, words) | Tan: Ezekiel 37 (anchor); Tal: Sanhedrin 90a–91b (anchor); Hal: Mishneh Torah, Gifts to the Poor 10:6 (link); Ris: Sefer HaChinukh 491:7 (link) |
| afterlife | The World to Come (0.97, words) | Tan: Psalms 27:13 (link); Mis: Mishnah Sanhedrin 10 (anchor); Tal: Berakhot 17a (anchor); Hal: Mishneh Torah, Repentance 8 (anchor) |
| charity | Charity (1, words); Tithing income (0.713, words) | Tan: Deuteronomy 15:7–11 (anchor); Tal: Ketubot 67a–68a (anchor); Hal: Mishneh Torah, Gifts to the Poor 7–10 (anchor); Ris: Sefer HaChinukh 478:1 (link) |
| צדקה | Charity (1, words); Justice (0.776, words); Poverty and the poor (0.644, words) | Tan: Deuteronomy 15:7–11 (anchor); Tal: Ketubot 67a–68a (anchor); Hal: Mishneh Torah, Gifts to the Poor 7–10 (anchor); Ris: Sefer HaChinukh 478:1 (link) |
| meat and milk | Meat and milk (0.85, words) | Tan: Exodus 23:19 (anchor); Tal: Chullin 103b–116a (anchor); Hal: Mishneh Torah, Forbidden Foods 9 (anchor) |
| בשר בחלב | Meat and milk (1, words) | Tan: Exodus 23:19 (anchor); Tal: Chullin 103b–116a (anchor); Hal: Mishneh Torah, Forbidden Foods 9 (anchor) |
| repentance | Repentance (1, words) | Tan: Hosea 14 (anchor); Tal: Yoma 86a (anchor); Hal: Mishneh Torah, Repentance 1–4 (anchor); Ris: Sefer HaChinukh 340:4 (link) |
| תשובה | Repentance (1, words); Baal teshuva (0.775, words) | Tan: Hosea 14 (anchor); Tal: Yoma 86a (anchor); Hal: Mishneh Torah, Repentance 1–4 (anchor); Ris: Sefer HaChinukh 340:4 (link) |
| divorce | Divorce (1, words); Family and life cycle (0.713, words); Married woman and divorcee (0.679, words) | Tan: Deuteronomy 24:1–4 (anchor); Mis: Mishnah Gittin 1–9 (anchor); Tal: Gittin 2a–90b (anchor); Hal: Mishneh Torah, Divorce 1–13 (anchor); Ris: Sefer HaChinukh 552:1 (link) |
| גט | Divorce (0.97, words) | Tan: Deuteronomy 24:1–4 (anchor); Mis: Mishnah Gittin 1–9 (anchor); Tal: Gittin 2a–90b (anchor); Hal: Mishneh Torah, Divorce 1–13 (anchor); Ris: Sefer HaChinukh 552:1 (link) |
| mourning | Mourning (1, words); Family and life cycle (0.713, words); Daily conduct (0.692, words) | Mis: Mishnah Moed Katan 3 (anchor); Tal: Moed Katan 14a–28b (anchor); Hal: Mishneh Torah, Mourning 1–13 (anchor) |
| שבעה | Mourning (0.97, words); Oaths (0.92, words); Halachic times of day (0.776, words) | Mis: Mishnah Moed Katan 3 (anchor); Tal: Moed Katan 14a–28b (anchor); Hal: Mishneh Torah, Mourning 1–13 (anchor) |
| passover seder | The Passover seder (0.85, words); Pesach (Passover) (0.713, words) | Tan: Exodus 13:8 (anchor); Mis: Mishnah Pesachim 10 (anchor); Tal: Pesachim 99b–121b (anchor); Hal: Mishneh Torah, Leavened and Unleavened Bread 7–8 (anchor) |
| ליל הסדר | The Passover seder (1, words); Pesach (Passover) (0.97, words) | Tan: Exodus 13:8 (anchor); Mis: Mishnah Pesachim 10 (anchor); Tal: Pesachim 99b–121b (anchor); Hal: Mishneh Torah, Leavened and Unleavened Bread 7–8 (anchor) |
| why do the righteous suffer | Why the righteous suffer (0.95, words+meaning) | Tan: Job 1–2 (anchor); Tal: Berakhot 5a–5b (anchor) |
| love your neighbor as yourself | Love your fellow (0.95, words+meaning); Neighbors' rights (0.748, meaning) | Tan: Leviticus 19:18 (anchor); Tal: Shabbat 31a (anchor); Hal: Mishneh Torah, Human Dispositions 6:3 (anchor) |
| tzitzis | Tzitzit (fringes) (0.97, words) | Tan: Numbers 15:37–41 (anchor); Mis: Mishnah Menachot 3:7 (link); Tal: Menachot 38a–44a (anchor); Hal: Mishneh Torah, Fringes 1–3 (anchor) |
| תפילין | Tefillin (1, words) | Tan: Deuteronomy 6:8 (anchor); Mis: Mishnah Pesachim 10:5 (link); Tal: Menachot 34a–44a (anchor); Hal: Mishneh Torah, Tefillin, Mezuzah and the Torah Scroll 1–6 (anchor) |
| saving a life on shabbat | Preservation of life (0.95, words+meaning); Kindling fire on Shabbat (0.9, meaning); Cooking on Shabbat (0.826, meaning) | Tan: Leviticus 19:16 (anchor); Tal: Sanhedrin 73a (anchor); Hal: Mishneh Torah, Murderer and the Preservation of Life 1 (anchor) |
| פיקוח נפש | Preservation of life (0.97, words) | Tan: Leviticus 19:16 (anchor); Tal: Sanhedrin 73a (anchor); Hal: Mishneh Torah, Murderer and the Preservation of Life 1 (anchor) |
| sabbatical year | Sabbatical year (1, words); Release of debts (0.713, words) | Tan: Leviticus 25:1–24 (anchor); Mis: Mishnah Sheviit 1–10 (anchor); Tal: Ketubot 80a:3 (link); Hal: Shulchan Arukh, Yoreh De'ah 331 (anchor); Ris: Sefer HaChinukh 330:6 (link) |
| idolatry | Idolatry (1, words) | Tan: Exodus 20:3–5 (anchor); Mis: Mishnah Avodah Zarah 1–5 (anchor); Tal: Avodah Zarah 2a–76b (anchor); Hal: Mishneh Torah, Foreign Worship and Customs of the Nations 1–12 (anchor) |
| עבודה זרה | Idolatry (1, words) | Tan: Exodus 20:3–5 (anchor); Mis: Mishnah Avodah Zarah 1–5 (anchor); Tal: Avodah Zarah 2a–76b (anchor); Hal: Mishneh Torah, Foreign Worship and Customs of the Nations 1–12 (anchor) |
| kibud av | Honoring parents (0.97, words) | Tan: Exodus 20:12 (anchor); Mis: Mishnah Peah 1:1 (anchor); Tal: Kiddushin 30b–32b (anchor); Hal: Mishneh Torah, Rebels 6 (anchor) |
| kidush hashem | Sanctifying God's name (0.97, words) | Tan: Leviticus 22:32 (anchor); Tal: Sanhedrin 74a–75a (anchor); Hal: Mishneh Torah, Foundations of the Torah 5:1–11 (anchor) |
| lashon harah | Evil speech (slander) (0.97, words) | Tan: Leviticus 19:16 (anchor); Tal: Arakhin 15a–16a (anchor); Hal: Mishneh Torah, Human Dispositions 7 (anchor) |
| when will the messiah come | The Messiah (0.817, meaning) | Tan: Isaiah 11 (anchor); Tal: Sanhedrin 97a–99a (anchor); Hal: Mishneh Torah, Kings and Wars 11 (anchor) |
| giving money to poor people | Charity (0.9, meaning); Poverty and the poor (0.9, meaning); Gifts to the poor from the field (0.9, meaning) | Tan: Deuteronomy 15:7–11 (anchor); Tal: Ketubot 67a–68a (anchor); Hal: Mishneh Torah, Gifts to the Poor 7–10 (anchor); Ris: Sefer HaChinukh 478:1 (link) |

Known oddities in that table: `שבעה` also returns "Oaths" (ktiv skeleton collision with שבועה, score 0.92, below the Mourning hit); `why do the righteous suffer` first returned the Job topic (alias clash); fixed by removing that alias with a one-topic incremental run.

## AI tier (not run)
`scripts/topics/ai_tag.py` constrains the model to taxonomy ids (menu in the prompt, ids validated), batches 12 passages, enforces a token budget from the API's usage numbers (default 800k in + out), writes JSONL with `p: "ai"`, `c = 0.9 x model confidence` (<= 0.81, only >= 0.7 kept), and `build_tags.py --merge-ai` adds them to the shards without touching other tiers. Key handling is the repo's: `ANTHROPIC_API_KEY` from the environment / GitHub secret (the workflow passes it; nothing is printed or stored). **This session had no Anthropic key** (the API answered 401 and repository secrets are not visible from here), so no AI tag exists and no AI precision is claimed. `--plan` prints the passage count and a token estimate (e.g. 6 passages ~ 5.7k tokens, dominated by the 343-topic menu: ~4.5k tokens per batch, so 800k tokens ~ 1,000 passages with 12-passage batches). To run: add the secret, then Actions -> Topics with `ai=<work ids>`, `dry=true` first, hand-check 50 tags, then `dry=false`.

## Verification (Playwright, chromium)
`tests/topics_e2e.js` against the local harness (public/ from disk + the topics Worker code + the shards above + live data for everything else): desktop 1280 and phone (iPhone 13), English and Hebrew, 9 pages each (home tile, #/topics, a topic page, 7 search queries incl. `honoring parents`, `כיבוד אב ואם`, `free will`, `lost objects`, `ביאת המשיח`, `kiddush hashem`): full run 33 of 36 page checks passed first time, with 0 page errors, 0 console errors and 0 horizontal overflow everywhere; the 3 that did not pass were 2 pages where the (live) site did not render within 45 s (backend throttling from my own request volume) and 1 intermittent colour-contrast flag on a search page (17-26 nodes, not reproducible: 6 further runs clean). Re-running those pages: 11 of 12 passed first time, rest clean on repeat. axe (WCAG 2 A/AA tags). The only violation found anywhere was a pre-existing colour-contrast issue of the home-page book finder input `#bookq` (1.2:1, not part of this work; excluded from the check and reported to the parent). The deployed site could not be tested: the branch is not on main.

## Known gaps / honest limits
- Taxonomy is 343 curated topics, not generated from Mishneh Torah halakhot / Mishnah chapter names (those are not in our data as titles; only SA simanim carry headings). Seeding more topics from open lists is open work (any outside list needs its licence checked and cited first).
- Anchors come from my knowledge of where topics are discussed; ranges for dapim and simanim can be off by a few pages, wide ranges are imprecise. Tur anchors are derived from SA simanim (approximate; Tur groups several simanim per section).
- Heading tier covers only Shulchan Arukh (4 parts) + Kitzur; Tur / MT / Mishnah chapter headings are not available as text in our data. Heading precision ~72 %.
- Link tier precision ~62-68 %; only verse-precise anchors are followed.
- Mishnah (216) and Rishonim (85) tags are few; Midrash, Yerushalmi, Tosefta, Responsa are not tagged (reachable through links from tagged passages in the UI).
- No AI tags yet (see above); `lex` (alias match inside raw text) tier not built.
- Topic page descriptions are English only; Hebrew UI shows them with `lang=en`.
- People/narrative topics have 1-3 tags (their Tanakh passages only).
- Search quality depends on Workers AI availability (free plan limits apply); without it only word matching runs.
- Community suggestions need moderation by the owner (SQL in docs/TOPICS_DESIGN.md); no review UI.
