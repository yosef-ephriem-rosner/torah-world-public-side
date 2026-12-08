# Site QA findings

| Page / URL | Problem | Severity | Status | Commit |
|---|---|---|---|---|
| Home, all pages (first load) | `/api/catalog` took 5-8 s (1233 R2 files read one after another); the page stayed blank until it finished. Now about 1.2 s. | high | fixed | 015dfb0 |
| Catalog size | `/api/catalog` is 4.4 MB uncompressed (567 KB brotli); 4 MB of it is `secLabels`. A slimmer catalog (labels loaded per book) would be faster still. | medium | open - needs decision (data/API shape change) | - |
| Home (HE) | Brand name shown twice in header and footer ("עולם התורה" + translated "Torah World"). | low | fixed | c0c1248 |
| Home (HE) | Feature cards "Listen, read transcripts, search them", "Torah sites & links", "YUTorah, OU, Chabad, Kol Halashon and more" stayed English. | medium | fixed | c0c1248 |
| Footer, handwriting link (HE) | "Handwriting to text" stayed English. | low | fixed | c0c1248 |
| Search (HE) | Empty search showed "Search:" and "Text & commentary (0)" in English. | low | fixed | c0c1248 |
| Reader (HE) | Line above the page ("Live layout ... click any part ...") stayed English. | medium | fixed | c0c1248 |
| Topics (EN+HE) | Every top-level topic showed "0" passages although its sub-topics have passages. Now shows the total of the topic and its sub-topics. | medium | fixed | c0c1248 |
| Reader side panel (HE) | Hint "Click a קטע to see its commentary..." was half English. | medium | fixed | 8dbabc8 |
| Topic cards (HE, 390 px) | English description wrapped inside the RTL line; the full stop ended up on the wrong side. | medium | fixed | 8dbabc8 |
| Home hero (EN+HE) | The "/" key hint looked like an empty box (light text on light key). | low | fixed | a78744c |
| Reader side panel (HE) | "N more on other parts of this segment" and button "Whole segment" stayed English. | medium | fixed | bd14412 |
| Reader side panel (HE) | Mefarshim buttons mixed Hebrew and English names (Kli Yakar, Malbim, Radak ...). Added Hebrew names for 18 well-known ones; the rest need a name list. | low | partly fixed | bd14412 |
| Reader Tanya (EN/HE) | Title "תניא · Part I; Likkutei Amarim / Title Page א": English section name inside a Hebrew label. Comes from catalog data. | low | open - needs decision (data) | - |
| `#/me` when logged out | The login modal stays open after moving to another page with back/forward. | low | open | - |
| `#/read/tanakh-genesis/999` | Unknown chapter silently shows chapter 1 (no message). | low | open - needs decision | - |
| Library menu (HE) | Group names such as "Minor Tractates", "Peninei Halakhah", "Rishonim halakhah" were English. Added Hebrew names for the 36 groups found in the catalog. | low | fixed | 91486dc |
| Home (EN) | "Mishna" vs "Mishnah": now "Mishnah" everywhere in the UI. | low | fixed | 91486dc |
| Topics (HE) | Search placeholder had English example words; now Hebrew. | low | fixed | 91486dc |
| All pages | Tab title was always the site name; chavrusa, shiurim, links, mefarshim, search, handwriting, topics now set their own. | low | fixed | 91486dc |
| Search (all) | Nonsense Latin input ("xyzzyq") is transliterated to a Hebrew word and returns 10 unrelated hits instead of "no results". | low | open - needs decision (search behaviour) | - |
| AI query help | Works (Workers AI, `via: ai-cf`, about 5 s). Question-style queries give weak results: the AI turns them into keyword guesses, some invented (e.g. "תלפיון שבת" for "phone on Shabbat"). | medium | open - needs decision (prompt / model change) | - |

Checked on the live site (EN and HE, 1280 px and 390 px): home, chavrusa, about, terms, privacy, bookmarks, shiurim, links, topics, mefarshim, search (Hebrew, Latin, empty), handwriting, readers for Genesis, Psalms, Mishnah Berakhot, Gemara Berakhot 2a, Shulchan Arukh OC, Tanya, shelf page, Ctrl+K palette, reference jump ("Berakhot 2a", "בראשית א:א"), verse side panel. No horizontal overflow, no console errors, no 4xx/5xx requests on any of them.
