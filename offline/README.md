# Offline edition

Pipeline: `scripts/import_export.py` / `scripts/import_more_b.py` (Sefaria official export, per-text license check) -> `offline/build_offline.py` -> folder of plain files.

- No server, no `fetch`: every data file is a `<script>` that registers itself, so it works from `file://` and from a USB drive.
- Per section: `data/b/<book>/<sec>.js`. Search: `data/s/{b,c}_<3-letter-key>.js` (inverted index, `b` = base text, `c` = mefarshim), `meta.js`, `keys.js`.
- Size (325 books, with mefarshim index): about 1.2 GB, 36k files. `NO_COMM_INDEX=1 offline/make_all.sh` searches base texts only and is much smaller.
- Not included: Vilna-style daf layout, notes/Q&A, chavrusa, shiurim, topics, AI features (all need the server), and the other ~900 books of the live site (Yerushalmi, Tosefta, Responsa, Chasidut, Kabbalah, Musar ...). More families can be added by importing them with the same scripts and passing the output dir as another `--raw`.
- License: distribute free of charge only (CC-BY-NC / CC-BY-SA texts). `SOURCES.html` in the output lists every text.

## UI and search (v2)
- Reader: split view (text right, mefarshim of the selected segment left), keyboard (arrows, j/k, `/`), quick-jump box ("ברכות ב ע"א", "בראשית ג ה"), parsha menu, bookmarks + history (export/import file), copy segment (+mefarshim), print, fonts/spacing/width/themes (light, parchment, dark).
- Search: ranked (phrase and word closeness, base text before mefarshim, short passages first, plus a chosen order option), `"phrase"`, `-exclude`, prefix letters, full/defective spelling, starts-with, filter by category / book / commentator, result facets with counts, highlight in the reader, on-screen Hebrew keyboard, recent searches.
