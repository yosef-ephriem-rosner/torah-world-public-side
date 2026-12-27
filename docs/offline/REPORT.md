# Offline version: report of 27 December 2026 (trial build, not final)

## Result
| | basic | full |
|---|---|---|
| Seforim | 394 | 2,602 (with English) |
| Folder / zip | 324 MB / 244 MB | 1,518 MB / 1,136 MB (3 parts) |
| Full holy names left, by the builder's check | 0 | 0 |

File names and SHA-256: README.md. Windows test steps: TEST_WINDOWS.md.

## Done
* Merged main into claude/offline-version (all decided holy-name forms; no forms of my own).
* Builder: the name check now runs on whole lines and catches the new forms.
* Reader: author finder and author pages; a plain "needs internet" notice for shiurim.

## Tested, Linux, network off
| Test | Result, both sizes |
|---|---|
| test_reader.js (Chromium), test_firefox.py (Firefox ESR) | pass |
| test_search.js | 89 of 89 |
| test_words.js | 27 of 28 (known miss, SEARCH_TEST.md) |
| test_use.js, test_all.js | no errors; slowest search 4.9 s |
| compare_live.py | same words as the site (sample) |

The three parts of "full" hold exactly the 8,219 files of the built folder.

## Not tested
Windows, Edge, Safari, a real memory card, an old computer.

## Needs approval or a decision
1. **Handing over the zips.** Sending them as files in the builder's chat waits for a click and was not completed. They exist only in the builder's cloud container, which is deleted after a period of inactivity; then they must be built again (about 2 hours with the download).
2. **Live data:** `altbase/*.json` (Gemara without Steinsaltz on the site) was not changed by the holy-names run: 22 of 37 files, 64 places by names.py. The offline build changes them in its own copy only. Live data was not touched.
3. **Gilyonos** `halakhah-azamra-lishmecha` are held back: the permission did not cover copies on memory cards.

## Still coming before a final build
List of places without vowels, Bavli page layouts, newer search index.

No release was published and nothing was sent to anyone outside.
