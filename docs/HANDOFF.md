# Handoff: read this first (updated 2026-12-25, 01:45 Israel time)

One long session (session_01HZLTof1j3RB4GJBs1Q6pM1) did all of this. A new session can continue from this page alone.

## The owner's decisions
1. Priorities: registering the NPO is first. Right under it: better search and other gains for this site, and finding more legal seforim.
2. Image-to-text (OCR) is OFF until he says so. It is the heaviest user of his allowance. Order when it resumes: missing base seforim and mefarshim on them (Tanakh, Mishnah, Gemara, Yerushalmi, Tosefta, Midrash
   and all sefarim of the Tannaim and Amoraim, Rif, Rambam, Tur, Shulchan Aruch). Queue: `data/checklist/ocr_queue.json`.
3. Holy names are never spelled out, in Hebrew or English: always through `scripts/divine_name` (names.py, names_en.py). Photos show the print as it is, with a note.
4. Steinsaltz (William Davidson) English for the Gemara: yes, with a switch to block all Steinsaltz material.
5. Versions: General (default), Haredi, Haredi strict, plus Lean. Hidden books are in two groups: "Mizrahi and disputed" and "not Torah". Works of Geonim, Rishonim and gedolim always stay. The lists are a DRAFT until a rav checks them.
6. Kabbalah is off by default in the main search, with a line that says so and a switch.
7. Dicta seforim: he left the decision to the session; published with a warning line.
8. New books go live only with his yes. Warn him before any very heavy use of his allowance. No work on Shabbat. Leave out Mendelssohn, Frankel, Weiss and missionary material.
9. Future idea: an AI chavrusa in the site (slim Tavi AI, Sonnet 5.6 and maybe DeepSeek through an API). Not started. If the site charges money or runs ads, all NC-licensed texts (Steinsaltz too) must come off.

## Live now
| Part | Code | Data in R2 |
|---|---|---|
| English, 641 books | scripts/import_en.py, pack_en.py, docs/ENGLISH_LAYER.md | enpacks/ (en/ holds an early partial copy) |
| Photos of the printed page | scripts/scans/, workflow scans.yml | img/, scans/ |
| Vilna-style page, separate mefarshim joined to their base sefer | public/app.js (TZ_BOOKS, TZ_DEFAULT), public/companions.js | none |
| Versions | public/versions.js, docs/VERSIONS.md, tests/versions.mjs | altbase/ (Gemara text without Steinsaltz) |
| 375 Dicta seforim | scripts/dicta/import_dicta.py | packs/*-dicta-*, manifest/, catalog/dicta.json |
| Search: topic box, near-complete matches, Kabbalah switch | worker/search.js, topicInSearch in public/app.js, tests/search_questions.py, tests/search_compare.py | search/, topics/ |
| Source crawler, weekly | scripts/sources/, workflow source_crawler.yml | docs/sources/registry.json |

## Undo
* The whole site: redeploy commit 27aebdf (before this session).
* Dicta: delete R2 `catalog/dicta.json`. * Search index: copy `backups/search-manifest-before-dicta.json` over `search/manifest.json`. * Steinsaltz English: re-run pack_en.py without the Davidson version.

## Running when this was written
* GitHub: search index (run 51687599892), Shas photos (run 51686915603; it can be run again, finished pages are skipped).
* Session "Torah World: seforim finder (Motzei Shabbat)" wakes Saturday 26 December 18:00 and prepares more seforim; it does not publish.

## To do, in order
1. When the index finishes: check that search finds Dicta seforim and is not slower (tests/search_questions.py); if it fails, use the undo line.
2. Tie the Dicta mefarshim to the daf / siman, so that they appear beside the Gemara, Rambam and Shulchan Aruch (now they follow scan page numbers).
3. Fill the gaps: Tur Orach Chayim has only 227 simanim; Beit Yosef and Bach only Orach Chayim, Darkhei Moshe only Yoreh De'ah.
4. 67 Dicta volumes printed in 1930 or later: rights not checked, held back. The other ~690 Dicta volumes (responsa, halakhah, chasidut) are not imported.
5. More pages checked by eye; only a few of each kind were.
6. Permission letters (docs/sources/BEST_NEW.md table B): drafts only, he sends them himself.

## Good to know
* A push to main redeploys the live site; `[skip ci]` in the message avoids it.
* Cloudflare allows about 1,200 requests in 5 minutes for everything together; a job that seems stuck is usually waiting for that.
* OCR branches: claude/ocr-opus56 (runner, test result), claude/ocr-likkutim-devarim (3 pages), claude/ocr-baraita-mishkan (2 pages).
