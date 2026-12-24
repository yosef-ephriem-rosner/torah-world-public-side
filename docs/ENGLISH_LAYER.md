# English layer (`en/` keys in R2)

Source: Sefaria's official bulk export only. Script: `scripts/import_en.py` (build, index, upload; each step can be run again and continues where it stopped).

## Files
- `en/<book-id>/<sec>.json` = `{"schema":1,"work":"<book-id>","sec":"<sec>","versions":[{"title","license","source","seg":{"1":"html"}}]}`. Segment numbers = the base text's 1-based segment numbers. HTML only `b i small big br strong em`, footnotes removed. At most 3 versions, best and most complete first.
- `en/index.json` = `{"schema":1,"books":{"<book-id>":{"secs","total","version"}}}`. While an upload is running it lists only books that are fully uploaded.

## What the page must state
- Each version: title, license, link to the source.
- **"Holy names abbreviated"**, and that footnotes were removed. This is a change to the text; CC-BY, CC-BY-SA and the NC licenses require saying that changes were made. CC-BY-SA texts stay CC-BY-SA after the change.
- CC-BY-NC versions must go if the site ever becomes commercial.

## Holy names in English
`scripts/divine_name/names_en.py` (run it to run its tests): G-d, L-rd / L-RD, Hashem (four-letter name in Latin letters, and Adonai), Elokim / Elokeinu ..., Shakkai, Kel, Kah. Hebrew inside the English goes through `names.rewrite`. The upload refuses any file in which `scan` still finds a forbidden form.
"El" on its own is changed only next to another name or after "the name"; other cases are ambiguous (place names such as Beth El).

## Not used
William Davidson / Steinsaltz and Koren (owner decision), licenses outside PD / CC0 / CC-BY(-SA) / CC-BY-NC(-SA), translations into other languages (the export files them under "English" with a `[fr]`-style mark), AI-made versions that say so, the emoji Megillah.

## Alignment rules
1. The Hebrew base version is cut again with our importers' rules; section ids must equal the live catalog, and 5 sections per book are compared with the live site. If one differs, all sections are compared and only identical ones get English.
2. Skipped: a section with more English than Hebrew segments; a complete version that is short in one section (unless lengths match well); a section whose segment lengths fit a numbering shifted by one better than ours.
3. These checks find structural errors, not every wrong translation. Reasons are logged per book in `<work>/reports/<book-id>.json`.
