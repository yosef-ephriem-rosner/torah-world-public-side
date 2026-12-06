# Finding more open, legal texts and shiurim (plan, 2026-12-06)

## Texts (mefarshim, rishonim, responsa)
1. **Already tried**: Sefaria export (per-version license). 1,176 books live; unknown-license versions skipped (see docs/reports/license-review.md). Biggest gap: ~706 Hebrew titles marked ASK (mostly NLI scans) - permission requests drafted, unsent. Sending those is the highest-yield step (NLI, Mechon Mamre, Torat Emet, tora.ws, FJMS).
2. **Hebrew Wikisource** (CC-BY-SA 4.0 for transcriptions; most base works are public domain). Not reachable from the Claude sandbox (Wikimedia blocks it), so discovery runs in GitHub Actions: workflow `Discover Hebrew Wikisource texts` -> artifact `discovered.json` (categories שו"ת, ראשונים, פרשנות..., counts, samples). Next: review, then an importer that pulls wikitext per page, keeps contributors, labels each version CC-BY-SA with page URL.
3. **Project Ben-Yehuda** public-domain dump (20k+ works, CC-free): mostly modern literature, little Torah - low value.
4. **Open Siddur** (CC0/CC-BY-SA): liturgy only.
5. **HebrewBooks / archive.org PD scans**: scans are public domain for pre-1900 books but OCR text needs our own OCR (Tesseract/Claude vision). Possible for key rishonim/responsa missing from Sefaria; rights of the *edition* must be checked per book.
6. Dicta / Tanach.us / Mechon Mamre: open-ish but need written permission - ask.

## Shiurim (audio)
- Only user-submitted with a rights attestation (already built), or openly licensed archive.org items (licenseurl CC/PD). archive.org search works from here, but results are mixed (many Christian items); needs a curated filter by uploader/subject. Next step: curated list review before adding.
- YUTorah / OU / Chabad / AllDaf: link out only, not copy.

## Built now
- Handwriting upload -> agent transcribes (docs/HW_AGENT.md).
