# importer4: leaflets "Omek HaPshat" of Machon Hilchata

## Handover (paused 28 December 2026 by the owner's instruction)

**State:** 513 of 540 leaflets are live. Catalog whole (2702 books), no leaflet half uploaded.

| Not live | Why |
|---|---|
| 2 to 25 (24 leaflets) | not reached; file ids come from `run.py todo`; nothing downloaded |
| 171, 182 (Word), 407 (PDF) | over the 10 MB limit of the Drive connector; a direct download could take them |

Pictures only (no text behind the pages): 128, 154, 176, 185, 188, 195, 203, 204, 205, 206, 207, 208, 209, 216, 217, 223, 225, 230, 240, 247, 252, 275, 277, 283, 285, 287, 289, 293, 295, 302, 315, 337, 342, 343, 344, 350, 352, 356, 360, 374, 375, 379, 421, 485.

**Branches**
- `claude/hilchata`: the work, pushed up to group 13. Not merged into `main` except the first ten.
- `claude/replacement-importer4`: the same plus this file and `scripts/replacement/importer4/`.

**Warning before anyone publishes the catalog:** `main` has `data/catalog/zz-gilyonos-hilchata.json` with 10 leaflets; live has 513. Running `scripts/publish_catalog.py` from `main` would cut the book back to 10. Merge `claude/hilchata` (at least `data/catalog/zz-gilyonos-hilchata.json` and `data/gilyonos/hilchata.json`) into `main` first.

**Open items**
1. Leaflets 2 to 25.
2. The simanim file for "cites this siman" (`run.py simanim` makes it: 525 places); how it is shown is lead 3's decision.
3. `docs/HANDOFF.md` and `PROJECT_STATE.md` still describe the state after the first groups.
4. Browser check after the groups: three leaflets (512, 176, 26) were checked at the pause (picture shows, no overflow, no page errors); not after each group.
5. 25 mail addresses stand in the live search text, from the Word files' own paragraphs. Left as is (permission: without any change); none is in the repository. Whether they should be searchable is not decided.
6. Text against PDF was compared by reading for three of the first ten only. The rest rests on the script's letter comparison.

## What it does
Takes each leaflet's PDF pages unchanged as the first view and the text of its Word file (never OCR) behind them for search. Permission: written, 28 December 2026. Conditions: nothing changed, name of the machon, names of the writers, a link. Their site hilchata.co.il is never opened (robots.txt).

## Inputs and outputs
| Inputs | Outputs |
|---|---|
| Word and PDF files from the shared Drive folder (ids in `data/gilyonos/hilchata.json`) | R2: page pictures, section packs, manifest, scans, catalog part |
| `data/gilyonos/hilchata.json` | the same file with writers, cited simanim, page sizes, left-out paragraphs |
| `scripts/divine_name/names.py` | `data/catalog/zz-gilyonos-hilchata.json` |

## Script
`scripts/replacement/importer4/run.py` (`-h` lists the commands). Order: `todo`, `fetch`, `restore`, `build`, `check`, `upload --yes`, `publish --yes`, `live.js`. Without `--yes` nothing is uploaded. Needs: python3, Pillow, poppler-utils, LibreOffice, Cloudflare token, the builders in `scripts/gilyonos/`.

`restore` matters on a new machine: the pack index replaces the whole book, so all earlier sections must be present before an upload.

| Command | Tested at the pause |
|---|---|
| todo, check, simanim, live.js | yes |
| restore | yes: 513 sections, identical to the built ones |
| upload, publish | dry run only; the steps they call ran 13 times in the session, not through this wrapper |
| build | the builder it calls built all 513; this wrapper was not run |
| fetch | **not run**: needs a Google API key, none here |

## Parts that need judgment
1. A leaflet with more than 5% of its words not found in the PDF gets pictures only (lead 3's rule; the script applies it, a person decides whether the number is right).
2. Writer names: only what the leaflet signs; a new way of signing is missed silently.
3. Cited simanim: a pattern match on "Shulchan Aruch ... siman"; say "cites", never "on".
4. Reading a sample of text against the PDF.
5. Files over 10 MB, two copies of a Word file (326, 491: the first is taken), leaflets without Word (pictures only).
6. Looking at the page on a phone and a desktop after publishing.

## Rough usage
| Part | With AI (this session) | With the script |
|---|---|---|
| Download | about 2 tool calls' worth of text per leaflet, the large share of all usage | none (`fetch`, or by hand) |
| Build, upload, publish | one command per 25 leaflets | one command |
| Judgment (list above) | small | about 1 short AI or human pass at the end |

Time seen: about 4 minutes per group of 25, download included. Token counts were not measured.
