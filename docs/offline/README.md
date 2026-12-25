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
python3 scripts/offline/compare_live.py <library> --seforim 10 --each 3     # word for word against the live site (about 40 requests)
```
`build.py` opens every finished file again and stops if a full holy Name is left in Hebrew (or in Latin letters in the translations).

## How it works
* `search/`: word lists for the search over everything (`scripts/offline/allindex.py`, called by build.py; see SEARCH_TEST.md, part 6).
* `data/<shelf>/<sefer>.m.js` chapters, sources; `.t<n>.js` text; `.c<n>.js` mefarshim. Each is a script with packed text (deflate, base64), because a page opened from a file may load scripts but may not fetch files.
* The reader (`scripts/offline/reader/`) uses `public/companions.js` unchanged, so separate seforim such as the Mishnah Berurah stand beside their base text as on the site. Its `fetch` is answered from the folder.
* `docs/offline_only.json`: list of seforim whose mechaber allowed only this version. Empty now.
* `scripts/offline/shiurim_addon.py`: optional folder with the daf shiurim of Rav Dovid Grossman (Dafyomi.org, CC BY-NC-ND 3.0, 11.6 GB for all), copied over the library; not part of the zip.

## Result of 25 December 2026
| | basic | full |
|---|---|---|
| Seforim | 331 | 1,887 (with English translations) |
| Folder / zip | 291 MB / 220 MB | 1,018 MB / 758 MB |
| Version | Haredi | General |
| Search in all seforim at once | yes, about 7 seconds | no; by shelf (Tanakh 13 s, Halakhah 30 s) and inside one sefer |

Tested on Linux only: Chromium and Firefox ESR, network off. NOT tested: Windows, Edge, Safari, a real memory stick, an old computer.
* Left out of basic on purpose: `BASIC_WITHOUT` and the note in `scripts/offline/books.py`. Me'ilah 18b has no text in basic (only a Steinsaltz text exists), its mefarshim are there.
* `scripts/offline/repairs.json`: ordinary words that the change of the holy Names had changed by mistake; the builder puts them back. When the site's data is corrected, the file does no harm.
* Next: placing by daf as in the Vilna print, a fast index for searching everything in full, a test on Windows.

### Saved copies of this build (not published)
Handed to the owner as files in the builder's chat on 25 December 2026. GitHub releases are refused for this kind of session, and an upload to R2 was not permitted, so there is no copy in either place. Sizes and sums are of the files as sent.

| File | Bytes | sha256 |
|---|---|---|
| TorahWorld.zip (basic) | 219642012 | f5553d59e693c666daf4a307f98c831f0a5c24468fe44689e193d143f06574f4 |
| TorahWorld-full-1of2.zip | 387255129 | 25c2327bfd657276a834e82c51c99e556e293481c606bb96f61e7bba08963dc7 |
| TorahWorld-full-2of2.zip | 387111359 | eb8ab72cf0162aa339d1ff0ff59ff5fe97a01fffaa4235530efb802af07c41b5 |

Extract both parts of "full" into the same place; together they make one folder, TorahWorld-full. Do not hand them out yet: about 65 seforim of the site are incomplete and the folders are rebuilt after that.
