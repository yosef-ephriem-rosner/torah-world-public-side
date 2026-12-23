# Other legally reusable Torah text sources (research 2026-12-15)

Gate used: docs/SOURCE_ONBOARDING.md (PD/CC0/CC-BY/CC-BY-SA/CC-BY-NC allowed; unknown = ASK). "Checked" = fetched from the Claude sandbox on 2026-12-15. Counts are live archive.org advancedsearch numbers from that day.

## Ranking table

| # | Source | Holds | License (evidence) | Format | Auto-import? | Risk |
|---|---|---|---|---|---|---|
| 1 | archive.org Hebrew scans (PD-flagged) | 13,931 Hebrew texts; 4,134 with a PD signal (150 `NOT_IN_COPYRIGHT`, 1,189 licenseurl publicdomain, 3,371 dated <1900; 3,291 of the pre-1900 have OCR text) | Per item: licenseurl / possible-copyright-status; pre-1900 print is PD (work), edition rights per item | DjVu/PDF scans + noisy OCR txt | Discovery yes (scripts/ia); text needs our own OCR + human review | Medium: metadata flags are uploader-set; OCR quality |
| 2 | Hebrew Wikisource | Large Hebrew corpus (already in plan) | CC BY-SA (transcriptions) + PD base works | wikitext via API | Yes, via Actions | Low-medium (share-alike, per-page check). Not re-verified here: API rate-limited (429) from sandbox |
| 3 | English Wikisource / Gutenberg / sacred-texts PD translations | e.g. Rodkinson Talmud (1918), JPS 1917 style translations | Wikisource: "public domain worldwide because the author died at least 100 years ago" (Author:Michael Levi Rodkinson page, search snippet) | wikitext / HTML / txt | Yes for Wikisource + Gutenberg | Low for pre-1931 works; later translations (Soncino, Danby) may be in copyright: check each |
| 4 | Tanach.us (UXLC) | Hebrew Tanakh with Masoretic detail, XML | "All biblical Hebrew text, in any format, may be viewed or copied without restriction" - https://tanach.us/License.html (checked 2026-12-15). Everything else (site, look and feel) (c) Tanach.us Inc., written permission needed. Asks for attribution; must not be called WLC | XML/ JSON-like, per book | Yes for the biblical text only | Low. Overlaps Sefaria Tanakh; value is as an extra edition |
| 5 | HuggingFace `mehdie/sefaria` | Sefaria dump snapshot (2023) | Card says cc-by-4.0, but Sefaria texts are per-text licensed, so the blanket label is WRONG for many texts | parquet/json | No: use Sefaria-Export directly with per-version license | High if used: blanket license mislabel |
| 6 | Dicta (dicta.org.il, HF `dicta-il`) | Tools, models, small datasets; rabbinic corpora behind the web tools | HF dataset `hebrew_suffix_verbal_forms` and dictabert models: CC BY-4.0 (search result, not fetched); UD PostRab treebank CC BY-SA 4.0. No open rabbinic full-text repo found | datasets/models | Only small linguistic datasets; no texts | Medium: GitHub org not reachable to confirm. ASK for corpus |
| 7 | Mechon Mamre | Tanakh, Mishneh Torah, Mishnah, Hebrew + English | "All of the material in this site is copyrighted ... You may use materials from this site only for your private study and teaching, not for publishing in any form, including any Web site ... Any other use requires written permission" - https://www.mechon-mamre.org/copy.htm (checked 2026-12-15). Homepage: "All texts on this site are free to use, subject to our copyright" | HTML | NO. Link out only; ASK (mtr at mechon-mamre.org per old list post) | Do not import without written permission |
| 8 | Open Siddur | Liturgy, some Tanakh/ sources | FAQ recommends CC0 for PD work, CC BY-SA for remixes; repo LICENSE: CC0 1.0 or CC BY 3.0 for texts, code LGPL (search results only; opensiddur.org returned 403 from sandbox) | TEI/XML (GitHub), site | Possibly; per-item license | Medium, unverified; liturgy only, small |
| 9 | Project Ben-Yehuda | Modern Hebrew literature, little Torah | Described as public domain (one search line; site unreachable) | HTML/txt | Not worth it | Low value |
| 10 | OpenITI | Arabic/Persian Islamicate corpus | Page says "contains almost exclusively Arabic texts"; license not stated on page | mARkdown | No | Irrelevant (only Judeo-Arabic maybe; nothing found) |
| 11 | HebrewBooks.org | ~tens of thousands of scans | Site returned 403; earlier notes say personal use only; archive.org has 0 items under its name | PDF | NO | Link out only; per-title PD check, ask owner |
| 12 | NLI / Bar-Ilan open data | NLI digitized books, Bar-Ilan Responsa (commercial) | data.nli.org.il unreachable (000). Bar-Ilan Responsa is commercial: not open | - | ASK | Already in ASK list (706 NLI scans) |
| 13 | Wikimedia Commons | PD scans of sefarim (djvu/pdf) feeding Wikisource | Per-file license templates (PD-old etc.); API reachable but rate-limited | PDF/djvu + metadata | Metadata yes; scans are what Wikisource already transcribes | Low, no new text |
| 14 | MaimonidesDigital, Zenodo | Not verified: zenodo.org 403, GitHub org endpoints blocked in sandbox | unknown | - | ASK / verify in Actions | Unknown, not assumed |

## Ranked by usable titles x learner value

1. **archive.org PD scans** - most titles by far (thousands), covers rishonim, responsa, chidushim missing from Sefaria. Costs OCR (Tesseract/vision) and human edition review. Value high.
2. **Hebrew Wikisource** - ready text, clean license, already planned. Highest value per effort once the importer exists.
3. **PD English translations** (Wikisource, Gutenberg, archive.org pre-1931) - huge value to learners (Rodkinson Talmud, older JPS Tanakh, Midrash Rabbah/Legends-era works). Few titles but heavily used.
4. **Tanach.us** - one very clean, explicitly free text; small count, overlaps Sefaria, useful as comparison edition with masoretic notes.
5. **Open Siddur** - cheap if the CC0/CC-BY per-item licenses hold; liturgy only. Verify from Actions.
Below: Dicta (ASK), Mechon Mamre (ASK, currently NOT allowed), HebrewBooks/NLI (ASK), HF sefaria mirror (avoid).

## Per-source notes

**archive.org.** Queries run: `mediatype:texts AND language:(Hebrew OR heb)` = 13,931; with `possible-copyright-status:NOT_IN_COPYRIGHT` = 784 (150 for language "Hebrew" strictly); `licenseurl:*publicdomain*` = 1,189; `licenseurl:*creativecommons*` = 1,552 (need per-item review: some are NC/ND; only CC0/BY/BY-SA/BY-NC pass our gate); dated <1900 = 3,371; union PD signal = 4,134; 1900-1930 and NOT_IN_COPYRIGHT = 237. English rabbinic NOT_IN_COPYRIGHT hits by subject were only 5 (subject tags too sparse; search by title instead). The existing scripts/ia/discover_books.py already uses these signals. Caveats: possible-copyright-status is uploader/Google-Books assigned; a pre-1900 date is the book's print date but a modern edition or critical apparatus may be separately protected; no hebrewbooks collection exists on archive.org (0 hits). Metadata is auto-importable, text is not (OCR). Many scans are Google Books digitization (`*goog` ids), usable as PD, but Google's terms ask for non-commercial use: we are non-commercial but note it.

**Hebrew Wikisource.** See docs/OPEN_SOURCES_PLAN.md. Not re-checked today (429 on the API after a burst, 301 on the home page). Use the Actions discovery workflow with a polite User-Agent.

**English Wikisource.** Rodkinson Talmud (1918) page: https://en.wikisource.org/wiki/Talmud_(Rodkinson). Wikisource notes translations or editions published later may be copyrighted. Gutenberg (reachable, 200) holds pre-1931 Jewish works; Gutenberg text is PD in the US but trademark rules apply to the name only.

**Tanach.us.** Quote and URL above. Because only the biblical Hebrew text is unrestricted, import the text only, not the site's notes, fonts or layout.

**HF mehdie/sefaria.** Card metadata `license: cc-by-4.0`, last modified 2023-05-01. This is a mirror of Sefaria; do not use its label as a license for individual texts.

**Dicta.** Licenses vary per resource (CC BY-4.0, odc-by, CC BY-SA for the treebank). No open Mishnah/Talmud text repository found. Treat the rabbinic corpus as ASK. Note models/datasets are tools for tagging, not learner-facing texts.

**Mechon Mamre.** The existing docs say "ask"; the live copy.htm now confirms it is stricter than that: private study only, not publishing on any web site. Do not import. Linking is expressly invited.

**Not reachable or not verified (blocked from this sandbox):** hebrewbooks.org (403), zenodo.org (403), opensiddur.org (403 via curl, search only), data.nli.org.il (no connection), projectbenyehuda.org (no connection), GitHub orgs (API blocked by the session), Wikimedia API (429 after a burst). Everything depending on these is "unknown = ask" until checked from GitHub Actions.

## Recommended next steps
1. Run scripts/ia/discover_books.py in Actions, then hand-review the top ~200 by downloads for edition rights.
2. Build the Hebrew Wikisource importer.
3. Add a small PD-translation list (Rodkinson, JPS 1917, Gutenberg Jewish titles) with per-title license rows.
4. Add Tanach.us as an extra Tanakh edition (text only, attribution).
5. Send ASK mails (only with owner approval): Mechon Mamre, Dicta, NLI. None sent here.
