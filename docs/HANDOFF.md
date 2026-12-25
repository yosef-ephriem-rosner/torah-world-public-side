# Handoff: read this first (updated 2026-12-25, 02:45 Israel time)

One long session (session_01HZLTof1j3RB4GJBs1Q6pM1) did all of this. A new session can continue from this page alone.

## The owner's decisions
1. Priorities: registering the NPO is first. Right under it: better search and other gains for this site, and finding more legal seforim.
2. Image-to-text (OCR): ONE thread is on since 25 December (his word), branch claude/ocr-likkutim-devarim, with full training data for a later model of our own (docs/OCR_TRAINING.md on that branch). More threads only when he says so: it is the heaviest user of his allowance (about $0.22 a page). Order when it resumes: missing base seforim and mefarshim on them (Tanakh, Mishnah, Gemara, Yerushalmi, Tosefta, Midrash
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
| 391 Dicta seforim (16 of them printed after 1929, but by authors who died before 1926: Beit Yaakov and Torat Gittin of the Netivot, Chefetz Hashem, Chidushei Rabbeinu Chaim HaLevi, Mahari Asad, Gevurot Shmonim, Minchat Netanel, Merkevet HaMishneh 1-2, Nachalat David 1-3, Panim Yafot, Torat Chaim 1-2, Vayizra Yitzchak) | scripts/dicta/import_dicta.py | packs/*-dicta-*, manifest/, catalog/dicta.json |
| Search: topic box, near-complete matches, Kabbalah switch | worker/search.js, topicInSearch in public/app.js, tests/search_questions.py, tests/search_compare.py | search/, topics/ |
| Chavrusa: match now, weekly times, scheduling, invite link, call inside the site with the same page on both screens | worker/chavrusa.js, public/chavrusa.js, tests/chavrusa_* | D1 tables chav_* (made on first use) |
| 372 Dicta mefarshim placed (270 whole, 102 only where they clearly quote a line) on the daf / siman / perek ("More mefarshim on this page") | scripts/tie/, public/companions.js, docs/tie/report.json | tie/ |
| Source crawler, weekly | scripts/sources/, workflow source_crawler.yml | docs/sources/registry.json |

## Undo
* The whole site: redeploy commit 27aebdf (before this session).
* The 16 later volumes: put the earlier list back (R2 `catalog/dicta.json`, without them) and `backups/search-manifest-1637-books.json` over `search/manifest.json`. * Mefarshim placed on the page: delete the R2 `tie/` keys. * Dicta: delete R2 `catalog/dicta.json`. * Search index: copy `backups/search-manifest-before-dicta.json` over `search/manifest.json`. * Steinsaltz English: re-run pack_en.py without the Davidson version.

## Running when this was written
* Shas photos: all 37 tractates. The Vilna scan (all free copies come from one Duke volume) lacks Kiddushin 42b-82b; those 81 pages come from the Zhitomir 1857 print (data/scans/extra.json). Only Shevuot 3b and 4a have no photo.
* Session "Torah World: seforim finder" (session_01HZLToeQbh3RUZGR5FucBJN) works on the Tur gaps and the missing titles until Friday 15:00, and again from Saturday 26 December 18:00. It does not publish. Never start its scheduled task by hand: that opens a new session without the repository.

## To do, in order
1. Tur gaps: DONE on 25 December (scripts/gaps, docs/gaps/REPORT.md; R2 catalog/zz-gaps-tur.json). To undo: delete that catalog file and copy backups/tur-before-gaps/** back over packs/ and manifest/. The four reference seforim (Sefer HeArukh, Machberet Menachem, Shem HaGedolim, Devash LeFi) are live too, with his yes (R2 catalog/zz-gaps-reference.json). After any change of these books rebuild the search index with force for them.
2. 19 Dicta seforim are not placed on a page (list in docs/tie/report.json).
3. Chavrusa: about one call in ten may not connect directly, because of strict networks (estimate, not measured); then the page offers an outside room (meet.ffmuc.net, no login). A relay (Cloudflare TURN, free up to a limit) would fix it, but needs a key made by the owner.
4. 51 Dicta volumes printed in 1930 or later stay held back: the author died after 1925, is not surely identified (Birkat Avraham, Tiferet Banim, Chidud Halacha), or the edition itself is newer work (Tosafot HaRosh Kiddushin, 1952). Rav Hillman (d. 1953), Rav Elchonon Wasserman (d. 1941), Rav M. M. Epstein (d. 1933) and Rav Walkin (d. 1942) are probably free in Israel (70 years), but American law counts 95 years from printing for many of them, and the site is hosted by an American company: ask a lawyer before adding. The other ~690 Dicta volumes (responsa, halakhah, chasidut) are not imported.
5. More pages checked by eye; only a few of each kind were.
6. Permission letters (docs/sources/BEST_NEW.md table B): drafts only, he sends them himself.

## Good to know
* A push to main redeploys the live site; `[skip ci]` in the message avoids it.
* Cloudflare allows about 1,200 requests in 5 minutes for everything together; a job that seems stuck is usually waiting for that.
* OCR branches: claude/ocr-opus56 (runner, test result), claude/ocr-likkutim-devarim (3 pages), claude/ocr-baraita-mishkan (2 pages).
