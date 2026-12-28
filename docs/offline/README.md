# Torah World without internet

A folder that opens from `index.html` by double click (Chrome, Edge, Firefox), without a server, without installing, without any request to an outside address.

## Build it again
```
python3 scripts/offline/fetch.py  <cache> --size basic            # reads R2, read only; can be stopped and started again
python3 scripts/offline/build.py  <cache> <out>/TorahWorld --size basic --zip
python3 scripts/offline/fetch.py  <cache> --size full --english
python3 scripts/offline/build.py  <cache> <out>/TorahWorld-full --size full --english --zip
```
For fresh data use a new cache folder. The downloader keeps 200 of the 1,200 shared requests (5 minutes) free for other jobs. Never put the output in git.

| Option | Meaning |
|---|---|
| `--size` | `basic` = the list in `scripts/offline/books.py`; `full` = every sefer with text (photo-only seforim are left out) |
| `--version` | `general`, `haredi`, `strict`: the same rules as the site (`public/versions.js`), but what is left out is not in the folder at all. Default: basic = haredi, full = general |
| `--english` | also the English translations (folder `english/`; it may be deleted, the rest keeps working) |
| `--private <dir>` | folder with the texts of seforim that are allowed only in this version (`docs/offline_only.json`) |

## Tests
```
node    scripts/offline/test_reader.js  <library> <screenshots>             # Chromium, network off, computer and phone width
python3 scripts/offline/test_firefox.py <firefox> <library> <screenshots>   # real Firefox inside "unshare -n" (no network exists there)
python3 scripts/offline/compare_live.py <library> --seforim 30 --each 3     # word for word against the live site (about 100 requests)
node    scripts/offline/test_page.js    <library> <screenshots> [part] [parts]   # the printed page of every daf: nothing overlaps, nothing is missing, Rashi on the right side
node    scripts/offline/test_search.js, test_words.js, test_use.js, test_all.js  <library>   # finding a sefer, words, use by keyboard, search over everything
python3 scripts/offline/places.py       <library> <out.csv>                # places without vowels that may be a holy name (addresses only)
```
`build.py` opens every finished file again and stops if a full holy Name is left in Hebrew (or in Latin letters in the translations).

## How it works
* `search/`: word lists for the search over everything (`scripts/offline/allindex.py`, called by build.py; see SEARCH_TEST.md, part 6).
* `data/<shelf>/<sefer>.m.js` chapters, sources; `.t<n>.js` text; `.c<n>.js` mefarshim. Each is a script with packed text (deflate, base64), because a page opened from a file may load scripts but may not fetch files.
* The reader (`scripts/offline/reader/`) uses `public/companions.js` unchanged, so separate seforim such as the Mishnah Berurah stand beside their base text as on the site. Its `fetch` is answered from the folder.
* `docs/offline_only.json`: list of seforim whose mechaber allowed only this version. Empty now.
* `scripts/offline/shiurim_addon.py`: optional folder with the daf shiurim of Rav Dovid Grossman (Dafyomi.org, CC BY-NC-ND 3.0, 11.6 GB for all), copied over the library; not part of the zip.

## Build of 28 December 2026
| | basic | full |
|---|---|---|
| Seforim | 399 | 2,687 (with English translations) |
| Folder | 325 MB | 1,552 MB (3 zips, extract all to the same place) |
| Full holy names left, by the builder's check | 0 | 0 |

| File | Size | SHA-256 |
|---|---|---|
| TorahWorld-basic.zip | 245 MB | 0e10dab547c5fa224baa2f10295fd74ba7bdb6cc7b06640dc2a9aca15c63555d |
| TorahWorld-full-1of3.zip | 386 MB | d27f35583b95c9c10f593d9550c370a5d9dcca2732b456abfe57bea0c2f7d71b |
| TorahWorld-full-2of3.zip | 386 MB | 79c51cfb345009d5616eddec14a7bcc288a0a1012c3833368e2ee8ccb283e2fa |
| TorahWorld-full-3of3.zip | 386 MB | 2658706518cbcc5f4af554e7181f7be3332b809ad3b59d6856b30a7880d113cc |

Tests, what is held back and what is not tested: REPORT.md. Test steps for Windows: TEST_WINDOWS.md.
* After a change of the reader only: `pack.py <library>` puts the new reader files in and makes the zip again; `split.py <zip> 3` makes the three parts. The page says which part is missing.
* Site files changed since the download: `stale.py <cache>`, then `fetch.py` again.

## Trial build of 27 December 2026 (replaced)
Built from the live texts after the holy-names run. Still coming: the list of places without vowels, Bavli page layouts, a newer search index. Test steps for Windows: TEST_WINDOWS.md.

| | basic | full |
|---|---|---|
| Seforim | 394 | 2,602 (with English translations) |
| Folder / zip | 324 MB / 244 MB | 1,518 MB / 1,136 MB (3 parts of 379 MB, extract all to the same place) |
| Full holy names left, by the builder's check | 0 | 0 |

| File | SHA-256 |
|---|---|
| TorahWorld.zip | 4d790ffeeb84d1d18f6d4ddbfd97faf063327462392f20122ad5a603d1bc088c |
| TorahWorld-full-1of3.zip | 3030d3ca8531d4137455b9f1c88fd5ab5bf0fbd3af38bdd14e1b5cea8e68381f |
| TorahWorld-full-2of3.zip | 53ed81ef196c8ad8a2d542525110d01dd71daf0be385fd207d08b69f19b7d0d9 |
| TorahWorld-full-3of3.zip | b58e302ed2c2e7a74d72dff67f8806b9f17adcd6b0f0a2635985da09001b1be7 |

Tested on Linux, network off, both sizes: test_reader.js (Chromium), test_firefox.py (Firefox ESR), test_search.js 89/89, test_words.js 27/28 (the miss is known, SEARCH_TEST.md), test_use.js, test_all.js (slowest search 4.9 s), compare_live.py (same as the site). NOT tested: Windows, Edge, Safari, a real memory card, an old computer.
* Held back: the gilyonos `halakhah-azamra-lishmecha` (the permission did not cover copies on memory cards).
* The reader now has the website design. Split the full zip with `python3 scripts/offline/split.py <zip> 3`; the page says which part is missing.
* No release yet: releases are refused for the builder's kind of session; the user can publish by hand.
* No release and no public copy. The zips are handed over as files in the builder's chat.

## Result of 25 December 2026
| | basic | full |
|---|---|---|
| Seforim | 331 | 1,887 (with English translations) |
| Folder / zip | 291 MB / 220 MB | 1,018 MB / 758 MB |
| Version | Haredi | General |
| Search in all seforim at once (added in the afternoon, not in the zips above) | yes, under 5 seconds | yes, under 5 seconds |

Tested on Linux only: Chromium and Firefox ESR, network off. NOT tested: Windows, Edge, Safari, a real memory stick, an old computer.
* Left out of basic on purpose: `BASIC_WITHOUT` and the note in `scripts/offline/books.py`. Me'ilah 18b has no text in basic (only a Steinsaltz text exists), its mefarshim are there.
* `scripts/offline/repairs.json`: ordinary words that the change of the holy Names had changed by mistake; the builder puts them back. When the site's data is corrected, the file does no harm.
* Next: placing by daf as in the Vilna print, a test on Windows.

### Saved copies of this build (not published)
Handed to the owner as files in the builder's chat on 25 December 2026. GitHub releases are refused for this kind of session, and an upload to R2 was not permitted, so there is no copy in either place. Sizes and sums are of the files as sent.

| File | Bytes | sha256 |
|---|---|---|
| TorahWorld.zip (basic) | 219642012 | f5553d59e693c666daf4a307f98c831f0a5c24468fe44689e193d143f06574f4 |
| TorahWorld-full-1of2.zip | 387255129 | 25c2327bfd657276a834e82c51c99e556e293481c606bb96f61e7bba08963dc7 |
| TorahWorld-full-2of2.zip | 387111359 | eb8ab72cf0162aa339d1ff0ff59ff5fe97a01fffaa4235530efb802af07c41b5 |

Extract both parts of "full" into the same place; together they make one folder, TorahWorld-full. Do not hand them out yet: about 65 seforim of the site are incomplete and the folders are rebuilt after that.
