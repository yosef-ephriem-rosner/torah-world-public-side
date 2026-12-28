# importer4: leaflets "Omek HaPshat" of Machon Hilchata

## Handover (28 December 2026, job done)

**State:** 537 of 540 leaflets live, catalog whole (2702 books). Left out: 171 and 182 (Word over 10 MB), 407 (PDF over 10 MB).

**Branches:** `claude/hilchata` has the work; `claude/replacement-importer4` has the replacement script `scripts/replacement/importer4/`. Neither is merged into `main` (except the first ten).

**Warning:** `main` lists 10 leaflets. Publishing the catalog from `main` before `claude/hilchata` is merged would cut the live book to 10.

**Open, not this job:** search index rebuild and the letter (lead 3 does both); how to show the simanim (`data/gilyonos/hilchata-simanim.json`); 25 mail addresses from the leaflets' own text are searchable; `claude/hilchata` needs merging.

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
