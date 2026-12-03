# Topics: design (search by idea)

Goal: a query such as `honoring parents`, `כיבוד אב ואם`, `free will`, `lost objects`, `ביאת המשיח`, `kiddush hashem` leads to the right passages even when the words differ. Everything is incremental and community-correctable.

## Data (version-controlled, `data/topics/*.json`)
One file per area, each `{ "schema":1, "topics":[ ... ] }`. Topic fields:
| field | meaning |
|---|---|
| `id` | stable slug (roots are `r-*`) |
| `he`, `en` | names |
| `al.he`, `al.en` | aliases: synonyms, ktiv variants, transliterations, common mis-spellings, user phrases |
| `p` | parent id (null for roots) |
| `d` | one-line English description |
| `a` | anchors: seed locations (see below) |
To add a topic: append an object to any file (or a new `NN-name.json`), run `python3 scripts/topics/validate.py`, then run the **Topics** workflow with `scope=topics, ids=<new ids>`. Only that topic's shard and the shards of the works it touches are rewritten.

### Anchor syntax
`T <book> <ch[:v[-v]]|ch-ch>` Tanakh (book = Sefaria title: `Genesis`, `I Samuel`, `Song of Songs`) · `M <tractate> <ch[:m[-m]]>` Mishnah · `B <tractate> <21a-33b>` Bavli (amudim) · `MT <title> <ch|ch-ch|ch:h>` Mishneh Torah (title as on the site, e.g. `Robbery and Lost Property`; no range = whole book) · `SA OC|YD|EH|CM <siman|siman-siman>` Shulchan Arukh. A `SA` anchor automatically also produces a lower-confidence `TUR` anchor (same siman numbers; Tur sections group several simanim, resolved through `secLabels`).
Anchors are seed locations written by the editors (drafted with AI help; spot-checked, see `docs/reports/topics.md`). Confidence depends on how narrow the range is (one verse/≤3 sections 0.95 … whole tractate 0.65).

## Tag tiers (provenance code `p`)
| code | meaning | confidence |
|---|---|---|
| `anchor` | seed location from the taxonomy file | 0.6-0.95 (by width) |
| `heading` | the Hebrew heading of a Shulchan Arukh / Kitzur siman contains a topic name/alias (text taken from our own R2 sections) | 0.65-0.8 |
| `link` | follows the site's cross-reference links (Sefaria links + AI links) from narrow anchors, outgoing and incoming | ≤ 0.7 |
| `ai` | model-suggested, restricted to taxonomy ids (`ai_tag.py`), labeled in the UI; published only with confidence ≥ 0.7 | ≤ 0.81 |
| community | users' suggestions live in D1 (`topic_suggestions`), shown separately as "community suggestion", never auto-merged |  |
A tag: `{t topic, w work, s section, e end-section?, i/j first/last segment?, c confidence, p provenance, r reference/heading text}`.

## Storage in R2 (`scripts/topics/build_tags.py`)
- `topics/index.json` taxonomy + counts per corpus/provenance + `works` (label, corpus) used by tags
- `topics/by-topic/<id>.json` tags of one topic, best first (cap 700, `total` = real count)
- `topics/by-work/<work>.json` the same tags inverted (for "topics on this page" views and for re-building one book)
Incremental runs: `--topics a,b` replaces those topics; `--works w1,w2` (new books) replaces tags located in those works; `--merge-ai file.jsonl` only adds. Never a full rewrite unless scope=all.
Corpora (for grouping): Tanakh, Mishnah, Talmud (Bavli + Yerushalmi), Rishonim (commentaries and other Halakhah/Talmud/Tanakh-mefarshim books), Halacha (Mishneh Torah, Shulchan Arukh, Tur, Kitzur), Other.

## API (`worker/topics.js`)
`GET /api/topics?q=&passages=2&per=6` matches names/aliases in he/en (exact → token coverage weighted by rarity → one-edit typos; Hebrew: one prefix letter, ktiv male/chaser skeleton; Latin: transliteration collapsing `kibud/kibbud`, `tz/ts`, `kh/ch`) and returns topics (score, via, children) + top passages grouped by corpus for the best `passages` topics.
`GET /api/topics/tree` · `GET /api/topics/:id` (all tags grouped by corpus + community suggestions) · `POST /api/topics/suggest {topic,work,sec,idx,note}` (login required, D1 table created on first use; moderate with `wrangler d1 execute torah-world --remote --command "UPDATE topic_suggestions SET status='rejected' WHERE id=N"`).
Mefarshim: tags point at the base passage; the reader opens it together with all its commentaries.
