# License review (content D)

Generated 2026-12-03 by `scripts/audit_licenses.py` from Sefaria's official export (`books.json` + range-read of every version file, 11,764 versions). Machine-readable: `docs/content_d/license-review.json` (every skipped version is listed there). Not legal advice: it is research on what each publisher published; where a site blocked automated fetches (HTTP 403) that is stated and nothing is guessed.

## Rule used

Sefaria does NOT grant anything for 'unknown'/empty versions: it says the status is unverified and only advises developers to assume at least CC-BY-NC duties. That is a caution, not a license, so this site keeps every unknown/None/CC-BY-NC-ND version skipped unless the original publisher's own terms prove it open. CC-BY-NC-ND is not in Sefaria's list at all (the ND clause forbids the adaptation we do: re-segmenting and aligning text), so it is NOT allowed.

- https://developers.sefaria.org/docs/usage-of-our-name-and-logo - checked 2026-12-03 - HTTP 200 (page dated 2026-11-30)
  - "Texts with no noted license have not yet had their copyright status verified by Sefaria."
  - "In some cases, the license on a text is designated as unknown. In those cases, developers should assume the same legal requirements as CC-BY-NC unless clarified otherwise."
  - "Texts in the public domain can be reused without restriction."
  - "Texts with a Creative Commons license may carry requirements to give attribution, share derived work, or limit usage in commercial contexts."
  - "Each version of a text has its own license."
- https://developers.sefaria.org/docs/general-faq - checked 2026-12-03 - HTTP 200 (page dated 2026-07-28)
  - "A few can be used only for noncommercial purposes (CC-BY-NC)."
  - "whereas the community translations are in the commons (with a CC0 license), the printed editions may carry a more restrictive license."
- https://github.com/Sefaria/Sefaria-Export/blob/master/LICENSE.md - checked 2026-12-03 - HTTP 200
  - "Each text is licensed separately, so there is no overall license for this repository."
  - "You can find the license for each text in their JSON versions under the `license` field."
  - "This is generally either "Public Domain", "CC0", "CC-BY", "CC-BY-SA" or "CC-BY-NC"."
- https://help.sefaria.org/hc/en-us/articles/18490043237148 - checked 2026-12-03 - HTTP 403 (blocked for automated fetch); only a search-engine summary was available

## Counts

| Language | License value | Versions |
|---|---|---|
| English | CC-BY | 708 |
| English | CC-BY-NC | 437 |
| English | CC-BY-NC-ND | 39 |
| English | CC-BY-NC-SA | 1 |
| English | CC-BY-SA | 71 |
| English | CC0 | 1343 |
| English | None | 107 |
| English | Public Domain | 665 |
| English | unknown | 1055 |
| Hebrew | CC-BY | 294 |
| Hebrew | CC-BY-NC | 612 |
| Hebrew | CC-BY-SA | 245 |
| Hebrew | CC0 | 88 |
| Hebrew | None | 38 |
| Hebrew | PD | 140 |
| Hebrew | Public Domain | 5038 |
| Hebrew | unknown | 883 |

## Verdicts (skipped / unclear versions, by group)

| Language | Verdict | Versions | Titles |
|---|---|---|---|
| English | ASK | 327 | 222 |
| English | NOT ALLOWED | 874 | 499 |
| Hebrew | ASK | 773 | 706 |
| Hebrew | NOT ALLOWED | 144 | 112 |
| Hebrew | SAFE | 4 | 4 |

SAFE = importable now (done for 4 titles), ASK = permission/clarification needed (request text drafted), NOT ALLOWED = no basis to use. Titles are counted once per verdict class (a title can have several versions).

## Researched groups

### Hebrew - National Library of Israel (NLI scans)  -  518 versions, 506 titles  -  **ASK**

License values: {'unknown': 497, 'None': 21}

~520 Hebrew versions (scans/OCR of printed editions: Abarbanel Tel Aviv 1960, Senlake 2019 editions, ...) have license 'unknown'. NLI rights are decided per item (not one library-wide license) and the NLI terms page could not be read, so neither public-domain status of each edition nor NLI's claim over scans/OCR is proven. Many of these editions are 20th-century typesettings.

Examples: Abarbanel on Amos [Abarbanel, Tel Aviv 1960]; Abarbanel on Ezekiel [Abarbanel, Tel Aviv 1960]; Abarbanel on Habakkuk [Abarbanel, Tel Aviv 1960]; Abarbanel on Haggai [Abarbanel, Tel Aviv 1960]

What the source says:
- https://www.nli.org.il/en/discover/about/terms-of-use - checked 2026-12-03 - HTTP 403 - NLI blocks automated fetches, terms not read
- https://www.nli.org.il/en/discover/manuscripts/hebrew-manuscripts/terms-of-use - checked 2026-12-03 - HTTP 403 (blocked); a search-engine snippet says each collection sets its own terms and one NLI page says 'you may use this item freely for any purpose ... provided that proper credit is given' for items the library itself owns

Draft permission request:

> Subject: Permission to reuse digitized texts from the NLI collection (non-commercial)
> 
> We run a free, non-commercial Torah-learning website. We would like to display the OCR text of the following NLI items next to their public-domain base texts, with full credit to the National Library of Israel and a link to each item: <list of NNL_ALEPH ids>. Please tell us (1) whether these items are free of copyright, (2) whether NLI claims any rights over its scans/OCR, and (3) the credit line you want.


### English - Sefaria (own/community)  -  327 versions, 222 titles  -  **ASK**

License values: {'unknown': 257, 'None': 70}

Versions uploaded to Sefaria itself (user/community uploads, drafts such as 'Abarbanel Chapter 3 - Orim Ged') with no license. Sefaria says it has not verified them; the contributor's rights are unknown.

Examples: Abarbanel on I Samuel [The Biblical Exegesis of Don Isaac Abrab]; Abarbanel on Torah [The Biblical Exegesis of Don Isaac Abrab]; Abudarham [Rabbi Mark Greenspan, 2023]; Annotations of Maharatz Chajes on Mishneh Torah, Repentance [Sefaria Community Translation]

What the source says:
- https://developers.sefaria.org/docs/usage-of-our-name-and-logo - checked 2026-12-03 - HTTP 200
  - "Texts with no noted license have not yet had their copyright status verified by Sefaria."

Draft permission request:

> Subject: License status of Hebrew versions marked 'unknown'
> 
> We use the official Sefaria export for a free non-commercial learning site and import only versions with a clear license. For the versions in the attached list (title + versionTitle) the license field is 'unknown' or empty. Can you tell us the license or the contributor's permission for any of them, so we may include them with attribution?


### Hebrew - Sefaria (own/community)  -  98 versions, 96 titles  -  **ASK**

License values: {'unknown': 93, 'None': 5}

Versions uploaded to Sefaria itself (user/community uploads, drafts such as 'Abarbanel Chapter 3 - Orim Ged') with no license. Sefaria says it has not verified them; the contributor's rights are unknown.

Examples: Abarbanel on I Kings [Abarbanel Chapter 3 - Orim Gedolim]; Ali Be'er on Revealment and Concealment in Language [Gilui v'Kisui Ba'lashon, Midrasha Oranim]; Arukh HaShulchan [Aruch HaShulchan]; Baal HaSulam's Introduction to Zohar [Baal HaSulam's Introduction to Zohar, ed]

What the source says:
- https://developers.sefaria.org/docs/usage-of-our-name-and-logo - checked 2026-12-03 - HTTP 200
  - "Texts with no noted license have not yet had their copyright status verified by Sefaria."

Draft permission request:

> Subject: License status of Hebrew versions marked 'unknown'
> 
> We use the official Sefaria export for a free non-commercial learning site and import only versions with a clear license. For the versions in the attached list (title + versionTitle) the license field is 'unknown' or empty. Can you tell us the license or the contributor's permission for any of them, so we may include them with attribution?


### Hebrew - fjms.genizah.org  -  50 versions, 50 titles  -  **ASK**

License values: {'unknown': 50}

50 Hebrew versions ('Friedberg Edition' commentaries on Mishneh Torah) are 'unknown'. The portal terms limit images/data to registered research use and forbid commercial use and copying; related data is copyrighted to 'their respective authors'. NOTE the contradiction: ~1,420 other versions from the same source are labelled Public Domain in the export and are already on the site (e.g. the Friedberg Edition base of Maaseh Rokeach books). Those were allowed by Sefaria's license field, but the portal terms above do not themselves release the transcriptions - they are listed under 'allowed but inconsistent' and a confirmation is requested.

Examples: Ben Aryeh on Mishneh Torah, Defilement by Leprosy [Friedberg Edition]; Ben Aryeh on Mishneh Torah, Heave Offerings [Friedberg Edition]; Hasagot HaRa'avad on Mishneh Torah, Levirate Marriage and Release [Friedberg Edition]; Hasagot HaRa'avad on Mishneh Torah, Virgin Maiden [Friedberg Edition]

What the source says:
- https://fjms.genizah.org/ - checked 2026-12-03 - HTTP 200 (portal registration Terms of Use, not a text license)
  - "I confirm that I shall not use any image, data or information displayed in the site for commercial use of any kind"
  - "I will not download, store, copy, print, reproduce or publish any of these images"
  - "No commercial or other use of this material is allowed"

Draft permission request:

> Subject: Use of Friedberg Edition Mishneh Torah texts
> 
> We run a free, non-commercial learning site and show Hebrew text of Maimonides' Mishneh Torah and its commentaries taken from the Sefaria export, whose source line points to fjms.genizah.org. Please confirm in writing (1) that the transcribed text of the Friedberg Edition may be reused non-commercially with credit to FJMS, and (2) which of the commentaries are in the public domain. We will credit 'Friedberg Jewish Manuscript Society' on each page.


### Hebrew - Mechon Mamre  -  42 versions, 42 titles  -  **ASK**

License values: {'unknown': 42}

42 versions (Yerushalmi from Mechon-Mamre, Ba'al HaTurim, ...) are 'unknown'. The current copyright page cannot be read from this environment; the only evidence is a 2006 secondary quote that all material is copyrighted and needs written permission. The 67 versions labelled Public Domain from this source are already used (Tanakh/Mishneh Torah base texts); they stay, flagged for confirmation.

Examples: Ba'al HaTurim on Genesis [Baal HaTurim 44Ñ18]; Jerusalem Talmud Avodah Zarah [Mechon-Mamre]; Jerusalem Talmud Bava Batra [Mechon-Mamre]; Jerusalem Talmud Bava Kamma [Mechon-Mamre]

What the source says:
- https://www.mechon-mamre.org/copyright/cpyright.htm - checked 2026-12-03 - HTTP 403 - site blocks automated fetches, terms not read
- https://lists.ibiblio.org/sympa/arc/b-hebrew/2006-07/msg00359.html - checked 2026-12-03 - search-engine summary of a 2006 mailing-list post (secondary, old)
  - "(summary) the site says all its material is copyrighted and other uses need written permission from the site"

Draft permission request:

> Subject: Permission to reuse Mechon Mamre texts (non-commercial)
> 
> We run a free non-commercial Torah-learning site. May we display the Hebrew texts of the Jerusalem Talmud, Mishneh Torah and Ba'al HaTurim from mechon-mamre.org (already present in Sefaria's export) with a credit and link to Mechon Mamre on every page? Please tell us the current license.


### Hebrew - Wikisource  -  23 versions, 21 titles  -  **ASK (the 4 pre-1900 works that were cleared are a separate SAFE group)**

License values: {'unknown': 23, 'None': 4}

Hebrew Wikisource text is CC BY-SA 4.0 (attribution + share-alike) and the community policy accepts works whose copyright expired (70 years after the author's death). Importable now (labelled 'CC-BY-SA 4.0 (Wikisource text licence; Sefaria's own license field says: unknown)' in the Sources panel): Sifra (Venice 1545), Malbim Ayelet HaShachar, Targum Sheni on Esther (Berlin 1898), Shulchan Arukh Introduction (Venice 1565) - pre-1900 editions, authors long dead. Not imported: works of 20th-century authors or transcriptions with unclear status (Orot HaTeshuvah/Orot footnotes - R. Kook; Kahana apocrypha 1937; Buber footnotes; Machzor Edot HaMizrach; Shemonah Kevatzim; Nefesh David on Zohar) and items already present via another version.

Examples: Arukh HaShulchan [Aruch HaShulchan  Chelek 218  Siman 1]; Avodat HaKodesh (Ibn Gabbai) [Wikisource]; Beur HaGra on Shulchan Arukh, Orach Chayim [ביאור הגרא על אורח חיים]; Buber footnotes on Midrash Mishlei [מדרש משלי - בובר]

What the source says:
- https://he.wikisource.org/wiki/ויקיטקסט:זכויות_יוצרים - checked 2026-12-03 - HTTP 200 (page last edited 2 April 2025)
  - "הטקסט מוגש בכפוף לרישיון Creative Commons ייחוס-שיתוף זהה 4.0; ייתכן שישנם תנאים נוספים."
  - "כל תרומה שלך לוויקיטקסט מפורסמת תחת רישיון ייחוס ושיתף זהה 4.0 של Creative Commons"
- https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use - checked 2026-12-03 - HTTP 200 (truncated)
  - "Share and Reuse our articles and other media under free and open licenses."

Draft permission request:

> Subject: Rights of Hebrew Wikisource transcriptions
> 
> We reuse Hebrew Wikisource text under CC BY-SA 4.0 with attribution. For <title> please confirm that the underlying work is in the public domain (author, year of death).


### Hebrew - Torat Emet  -  25 versions, 25 titles  -  **ASK**

License values: {'unknown': 25}

25 versions from the Torat Emet freeware collection are 'unknown' while 374 other versions of the same project carry CC-BY-NC and 142 Public Domain in the export (already used). The project's own license statement could not be read; 'freeware' appears only in the domain name. A search-engine summary of a third-party page says the project texts are 'mainly under CC and GFDL licenses' (low-quality secondary source). Not proven for these 25.

Examples: Bartenura on Mishnah Mikvaot [Torat-Emet]; Hasagot HaRa'avad on Mishneh Torah, Agents and Partners [ToratEmet]; Hasagot HaRa'avad on Mishneh Torah, Divorce [ToratEmet]; Hasagot HaRa'avad on Mishneh Torah, Neighbors [ToratEmet]

What the source says:
- http://www.toratemetfreeware.com/ - checked 2026-12-03 - HTTP 200 but the page body could not be decoded; no license text readable
- https://www.toratemet.co.il - checked 2026-12-03 - HTTP 200, no terms/about/copyright page found

Draft permission request:

> Subject: License of Torat Emet texts
> 
> We run a free non-commercial learning site and use Torat Emet texts (via Sefaria). Please send us the license under which the texts (Mishneh Torah with Maggid Mishneh/Lechem Mishneh/Hasagot HaRa'avad, Zohar Menukad, Shemirat HaLashon, Rashi on Avot, ...) may be redistributed, and the credit line you want.


### Hebrew - HebrewBooks  -  8 versions, 8 titles  -  **NOT ALLOWED**

License values: {'unknown': 8}

8 unknown versions OCR'd from HebrewBooks scans. Terms unreadable; scans of newer books can be in copyright. Not imported.

Examples: Arukh HaShulchan [ סימן ב [דין שחיטת כותי ושחיטת רשע ובו כ]; Genesis [Tanakh in Yiddish. Translated by Ch. Neu]; Hilkhot Talmud Torah [דפוס לבוב תקנט]; Mitpachat Sefarim [Matpachas Seforim first ed.]

What the source says:
- https://hebrewbooks.org - checked 2026-12-03 - HTTP 403 (blocked), terms not read

Draft permission request:

> Subject: Reuse of HebrewBooks OCR text
> 
> May the OCR text of the listed public-domain titles be displayed on a free non-commercial learning site with credit?


### Hebrew - mobile.tora.ws  -  8 versions, 8 titles  -  **ASK**

License values: {'unknown': 8}

8 'unknown' versions; ~300 other 'On Your Way' versions are labelled Public Domain in the export (already used, e.g. Mishnah Berurah, Or HaChaim on Genesis). The app shows no license statement, so the PD label rests only on Sefaria's field - flagged 'allowed but inconsistent'.

Examples: Bartenura on Mishnah Terumot [Bartenura on Mishnah Terumot temp]; Da'at Tevunot [ספר דעת תבונות]; Gevurot Hashem [OYW]; Malbim Beur Hamilot on Psalms [On Your Way - new]

What the source says:
- https://mobile.tora.ws/ - checked 2026-12-03 - HTTP 200, only UI labels of 'On Your Way' (ובלכתך בדרך), no owner or license shown

Draft permission request:

> Subject: License of the 'On Your Way' (ובלכתך בדרך) Hebrew texts
> 
> We run a free non-commercial learning site. Please confirm the license/ownership of the texts distributed in the 'On Your Way' app (mobile.tora.ws) and whether they may be reused with credit.


### Hebrew - Koren / William Davidson (Steinsaltz)  -  7 versions, 7 titles  -  **NOT ALLOWED (unknown) / allowed ones: CC-BY-NC as published**

License values: {'None': 1, 'unknown': 6}

7 Hebrew versions marked William Davidson/Koren are 'unknown' (e.g. Jerusalem Talmud 'William Davidson Edition'): the CC-BY-NC release covers the Davidson digital edition of the Bavli only, so other Koren material is all-rights-reserved. The 116 CC-BY-NC Koren versions already on the site are the Davidson Bavli and are kept (non-commercial + attribution).

Examples: Bava Kamma [httpskorenpub.co.ilcollectionsthe-noe-ed]; Jerusalem Talmud Shekalim [William Davidson Edition - Hebrew]; Kiddushin [httpskorenpub.co.ilcollectionsthe-noe-ed]; Steinsaltz on Jerusalem Talmud Shekalim [William Davidson Edition - Hebrew]

What the source says:
- https://www.sefaria.org/william-davidson-talmud - checked 2026-12-03 - search-engine summary: 'released with a CC BY-NC license by Koren Publishers'; Koren says explanatory notes, vowelized text in Koren font and the Daf Vilna Menukad 'remain proprietary to Koren Publishers Jerusalem'
- https://korenpub.com/ - checked 2026-12-03 - HTTP 200, footer '© 2026 Koren Publishers. All Rights Reserved.', Terms page not read

Draft permission request:

> Subject: Koren material on Sefaria
> 
> Please confirm which Koren/Steinsaltz Hebrew texts besides the Talmud Bavli William Davidson edition are licensed CC BY-NC.


### Hebrew - benyehuda.org  -  5 versions, 5 titles  -  **ASK**

License values: {'unknown': 5}

5 versions (Cassuto on Genesis/Exodus etc., Jerusalem 1951-53). Ben-Yehuda lets works marked public domain be used for any purpose, and Cassuto died in 1951 (70 years ended 2021), but the listing/marking of these specific works at Ben-Yehuda was not verified and the 1950s editions' status in other jurisdictions is not proven. Keep skipped until the Ben-Yehuda page for each work shows 'נחלת הכלל' (the public_domain_dump repository is the allowed bulk source).

Examples: Cassuto on Exodus [Jerusalem, 1951]; Cassuto on Genesis [Jerusalem, 1953]; Hypothetica [Tel Aviv, 1936]; Introductions to Amoraic Literature [Jerusalem, 1962]

What the source says:
- https://benyehuda.org/page/about - checked 2026-12-03 - HTTP 200 (Hebrew)
  - "מותר לעשות בהן כל שימוש, לרבות שימוש מסחרי (for works marked 'נחלת הכלל')"
  - "שבעים שנה מסוף שנת מות המחבר (Israeli copyright term)"
  - "אי אפשר להוריד את המאגר במלואו או להפיץ אותו הלאה (whole repository, not public-domain dump)"

Draft permission request:

> Subject: Cassuto commentary on Genesis/Exodus
> 
> Please confirm that the Ben-Yehuda texts of U. Cassuto's commentaries are marked public domain (נחלת הכלל) so we may reuse them with credit to the Ben-Yehuda Project.


### Hebrew - Open Siddur  -  4 versions, 3 titles  -  **ASK**

License values: {'unknown': 4}

4 unknown versions (Megillat Antiochus, Kabbalat Shabbat...) vs 39 Public Domain/CC0 ones from the same project already used. Per-item licenses are on each page; not readable from here.

Examples: Kabbalat Shabbat [Siddur Sefas Yisroel- Kabbolas Shabbos]; Megillat Antiochus [the Open Siddur Project]; Megillat Antiochus [the Open Siddur Project - Aramaic]; Perek Shirah [ Perek Shirah]

What the source says:
- https://opensiddur.org - checked 2026-12-03 - HTTP 403 (blocked)

Draft permission request:

> Subject: license of <title> on the Open Siddur Project
> 
> Please confirm the license of the listed item.


### Hebrew - Daat  -  3 versions, 3 titles  -  **NOT ALLOWED**

License values: {'unknown': 3}

3 unknown versions; terms unreadable. The 38 'Public Domain' versions with a Daat source are flagged.

Examples: Ba'al HaTurim on Genesis [Unknown]; Ibn Ezra on Habakkuk [bIbn Ezra on Habakkukb- Daat]; Pesach Haggadah Edot Hamizrah [Pesach Haggadah]

What the source says:
- https://www.daat.ac.il/ - checked 2026-12-03 - unusable response (status 247, empty body)

Draft permission request:

> Subject: permission to reuse Daat texts
> 
> May the texts listed be shown on a free non-commercial learning site with credit?


### Hebrew - Chabad / Kehot  -  3 versions, 3 titles  -  **NOT ALLOWED**

License values: {'None': 1, 'unknown': 2}

Kehot's terms reserve reproduction and distribution (the order quote above is cut at the point the tool truncated it). No license for the vocalized editions was found. Kept skipped; the 9 CC-BY-NC Kehot versions in the export stay allowed only because of the explicit CC-BY-NC field and are flagged.

Examples: Hilkhot Talmud Torah [Vocalized Edition - Kehot Publication So]; Piskei HaSiddur [Vocalized Edition - Kehot Publication So]; Seder Birkat HaNehenin [Vocalized Edition - Kehot Publication So]

What the source says:
- https://store.kehotonline.com/Terms.asp - checked 2026-12-03 - HTTP 200
  - "Permission is granted to electronically copy and print hard copy portions of this site for the sole purpose of placing an"
  - "Any other use, including but not limited to the reproduction, distribution, display or transmission"
  - "You may not ... use any data mining, robots, or similar data gathering or extraction methods"

Draft permission request:

> Subject: Permission to display Kehot texts
> 
> We run a free non-commercial learning site. May we show the Hebrew text of <title> (Kehot Vocalized Edition) with full credit and a link to Kehot?


### Hebrew - Wikisource (reviewed: pre-1900 works, imported)  -  4 versions, 4 titles  -  **SAFE**

License values: {'unknown': 4}

Cleared: Hebrew Wikisource text is CC BY-SA 4.0 and these are pre-1900 editions of long-dead authors (Sifra Venice 1545, Malbim Ayelet HaShachar, Targum Sheni on Esther Berlin 1898, Shulchan Arukh Introduction Venice 1565). Imported with attribution; label stored per version.

Examples: Malbim Ayelet HaShachar [Wikisource Edition]; Shulchan Arukh, Introduction [Venice, 1565]; Sifra [Venice 1545]; Targum Sheni on Esther [Berlin, 1898]

What the source says:
- https://he.wikisource.org/wiki/ויקיטקסט:זכויות_יוצרים - checked 2026-12-03 - HTTP 200 (page last edited 2 April 2025)
  - "הטקסט מוגש בכפוף לרישיון Creative Commons ייחוס-שיתוף זהה 4.0; ייתכן שישנם תנאים נוספים."
  - "כל תרומה שלך לוויקיטקסט מפורסמת תחת רישיון ייחוס ושיתף זהה 4.0 של Creative Commons"
- https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use - checked 2026-12-03 - HTTP 200 (truncated)
  - "Share and Reuse our articles and other media under free and open licenses."

## Long tail (not individually researched): default verdict NOT ALLOWED

No license statement was found or researched individually: Sefaria marks the license 'unknown'/empty/CC-BY-NC-ND and says the status is unverified. A single-source or person-level group (e.g. an individual translator, a small website) needs the owner's own permission - draft a request per owner from the 'all' list before ever importing.

| Language | Group / source | Versions | Titles | License values | Example |
|---|---|---|---|---|---|
| English | Chavruta Chats Traduções | 109 | 106 | {'unknown': 108, 'None': 1} | A New Israeli Commentary on Pirkei Avot [Publicado em 5784, Saymon Pire] |
| English | National Library of Israel (NLI scans) | 100 | 96 | {'None': 3, 'unknown': 97} | Bamidbar Rabbah [Der Midrasch Bemidbar Rabba. Z] |
| English | talmud.de (German translations) | 46 | 43 | {'unknown': 46} | Deuteronomy [Der Pentateuch, übersetzt und ] |
| English | www.torontotorah.com | 40 | 40 | {'unknown': 40} | Abarbanel on Torah [YU Torah miTzion Beit Midrash] |
| English | www.levangile.com | 39 | 39 | {'unknown': 39} | Amos [La Bible, Traduction Nouvelle,] |
| English | serjudio.com | 39 | 39 | {'CC-BY-NC-ND': 39} | Amos [Tanaj Español, trans. Rav Yehu] |
| English | fr | 38 | 38 | {'unknown': 38} | Amudei Yerushalayim on Jerusalem Talmud Avodah Zarah [[fr]] |
| English | www.amazon.com | 28 | 27 | {'unknown': 28} | Bamidbar Rabbah [Rabbi Dr. David Mevorach Seide] |
| English | Chabad / Kehot | 25 | 18 | {'unknown': 25} | Kinnot for Tisha B'Av (Ashkenaz) [The Koren Ani Tefillah Siddur ] |
| English | learn.conservativeyeshiva.org | 11 | 9 | {'unknown': 11} | Avodah Zarah [Daf Shevui] |
| Hebrew | www.hebrew.grimoar.cz | 9 | 9 | {'unknown': 9} | Avodat HaKodesh (Ibn Gabbai) [Avodat HaKodesh] |
| English | Koren / William Davidson (Steinsaltz) | 9 | 6 | {'unknown': 9} | Bava Metzia [German [de]] |
| Hebrew | www.orhaganuz.co.il | 9 | 1 | {'unknown': 9} | Likutei Halakhot [Likutei Halachot] |
| English | Wikisource | 8 | 6 | {'unknown': 8} | Kol HaTor [Kol HaTor temp] |
| English | truekabbalah.com | 8 | 1 | {'unknown': 8} | The Beginning of Wisdom [El Principio de la Sabiduría 2] |
| Hebrew | www.iranjewish.com | 7 | 7 | {'unknown': 7} | Deuteronomy [Persian translation by Mashall] |
| English | Machine translation (Google / AI) | 7 | 7 | {'unknown': 7} | Haamek Davar on Exodus [Google translate] |
| Hebrew | not available | 7 | 7 | {'unknown': 4, 'None': 3} | Reshimot Shiurim on Horayot [pending] |
| English | JPS | 6 | 6 | {'unknown': 6} | Bekhor Shor [abbreviated] |
| English | www.halakhah.com | 6 | 3 | {'unknown': 6} | Eruvin [Hakakhah.com] |
| English | targum.info | 5 | 5 | {'unknown': 5} | Aramaic Targum to Lamentations [Translated by C. M. M. Brady] |
| English | f | 5 | 5 | {'unknown': 5} | Ben Yehoyada on Berakhot [[fr]] |
| Hebrew | he.wikipedia.org | 5 | 5 | {'unknown': 5} | Birkat Hamazon [Sheva Brachot] |
| English | v | 5 | 5 | {'unknown': 5} | Kaf HaChayim on Shulchan Arukh, Orach Chayim [[fr]] |
| English | www.sacred-texts.com | 5 | 5 | {'unknown': 5} | Mishnah Ta'anit [Rodkinson] |
| English | dafyomi.co.il | 5 | 3 | {'unknown': 5} | Tosafot on Makkot [R MORDECHAO KORNFELD] |
| English | www.come-and-hear.com | 4 | 3 | {'unknown': 4} | Avodah Zarah [Come and Hear] |
| Hebrew | www.responsa.co.il | 4 | 3 | {'unknown': 4} | Ba'al HaTurim on Genesis [Baal Haturim Gen 168] |
| English | Internet Archive | 4 | 4 | {'unknown': 4} | Bereshit Rabbah [Midrash Rabbah, Translated Int] |
| Hebrew | www.birkathamazon.org | 4 | 1 | {'unknown': 4} | Birkat Hamazon [Birkat Hamazon -- Ari] |
| English | www.oceansidejewishcenter.org | 4 | 4 | {'unknown': 4} | Divrei Negidim on Pesach Haggadah [Rabbi Mark Greenspan] |
| English | www.archivio-torah.it | 4 | 4 | {'unknown': 4} | Haggai [Il Libro di Aggeo. Traduzione ] |
| Hebrew | rabenubook.com | 4 | 4 | {'unknown': 4} | Likkutei Etzot [Likutei Etzot - rabenubook.com] |
| Hebrew | Internet Archive | 4 | 3 | {'unknown': 4} | Mishnah Ta'anit [Mishnah based on the Kaufmann ] |
| English | Mishneh Torah, Transmission of the Oral Law | 4 | 1 | {'unknown': 4} | Mishneh Torah, Transmission of the Oral Law [Mishneh Torá, Transmissão da L] |
| English | Translation of Jean-Claude Sudre | 3 | 3 | {'unknown': 3} | Asarah Perakim LeRamchal [Traité des Dix Chapitres [fr]] |
| English | vbm-torah.org | 3 | 3 | {'unknown': 3} | Bava Metzia [VBM Torah] |
| Hebrew | (no source line) | 3 | 3 | {'unknown': 3} | Beit Yaakov on Torah [Beit Yaakov al HaTorah, Sifrei] |
| English | docs.google.com | 3 | 3 | {'unknown': 3} | Cassuto on Exodus [Translated by Yeho'hanan Notza] |
| Hebrew | www.tsel.org | 3 | 3 | {'unknown': 3} | Eikhah Rabbah [מדרש רבה  מדרש ארץ ישראלי לפי ] |
| English | www.seminariorabinico.org | 3 | 3 | {'unknown': 3} | Esther [El libro de Ester - Meguila Es] |
| English | www.google.com | 3 | 3 | {'unknown': 3} | Iggeret HaRamban [La epístola del Rambam  [es]] |
| English | Traducción propia | 3 | 3 | {'unknown': 3} | Kitzur Ba'al HaTurim on Numbers [Natan Waingortin, Spanish [es]] |
| English | Book | 3 | 2 | {'None': 2, 'unknown': 1} | Mishneh Torah, Red Heifer [Español] |
| English | Open Siddur | 3 | 2 | {'unknown': 3} | Perek Shirah [Perek Shirah- Cântico da Criaç] |
| English | book | 3 | 2 | {'unknown': 3} | Shemot Rabbah [Nechama Liebowitz] |
| English | www.academia.edu | 2 | 2 | {'unknown': 2} | Aggadat Bereshit [Aggadat Bereshit - Kalle Kanni] |
| English | www.biblioj.fr | 2 | 2 | {'unknown': 2} | Aramaic Targum to Song of Songs [Le Cantique des Cantiques, tra] |
| Hebrew | www.eretzhemdah.org | 2 | 2 | {'unknown': 2} | B'Mareh HaBazak Volume II [Machon Eretz Hemdah -- Vol. 2] |
| English | Machine translated with DeepL | 2 | 1 | {'unknown': 2} | Bava Kamma [Hungarian] |
| English | ChatGPT | 2 | 1 | {'unknown': 2} | Be'er HaGolah [Beer Hagolah, Maharal, transla] |
| English | www.theyeshiva.net | 2 | 2 | {'unknown': 2} | Bnei Yissaschar [The Yeshiva] |
| Hebrew | dlib.rsl.ru | 2 | 2 | {'unknown': 2} | Darkhei Moshe [Darchei Moshe, Fürth 1760] |
| English | www.bci.cat | 2 | 1 | {'unknown': 2} | Exodus [Bíblia catalana, traducció int] |
| English | Mechon Mamre | 2 | 2 | {'unknown': 2} | Genesis [Traduction française sous la d] |
| English | Unpublished | 2 | 2 | {'None': 2} | Jonah [Jonah; Based on Malbim. Trans.] |
| English | www.hasoferet.com | 2 | 1 | {'unknown': 2} | Keset HaSofer [Keset HaSofer, trans. Jen Tayl] |
| English | Matan Bat Mitzvah Program | 2 | 2 | {'unknown': 2} | Malbim on I Samuel [Matan] |
| English | chatgpt.com | 2 | 2 | {'unknown': 2} | Me'or Einayim [ChatGPT] |
| English | urielromano.com | 2 | 2 | {'unknown': 2} | Megillat Antiochus [Meguilat Bnei Jashmonai. El ro] |
| English | torah.org | 2 | 2 | {'unknown': 2} | Mishnah Berurah [Mishnah Berurah temp] |
| English | Mishneh Torah, Positive Mitzvot | 2 | 1 | {'unknown': 2} | Mishneh Torah, Positive Mitzvot [Mishneh Torá, Mitsvot Positiva] |
| English | yalebooks.yale.edu | 2 | 2 | {'unknown': 2} | Moses; A Human Life [Moses, A Human Life. By Avivah] |
| English | torontotorah | 2 | 2 | {'unknown': 2} | Noda BiYehudah I [YU Torah miTzion Beit Midrash] |
| Hebrew | daf-yomi.com | 2 | 2 | {'unknown': 2} | Pe'er HaDor Teshuvot HaRambam [Teshuvot haRambam Vol 2] |
| Hebrew | Personal work | 2 | 2 | {'unknown': 2} | Pirkei Avot [Nahj Al-Salaf - The Beit Dakir] |
| Hebrew | www.wikilivres.ca | 2 | 2 | {'unknown': 2} | Prayer of Manasseh [Avraham Kahana 1937 - with ta'] |
| English | myactivity.google.com | 2 | 1 | {'unknown': 2} | Seder Olam Zutta [Espanto Traducción por AI adap] |
| English | www.yutorah.org | 2 | 2 | {'unknown': 2} | Sefat Emet [Toronto Torah] |
| English | my translation | 2 | 2 | {'None': 1, 'unknown': 1} | Sefer HaBahir [Geo Poor translation in progre] |
| English | en.wikipedia.org | 2 | 2 | {'unknown': 2} | Shir HaKavod [Wikipedia] |
| English | Dr J.Wilhelm - Milah | 2 | 1 | {'unknown': 2} | Shulchan Arukh, Yoreh De'ah [Dr J.Wilhelm - Milah] |
| English | Širat Dvora - český sidur | 2 | 1 | {'unknown': 2} | Siddur Ashkenaz [Širat Dvora - český sidur] |
| English | Steinsaltz / Davidson | 2 | 2 | {'unknown': 2} | Siddur Sefard [KorenSteinsaltz] |
| English | Semicha Notes, Yeshivat Chovevei Torah | 2 | 2 | {'unknown': 2} | Siftei Kohen on Shulchan Arukh, Yoreh De'ah [Rabbi David Schwartz, 2019] |
| English | www.torahmusings.com | 2 | 2 | {'unknown': 2} | Summary of Shakh on Shulchan Arukh, Yoreh Deah [The Laws of Salting Meat -- Ra] |
| Hebrew | Machine translation (Google / AI) | 2 | 1 | {'None': 2} | The Antiquities of the Jews [AI Translation] |
| English | www.toseftaonline.org | 2 | 2 | {'unknown': 2} | Tosefta Peah [The Tosefta Blog] |
| English | The Samaritans; the earliest Jewish sect: their history, theology, and literature | 2 | 1 | {'unknown': 2} | Tractate Kutim [James Montgomery 1907] |
| English | sites.google.com | 2 | 2 | {'unknown': 2} | Tzav VeZeruz [Tzav V'Zeruz trans. Dov Frank] |
| English | tradução livre | 1 | 1 | {'unknown': 1} | A New Israeli Commentary on Pirkei Avot [pirke avot, português Brasil [] |
| Hebrew | sfaaria | 1 | 1 | {'unknown': 1} | Abarbanel on Judges [nhhu] |
| English | Chat GPT | 1 | 1 | {'unknown': 1} | Abarbanel on Torah [Abrabanel on 1522] |
| English | etzion.org.il | 1 | 1 | {'unknown': 1} | Abarbanel on Torah [Etzion VBM] |
| English | Annotations of R' Yeshaya Berlin on Mishneh Torah, Transmission of the Oral Law : Halakhah 20 | 1 | 1 | {'unknown': 1} | Annotations of R' Yeshaya Berlin on Mishneh Torah, Transmission of the Oral Law [Anotações de R' Yeshaya Berlin] |
| English | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law : Halakhah 1 | 1 | 1 | {'unknown': 1} | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law [Avodat HaMelekh na Mishneh Tor] |
| English | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law : Halakhah 11 | 1 | 1 | {'unknown': 1} | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law [Avodat HaMelekh na Mishneh Tor] |
| English | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law : Halakhah 16 | 1 | 1 | {'unknown': 1} | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law [Avodat HaMelekh na Mishneh Tor] |
| English | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law : Halakhah 17 | 1 | 1 | {'unknown': 1} | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law [Avodat HaMelekh na Mishneh Tor] |
| English | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law : Halakhah 2 | 1 | 1 | {'unknown': 1} | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law [Avodat HaMelekh na Mishneh Tor] |
| English | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law : Halakhah 26 | 1 | 1 | {'unknown': 1} | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law [Avodat HaMelekh na Mishneh Tor] |
| English | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law : Halakhah 3  | 1 | 1 | {'unknown': 1} | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law [Avodat HaMelekh na Mishneh Tor] |
| English | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law : Halakhah 4 | 1 | 1 | {'unknown': 1} | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law [Avodat HaMelekh na Mishneh Tor] |
| English | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law : Halakhah 6 | 1 | 1 | {'unknown': 1} | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law [Avodat HaMelekh na Mishneh Tor] |
| English | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law : Halakhah 7 | 1 | 1 | {'unknown': 1} | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law [Avodat HaMelekh na Mishneh Tor] |
| English | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law : Halakhah 9 | 1 | 1 | {'unknown': 1} | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law [Avodat HaMelekh na Mishneh Tor] |
| English | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law : Halakhah 8 | 1 | 1 | {'unknown': 1} | Avodat HaMelekh on Mishneh Torah, Transmission of the Oral Law [Avodat HaMelekh on Mishneh Tor] |
| Hebrew | מקראות גדולות המאור | 1 | 1 | {'unknown': 1} | Ba'al HaTurim on Genesis [בעל הטורים] |
| English | Sefer Aggada on midrash Yalkut Pinchas 773 | 1 | 1 | {'unknown': 1} | Bava Batra [section on Bnot Zelophchad] |
| English | jhom.com | 1 | 1 | {'unknown': 1} | Bava Metzia [Found online] |
| Hebrew | mg.alhatorah.org | 1 | 1 | {'unknown': 1} | Bekhor Shor [MS Munich 52 Al HaTorah] |
| English | www.biblestudytools.com | 1 | 1 | {'unknown': 1} | Ben Sira [BST] |
| English | Original translation | 1 | 1 | {'unknown': 1} | Berakhot [BerakhotTranslation to Russian] |
| English | Sex in the Texts by Paul Yedwab | 1 | 1 | {'unknown': 1} | Bereshit Rabbah [Classic translation] |
| English | Midrash Rabbah Translated Under the Editorship of Rabbi Dr. H. Freedman, BA, PhD and Maurice Simon, MA (London & Bournemouth, Soncino Press 1951) | 1 | 1 | {'unknown': 1} | Bereshit Rabbah [Genesis Translated by Rabbi Dr] |
| English | Midrash Rabbah Translated Under the Editorship of Rabbi Dr. H. Freedman, B.A., PhD and Maurice Simon, M.A.  | 1 | 1 | {'unknown': 1} | Bereshit Rabbah [Genesis translated by Rabbi Dr] |
| English | JTS | 1 | 1 | {'unknown': 1} | Bereshit Rabbah [JTS] |
| English | parshanut.com | 1 | 1 | {'unknown': 1} | Bereshit Rabbah [Pashanut Salt of the Earth] |
| English | vbm-torah.com | 1 | 1 | {'unknown': 1} | Bereshit Rabbah [VBM Torah] |
| Hebrew | here | 1 | 1 | {'unknown': 1} | Bereshit Rabbah [Bereishit Rabbah 33,5] |
| English | sacred-texts.com | 1 | 1 | {'unknown': 1} | Birkat Hamazon [The Standard Prayer Book, tr. ] |
| English | . | 1 | 1 | {'unknown': 1} | Biur Halacha [[fr]] |
| Hebrew | www.ktav.com | 1 | 1 | {'unknown': 1} | Care of the Critically Ill [Responsa of Rav Moshe Feinstei] |
| English | chat gpt | 1 | 1 | {'unknown': 1} | Chesed LeAvraham [chat gpt] |
| Hebrew | Chidushei Agadot on Makkot : Daf 10b | 1 | 1 | {'unknown': 1} | Chidushei Agadot on Makkot [Chidushei Agadot on Makkot  Da] |
| Hebrew | www.ateret4u.com | 1 | 1 | {'unknown': 1} | Chidushei Agadot on Makkot [Maharal] |
| English | www.die-bibel.de | 1 | 1 | {'unknown': 1} | Daniel [Bibel - Schlachter 2000] |
| English | null | 1 | 1 | {'unknown': 1} | Derekh Chayyim [Derekh Chayyim em  português [] |
| English | Nataf translation | 1 | 1 | {'unknown': 1} | Derekh Chayyim [Nataf translation] |
| English | Chavruta Chat Traduções | 1 | 1 | {'unknown': 1} | Deuteronomy [Publicado em 5784, Saymon Pire] |
| English | /sheets/86146 | 1 | 1 | {'unknown': 1} | Devarim Rabbah [From Joshua Kulp source sheet] |
| English | Web Article, Yeshiva Har Erzion Parshat HaSHavua rabbi Moshe Lichtenstein | 1 | 1 | {'unknown': 1} | Devarim Rabbah [VBM Parshat Hukat] |
| English | Pars hat HaShavua  Parashat CHukkat | 1 | 1 | {'unknown': 1} | Devarim Rabbah [Yeshiva Har Etzion ] |
| English | Duties of the Heart, First Treatise on Unity : Chapter 1 | 1 | 1 | {'None': 1} | Duties of the Heart [ב״א] |
| English | The Hebrew Bible - Robert Alter | 1 | 1 | {'unknown': 1} | Ecclesiastes [Hevel] |
| English | www.livius.org | 1 | 1 | {'unknown': 1} | Eikhah Rabbah [Livius translation] |
| English | www.etzion.org.il | 1 | 1 | {'unknown': 1} | Eikhah Rabbah [eicha rabba 12] |
| Hebrew | Anonymously Distributed Collection | 1 | 1 | {'unknown': 1} | Ein Ayah [Rav Kook Digitized Texts] |
| English | www.iranjewish.com | 1 | 1 | {'unknown': 1} | Esther [Book of Esther in Farsi, trans] |
| English | Even Ha'azel on Mishneh Torah, Transmission of the Oral Law : Halakhah 10 | 1 | 1 | {'unknown': 1} | Even Ha'azel on Mishneh Torah, Transmission of the Oral Law [Even Ha'azel na Mishneh Torá, ] |
| English | Even Ha'azel on Mishneh Torah, Transmission of the Oral Law : Halakhah 12 | 1 | 1 | {'unknown': 1} | Even Ha'azel on Mishneh Torah, Transmission of the Oral Law [Even Ha'azel na Mishneh Torá, ] |
| English | Even Ha'azel on Mishneh Torah, Transmission of the Oral Law : Halakhah 3 | 1 | 1 | {'unknown': 1} | Even Ha'azel on Mishneh Torah, Transmission of the Oral Law [Even Ha'azel na Mishneh Torá, ] |
| English | Biblia de Jerusalen  | 1 | 1 | {'unknown': 1} | Exodus [Alfredo cerhy [es]] |
| English | Versión biblia de Jerusalén  | 1 | 1 | {'unknown': 1} | Exodus [Alfredo cerhy español ] |
| English | not copied | 1 | 1 | {'unknown': 1} | Exodus [Test [ru]] |
| English | www.biblegateway.com | 1 | 1 | {'unknown': 1} | Ezekiel [Spanish - Reina Valera 1960] |
| Hebrew | kavvanah.files.wordpress.com | 1 | 1 | {'unknown': 1} | For the Perplexed of the Generation [Harav Kook- leNevuchai Hazeman] |
| English | Biblia Judaica Completa | 1 | 1 | {'unknown': 1} | Genesis [BJC - [pt]] |
| English | The Ferrara Bible (1553) | 1 | 1 | {'unknown': 1} | Genesis [Biblia de Ferrara [lad]] |
| English | La Torá Con Rashi | 1 | 1 | {'unknown': 1} | Genesis [El Pentateuco Con El Comentari] |
| English | nachouraqui.tripod.com | 1 | 1 | {'unknown': 1} | Genesis [La bible d'André Chouraqui [fr] |
| English | www.bibliaonline.com.br | 1 | 1 | {'unknown': 1} | Genesis [Sociedade Biblica Britânica [p] |
| English | www.churchofjesuschrist.org | 1 | 1 | {'unknown': 1} | Genesis [THE OLD TESTAMENT TRANSLATED O] |
| English | Tanach Completo em Português | 1 | 1 | {'unknown': 1} | Genesis [Tanach Completo em Português [] |
| English | The Philosophical Tanakh - Pieter Kriel | 1 | 1 | {'unknown': 1} | Genesis [The Philosophical Tanakh ] |
| English | Tora ve Aftara, Moşe Farsi | 1 | 1 | {'unknown': 1} | Genesis [Tora ve Aftara [tr]] |
| English | folkmasa.org | 1 | 1 | {'unknown': 1} | Genesis [Trazladado en la lingua Espany] |
| English | toraoku.com | 1 | 1 | {'unknown': 1} | Genesis [Turkish Torah Translation by M] |
| English | torah.ru | 1 | 1 | {'unknown': 1} | Genesis [Перевод с иврита Давида Сафрон] |
| Hebrew | digital.bodleian.ox.ac.uk | 1 | 1 | {'unknown': 1} | Genesis [Judeo-Italian Pentateuch trans] |
| Hebrew | Myself | 1 | 1 | {'unknown': 1} | Genesis [Yiddish Translation [YI]] |
| Hebrew | translated by comparison between Hebrew and English translations on this site  | 1 | 1 | {'unknown': 1} | Genesis [benjamin derhambakhsh 2022 [fa] |
| English | "https://translate.google.com/?sl=auto&tl=en&text= | 1 | 1 | {'None': 1} | HaEmunot veHaDeot [google translate] |
| Hebrew | Rav Yona Reiss | 1 | 1 | {'unknown': 1} | Hadran for Tanakh [Rav Yona Reiss's version] |
| English | responsafortoday.com | 1 | 1 | {'unknown': 1} | Hasagot HaRa'avad on Mishneh Torah, Rebels [responsum from rabbi Golinkin] |
| English | Translated from the Hebrew by Nina Salaman, 1924 This edition published in 1924 by Jewish Publication Society of America, | 1 | 1 | {'unknown': 1} | Hegyonei Uziel [ Essential Texts of Zionism] |
| Hebrew | הלכות תלמוד תורה, שניאור זלמן, ה'תקנ"ט.  | 1 | 1 | {'unknown': 1} | Hilkhot Talmud Torah [דפוס לבוב תקנט מפוסק] |
| Hebrew | הלכות תלמוד תורה, שניאור זלמן, ה'תקנ"ט. | 1 | 1 | {'unknown': 1} | Hilkhot Talmud Torah [דפוס לבוב תקנט מפוסק.] |
| English | www.judaicaplace.com | 1 | 1 | {'unknown': 1} | II Kings [The Metsudah Tanach series, La] |
| English | The commentator's Bible | 1 | 1 | {'unknown': 1} | Ibn Ezra on Exodus [Ibn Ezra on Exudus -- Commetat] |
| English | “MI-DEVAR SHEKER TIRCHAK:” PARAMETERS OF FALSE SPEECH  | 1 | 1 | {'unknown': 1} | Ibn Ezra on Exodus [VBM Torah] |
| English | www.urimpublications.com | 1 | 1 | {'unknown': 1} | Ibn Ezra on Genesis [Eliyahu Munk, HaChut Hameshula] |
| English | Daat | 1 | 1 | {'unknown': 1} | Ibn Ezra on Proverbs [Ibn Ezra on Proverbs -- Daat] |
| English | tehilim-online.com | 1 | 1 | {'unknown': 1} | Iggeret HaRamban [Iggeret HaRamban, J. Wilhelm. ] |
| English | none | 1 | 1 | {'unknown': 1} | Jonah [Rosario-IT] |
| English | Original | 1 | 1 | {'None': 1} | Kad HaKemach [Rabbi Moshe Ben-David] |
| Hebrew | ליקוט ספרי סת"ם חלק א | 1 | 1 | {'unknown': 1} | Keset HaSofer [Likut Sifrei Stam Part 1] |
| Hebrew | rabbis.org | 1 | 1 | {'unknown': 1} | Ketubah Text [RCA Ketubah Text] |
| English | chatGPT 4o translation | 1 | 1 | {'unknown': 1} | Kitzur Shulchan Arukh [Russian [ru]] |
| English | yonanewman.org | 1 | 1 | {'unknown': 1} | Kitzur Shulchan Arukh [Yona Newman Translation] |
| Hebrew | www.kitzur.net | 1 | 1 | {'unknown': 1} | Kitzur Shulchan Arukh [Kitzur.net] |
| English | www.jewishboston.com | 1 | 1 | {'unknown': 1} | Kohelet Rabbah [Jewish Bostong & Veg Translati] |
| English | www.israel613.com | 1 | 1 | {'unknown': 1} | Kol HaTor [Kol HaTor  Chapter 3] |
| English | projects.sitdevelopers.com | 1 | 1 | {'unknown': 1} | Kuntres HaHitpa'alut [Translated by Rabbi Amiram Mar] |
| Hebrew | projects.sitdevelopers.com | 1 | 1 | {'unknown': 1} | Kuntres HaHitpa'alut [The Neirot Foundation, 2024] |
| English | vitaltransformation.org | 1 | 1 | {'unknown': 1} | Kuntres Mattan Torah [Translated by Vital Transforma] |
| English | www.ccel.org | 1 | 1 | {'unknown': 1} | Letter of Aristeas [The Letter of Aristeas, The Cl] |
| English | Ai | 1 | 1 | {'None': 1} | Likkutei Torah [] |
| English | www.opentorah.ai | 1 | 1 | {'unknown': 1} | Likkutei Torah [Open Torah Ai] |
| Hebrew | breslovbooks.com | 1 | 1 | {'unknown': 1} | Likutei Tefilot [Likutey Tefilos, Maleh Vigadis] |
| Hebrew | Nowhere | 1 | 1 | {'unknown': 1} | Machshavot Charutz [מַחְשָׁבוֹת חָרוּץ אוֹת ו] |
| English | Book of Legends | 1 | 1 | {'unknown': 1} | Makkot [Book of Legends version] |
| English | from me | 1 | 1 | {'unknown': 1} | Makkot [Yadid's Translation] |
| English | www.attalus.org | 1 | 1 | {'unknown': 1} | Megillat Ta'anit [Megillat Taanit, trans. Solomo] |
| English | TASHLIK: A Study in Jewish Ceremonies | 1 | 1 | {'unknown': 1} | Mekhilta DeRabbi Shimon Ben Yochai [Lauterbach] |
| English | Mekorei HaRambam LeRashash on Mishneh Torah, Transmission of the Oral Law : Halakhah 1 | 1 | 1 | {'unknown': 1} | Mekorei HaRambam LeRashash on Mishneh Torah, Transmission of the Oral Law [Mekorei HaRambam LeRashash em ] |
| English | Mekorei HaRambam LeRashash on Mishneh Torah, Transmission of the Oral Law : Halakhah 19 | 1 | 1 | {'unknown': 1} | Mekorei HaRambam LeRashash on Mishneh Torah, Transmission of the Oral Law [Mekorei HaRambam LeRashash em ] |
| English | Mekorei HaRambam LeRashash on Mishneh Torah, Transmission of the Oral Law : Halakhah 2 | 1 | 1 | {'unknown': 1} | Mekorei HaRambam LeRashash on Mishneh Torah, Transmission of the Oral Law [Mekorei HaRambam LeRashash em ] |
| English | Path of the Just. Trans. Rabbi Yosef Sebag | 1 | 1 | {'unknown': 1} | Mesillat Yesharim [Yashar Moosavi, [fa]] |
| English | Midrash on Psalm, Braude (23:5) | 1 | 1 | {'unknown': 1} | Midrash Tehillim [adapted to modernize] |
| English | anonymous source sheet | 1 | 1 | {'unknown': 1} | Midrash Tehillim [unknown] |
| English | Original Translation by J. Wilhelm, 2019 | 1 | 1 | {'unknown': 1} | Mishnah Berakhot [Mishna Berahot, translation J.] |
| English | Mishnah berurah Hebrew- English edition volume 1 morning conduct | 1 | 1 | {'unknown': 1} | Mishnah Berurah [Feldheim edition ] |
| English | mishnaberurayomi.org | 1 | 1 | {'unknown': 1} | Mishnah Berurah [Mishnah Berura Amud Yomi] |
| Hebrew | mishnaberurayomi.org | 1 | 1 | {'unknown': 1} | Mishnah Berurah [Mishnah Berura Amud Yomi] |
| Hebrew | mishnaberura.eu5.org | 1 | 1 | {'unknown': 1} | Mishnah Berurah [eu5 text] |
| Hebrew | kaufmann.mtak.hu | 1 | 1 | {'unknown': 1} | Mishnah Niddah [Kaufmann A 50] |
| English | Jordán Y. Raber | 1 | 1 | {'unknown': 1} | Mishnah Shabbat [Mishná Shabbat, Raber [es]] |
| English | www.amishna.com | 1 | 1 | {'unknown': 1} | Mishnah Sukkah [Mishná  Sucá  - edição Vicky e] |
| English | my own translation | 1 | 1 | {'unknown': 1} | Mishnah Temurah [Fischer - correction] |
| English | www.conservativeyeshiva.org | 1 | 1 | {'unknown': 1} | Mishnah Terumot [Mishna Yomit] |
| English | Mishnat Eretz Yisrael on Pirkei Avot, Introduction | 1 | 1 | {'unknown': 1} | Mishnat Eretz Yisrael on Pirkei Avot [Mishnat Eretz Yisrael em Pirke] |
| English | Mishneh Torah, Blessings | 1 | 1 | {'None': 1} | Mishneh Torah, Blessings [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Circumcision | 1 | 1 | {'None': 1} | Mishneh Torah, Circumcision [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Divorce | 1 | 1 | {'None': 1} | Mishneh Torah, Divorce [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Eruvin | 1 | 1 | {'None': 1} | Mishneh Torah, Eruvin [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Fasts | 1 | 1 | {'None': 1} | Mishneh Torah, Fasts [Publicado em 5784, Saymon Pire] |
| English | Maimonoidies Reader | 1 | 1 | {'unknown': 1} | Mishneh Torah, Forbidden Intercourse [Professor Twesky] |
| English | Mishneh Torah, Forbidden Intercourse | 1 | 1 | {'None': 1} | Mishneh Torah, Forbidden Intercourse [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Foreign Worship and Customs of the Nations : Chapter 12 | 1 | 1 | {'unknown': 1} | Mishneh Torah, Foreign Worship and Customs of the Nations [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Foundations of the Torah : Chapter 10 | 1 | 1 | {'unknown': 1} | Mishneh Torah, Foundations of the Torah [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Fringes | 1 | 1 | {'None': 1} | Mishneh Torah, Fringes [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Human Dispositions : Chapter 7 | 1 | 1 | {'unknown': 1} | Mishneh Torah, Human Dispositions [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Leavened and Unleavened Bread | 1 | 1 | {'None': 1} | Mishneh Torah, Leavened and Unleavened Bread [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Levirate Marriage and Release | 1 | 1 | {'None': 1} | Mishneh Torah, Levirate Marriage and Release [Publicado em 5784, Saymon Pire] |
| Hebrew | Responsa Project | 1 | 1 | {'unknown': 1} | Mishneh Torah, Levirate Marriage and Release [טופס הכתובה ביום פלוני וכו'] |
| English | Mishneh Torah, Marriage | 1 | 1 | {'None': 1} | Mishneh Torah, Marriage [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Negative Mitzvot | 1 | 1 | {'unknown': 1} | Mishneh Torah, Negative Mitzvot [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Overview of Mishneh Torah Contents : Chapter 1 | 1 | 1 | {'unknown': 1} | Mishneh Torah, Overview of Mishneh Torah Contents [Mishneh Torá, Visão geral do c] |
| English | Mishneh Torah, Overview of Mishneh Torah Contents : Chapter 2 | 1 | 1 | {'unknown': 1} | Mishneh Torah, Overview of Mishneh Torah Contents [Mishneh Torá, Visão geral do c] |
| English | Mishneh Torah, Overview of Mishneh Torah Contents : Chapter 14 | 1 | 1 | {'unknown': 1} | Mishneh Torah, Overview of Mishneh Torah Contents [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Prayer and the Priestly Blessing | 1 | 1 | {'unknown': 1} | Mishneh Torah, Prayer and the Priestly Blessing [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Reading the Shema : Chapter 4 | 1 | 1 | {'unknown': 1} | Mishneh Torah, Reading the Shema [Publicado em 5784, Saymon Pire] |
| English | Original contribution | 1 | 1 | {'unknown': 1} | Mishneh Torah, Reading the Shema [Zachary Kleiman Mishneh Torah] |
| English | Mishneh Torah, Repentance : Chapter 10 | 1 | 1 | {'unknown': 1} | Mishneh Torah, Repentance [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Rest on a Holiday | 1 | 1 | {'None': 1} | Mishneh Torah, Rest on a Holiday [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Rest on the Tenth of Tishrei | 1 | 1 | {'None': 1} | Mishneh Torah, Rest on the Tenth of Tishrei [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Sabbath | 1 | 1 | {'None': 1} | Mishneh Torah, Sabbath [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Sanctification of the New Month | 1 | 1 | {'None': 1} | Mishneh Torah, Sanctification of the New Month [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Scroll of Esther and Hanukkah | 1 | 1 | {'None': 1} | Mishneh Torah, Scroll of Esther and Hanukkah [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Sheqel Dues | 1 | 1 | {'None': 1} | Mishneh Torah, Sheqel Dues [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Shofar, Sukkah and Lulav | 1 | 1 | {'None': 1} | Mishneh Torah, Shofar, Sukkah and Lulav [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Tefillin, Mezuzah and the Torah Scroll | 1 | 1 | {'unknown': 1} | Mishneh Torah, Tefillin, Mezuzah and the Torah Scroll [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, The Order of Prayer | 1 | 1 | {'None': 1} | Mishneh Torah, The Order of Prayer [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Torah Study : Chapter 7 | 1 | 1 | {'unknown': 1} | Mishneh Torah, Torah Study [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Virgin Maiden | 1 | 1 | {'None': 1} | Mishneh Torah, Virgin Maiden [Publicado em 5784, Saymon Pire] |
| English | Mishneh Torah, Woman Suspected of Infidelity | 1 | 1 | {'None': 1} | Mishneh Torah, Woman Suspected of Infidelity [Publicado em 5784, Saymon Pire] |
| English | halakhah.com | 1 | 1 | {'unknown': 1} | Moed Katan [moed katan 23a] |
| English | morashasyllabus.com | 1 | 1 | {'unknown': 1} | Netivot Olam [Maharal] |
| English | Robert Alter - Notes  - Numbers 13- 3, 4 | 1 | 1 | {'unknown': 1} | Numbers [שְׁלַח־לְךָ֣ אֲנָשִׁ֗ים] |
| English | Ohr Sameach on Mishneh Torah, Transmission of the Oral Law : Halakhah 15 | 1 | 1 | {'unknown': 1} | Ohr Sameach on Mishneh Torah, Transmission of the Oral Law [Ohr Sameach em Mishneh Torá, T] |
| Hebrew | (סידור עם פירוש עולת ראיה (ליקוטים | 1 | 1 | {'unknown': 1} | Olat Reiyah [סידור עם פירוש עולת ראיה ליקוט] |
| English | halachaed.org | 1 | 1 | {'unknown': 1} | Onkelos Leviticus [Targum Onkelos, Leviticus 1918] |
| English | www.tabick.abel.co.uk | 1 | 1 | {'unknown': 1} | Otzar Midrashim [British library] |
| Hebrew | vikikabballa.wiki.co.il | 1 | 1 | {'unknown': 1} | Otzar Midrashim [Zohar Ruth - Midrash HaNe'elam] |
| Hebrew | url | 1 | 1 | {'None': 1} | Pardes Rimmonim [oi] |
| English | learntorah.com | 1 | 1 | {'unknown': 1} | Pele Yoetz [itorah.compele-yoetz] |
| English | ph.yhb.org.il | 1 | 1 | {'unknown': 1} | Peninei Halakhah, Women's Prayer [Peninei Halakhah, English ed. ] |
| English | the Journal of Biblical Literature | 1 | 1 | {'unknown': 1} | Psalm 154 [Translated by Hanan and Esther] |
| Hebrew | aleph.nli.org.il:80 | 1 | 1 | {'unknown': 1} | Psalm 154 [Qumran composition of Ps. 154;] |
| English | Book of tehilim Persian edithon | 1 | 1 | {'unknown': 1} | Psalms [By benjaminder 2022 [fa]] |
| English | CHOURAQUI [fr] | 1 | 1 | {'unknown': 1} | Psalms [CHOURAQUI [fr]] |
| Hebrew | URL  | 1 | 1 | {'unknown': 1} | Rabbeinu Bahya [Al alazar hakohen ] |
| English | j | 1 | 1 | {'unknown': 1} | Rabbi Akiva Eiger on Shulchan Arukh, Orach Chayim [[fr]] |
| English | vfr | 1 | 1 | {'unknown': 1} | Rabbi Akiva Eiger on Shulchan Arukh, Yoreh De'ah [[fr]] |
| English | MaTaN Bat Mitzvah Program | 1 | 1 | {'unknown': 1} | Radak on Judges [Matan] |
| Hebrew | Mikraos Gedolos | 1 | 1 | {'unknown': 1} | Radak on Psalms [Radak on Psalms 1131] |
| English | google translate | 1 | 1 | {'unknown': 1} | Ralbag on I Kings [ralbag on I Kings 723] |
| English | www.judaicapress.com | 1 | 1 | {'unknown': 1} | Ramban on Deuteronomy [Ramban Commentary] |
| English | Sefer Shemot: Ramban : Artscroll | 1 | 1 | {'unknown': 1} | Ramban on Exodus [Artscroll Series] |
| English | Ramban Commentary on the Torah  | 1 | 1 | {'unknown': 1} | Ramban on Genesis [Chavel's Translation ] |
| English | New Studies in Bereshit | 1 | 1 | {'unknown': 1} | Ramban on Genesis [Nehama Leibowitz] |
| English | Ramban (Nachmanides): Commentary on the Torah: Genesis by Rabbi Dr. Charles Chavel  | 1 | 1 | {'unknown': 1} | Ramban on Genesis [Ramban Nachmanides Commentary ] |
| English | Michael Carasik, The Commentators' Bible, Leviticus | 1 | 1 | {'unknown': 1} | Ramban on Leviticus [JPS Miqra'ot Gedolot] |
| English | r | 1 | 1 | {'unknown': 1} | Rashba on Berakhot [[fr]] |
| English | AI | 1 | 1 | {'None': 1} | Rashi on Chullin [AI version] |
| Hebrew | בלום ווייס | 1 | 1 | {'unknown': 1} | Rashi on Lamentations [Rashi] |
| Hebrew | Book | 1 | 1 | {'unknown': 1} | Rashi on Makkot [Rashi] |
| English | www.halachaed.org | 1 | 1 | {'unknown': 1} | Rashi on Pesachim [halachaed] |
| Hebrew | a url | 1 | 1 | {'unknown': 1} | Rashi on Proverbs [rashi] |
| English | artscroll | 1 | 1 | {'unknown': 1} | Rashi on Sanhedrin [Artscroll Talmud Bavli Sanhedr] |
| English | A Kabbalist's Feast: Tu B’Shevat Seder | 1 | 1 | {'unknown': 1} | Rashi on Sanhedrin [Rabbi Yonah Bookstein] |
| English | a sheet | 1 | 1 | {'unknown': 1} | Rashi on Sotah [Rashi on Sotah 21b12] |
| English | Google Translate | 1 | 1 | {'None': 1} | Rav Hirsch on Torah [English translation] |
| English | My own translation | 1 | 1 | {'unknown': 1} | Recanati on the Torah [Français] |
| English | www.francisnataf.com | 1 | 1 | {'unknown': 1} | Redeeming Relevance; Numbers [Redeeming Relevance -- Numbers] |
| English | www.morashasyllabus.com | 1 | 1 | {'unknown': 1} | Sanhedrin [Jewish Approach to Abortion ] |
| English | SHACHTER, J.; FREEDMAN, H. | 1 | 1 | {'None': 1} | Sanhedrin [SHACHTER, J.; FREEDMAN, H.] |
| English | Talmude Português Brasileiro | 1 | 1 | {'None': 1} | Sanhedrin [Talmude Português Brasileiro] |
| English | Original translation. | 1 | 1 | {'unknown': 1} | Seder Olam Rabbah [Zachary Kleiman's translation ] |
| English | greatneckkollel.org | 1 | 1 | {'unknown': 1} | Seder Tisha B'Av (Edot HaMizrach) [Seder Tisha B'Av - English ins] |
| Hebrew | greatneckkollel.org | 1 | 1 | {'unknown': 1} | Seder Tisha B'Av (Edot HaMizrach) [Seder Tisha B'Av - Kollel Ohr ] |
| English | cojs.org | 1 | 1 | {'unknown': 1} | Sefer Chasidim [Introduction] |
| English | unknown | 1 | 1 | {'unknown': 1} | Sefer Chasidim [unknown] |
| Hebrew | www.yutorah.org | 1 | 1 | {'unknown': 1} | Sefer Chasidim [Sefer Hasidim 158] |
| English | www.thejewishstar.com | 1 | 1 | {'unknown': 1} | Sefer HaMitzvot [Rabbi David Etengoff] |
| Hebrew | www.israel613.com | 1 | 1 | {'unknown': 1} | Sefer HaMitzvot HaKatzar [Sefer HaMitzvot HaKatzar, Sefa] |
| Hebrew | Kaplan, Aryeh. "Sefer Yetzirah The Book of Creation: In Theory and Practice". Samuel Weiser, Inc. York Beach, ME, 1990. | 1 | 1 | {'unknown': 1} | Sefer Yetzirah Gra Version [Sefer Yetzirah The Book of Cre] |
| English | www.israelbookshoppublications.com | 1 | 1 | {'unknown': 1} | Selichot Nusach Polin [The Metsudah Selichos translat] |
| Hebrew | Shadal | 1 | 1 | {'unknown': 1} | Shadal on Genesis [Shadal on Torah] |
| English | orot-yerushalaim.org | 1 | 1 | {'unknown': 1} | Shemonah Kevatzim [Selected Paragraphs from Arfil] |
| Hebrew | Yehoshua Kahan collection | 1 | 1 | {'unknown': 1} | Shemonah Kevatzim [Rav Kook public files] |
| Hebrew | orot-yerushalaim.org | 1 | 1 | {'unknown': 1} | Shemonah Kevatzim [Selected Paragraphs from Arfil] |
| English | (c) Dena Weiss | 1 | 1 | {'unknown': 1} | Shemot Rabbah [Dena Weiss translation] |
| English | jbqnew.jewishbible.org | 1 | 1 | {'unknown': 1} | Shemot Rabbah [Solomon Wiener] |
| Hebrew | DavkaWriter | 1 | 1 | {'unknown': 1} | Shir HaKavod [Davkawriter] |
| English | www.breslov.org | 1 | 1 | {'unknown': 1} | Shir HaShirim Rabbah [The Best Guarantors] |
| English | https:/https://www.mishnaberurayomi.org | 1 | 1 | {'unknown': 1} | Shulchan Arukh, Orach Chayim [Mishna Berura Yomi] |
| English | Feldheim Mishnah berurah Hebrew to English | 1 | 1 | {'unknown': 1} | Shulchan Arukh, Orach Chayim [Mishnah Berurah] |
| English | Own translation | 1 | 1 | {'unknown': 1} | Shulchan Arukh, Orach Chayim [Shulján Aruj, Oraj Jaim, trad.] |
| English | Jordán Raber | 1 | 1 | {'unknown': 1} | Shulchan Arukh, Orach Chayim [Shulján Aruj, Oraj Jaim, trad.] |
| English | Torat Emet | 1 | 1 | {'unknown': 1} | Shulchan Arukh, Orach Chayim [Torat Emet 363] |
| English | www.shulchanarach.com | 1 | 1 | {'unknown': 1} | Shulchan Arukh, Orach Chayim [Translated by Jay Dinovitser] |
| English | judaism.stackexchange.com | 1 | 1 | {'unknown': 1} | Shulchan Arukh, Orach Chayim [Translation by Double AA on Mi] |
| English | rabbinicalassembly.org | 1 | 1 | {'unknown': 1} | Shulchan Arukh, Orach Chayim [reisner t'shuvah  wired to the] |
| English | Yadidya's Shechita Translation | 1 | 1 | {'unknown': 1} | Shulchan Arukh, Yoreh De'ah [1] |
| English | BeJewish.org | 1 | 1 | {'unknown': 1} | Shulchan Arukh, Yoreh De'ah [Asher Meza without commentary] |
| English | Traducción Shulján Aruj | 1 | 1 | {'unknown': 1} | Shulchan Arukh, Yoreh De'ah [Español [es]] |
| English | www.rabbinicalassembly.org | 1 | 1 | {'unknown': 1} | Shulchan Arukh, Yoreh De'ah [Translation v.1] |
| English | Yadidya Greenberg's Shulchan Aruch Translation | 1 | 1 | {'unknown': 1} | Shulchan Arukh, Yoreh De'ah [Yadidya Greenberg's Shulchan A] |
| English | Rebbe Nachman's Wisdom | 1 | 1 | {'unknown': 1} | Sichot HaRan [Rebbe Nachman's Wisdom] |
| English | binjomin.hu | 1 | 1 | {'unknown': 1} | Siddur Ashkenaz [Magyar Imakönyv [hu]] |
| English | www.myjewishlearning.com | 1 | 1 | {'unknown': 1} | Siddur Ashkenaz [Mourner’s Kaddish in Aramaic T] |
| English | Siddur Sim Shalom p.7 | 1 | 1 | {'unknown': 1} | Siddur Ashkenaz [Siddur Sim Shalom] |
| English | siddur | 1 | 1 | {'unknown': 1} | Siddur Ashkenaz [Siddur sha'ar zahav] |
| English | Širat Dvora | 1 | 1 | {'unknown': 1} | Siddur Ashkenaz [Český Sidur ] |
| Hebrew | JPS | 1 | 1 | {'unknown': 1} | Siddur Ashkenaz [Shema with Cantillation ] |
| English | Siddur Edot HaMizrach, Bedtime Shema | 1 | 1 | {'unknown': 1} | Siddur Edot HaMizrach [Publicado em 5784, Saymon Pire] |
| English | www.ou.org | 1 | 1 | {'unknown': 1} | Siddur Sefard [Artscroll] |
| English | www.zemirotdatabase.org | 1 | 1 | {'unknown': 1} | Siddur Sefard [Eishet Chayil with English] |
| English | HebrewBooks | 1 | 1 | {'unknown': 1} | Siddur Sefard [Yozerot for Shabbat Shekalim, ] |
| Hebrew | Torat Emet 357 | 1 | 1 | {'unknown': 1} | Siddur Sefard [Modeh Anu] |
| English | Dr Wilhelm - Milah [fr] | 1 | 1 | {'unknown': 1} | Siftei Kohen on Shulchan Arukh, Yoreh De'ah [Dr Wilhelm - Milah [fr]] |
| English | www.jstor.org | 1 | 1 | {'unknown': 1} | Targum Jonathan on Nahum [F. J. Gurney, C. E. Crandall a] |
| Hebrew | digi.vatlib.it | 1 | 1 | {'unknown': 1} | Targum Neofiti [The Vatican Manuscript of the ] |
| English | Torah Judaism Intl | 1 | 1 | {'unknown': 1} | Teshuvot HaRambam [R' Asher Meza Translation] |
| English | פני משה | 1 | 1 | {'unknown': 1} | Teshuvot haRashba Meyuchas LehaRamban [Just a translation of the Pale] |
| Hebrew | www.torontotorah.com | 1 | 1 | {'unknown': 1} | Teshuvot haRashba part I [YU Torah miTzion Beit Midrash] |
| Hebrew | maccabees 2 | 1 | 1 | {'unknown': 1} | The Book of Maccabees II [1] |
| Hebrew | neirot.com | 1 | 1 | {'unknown': 1} | The Gate of Unity [Neirot, 2023] |
| English | tosfos.com | 1 | 1 | {'unknown': 1} | Tosafot on Ketubot [Tosafot, Translated by Jan Buc] |
| English | alldaf.org | 1 | 1 | {'unknown': 1} | Tosafot on Megillah [Rabbi Eliezer Chrysler Tosfos ] |
| English | chatGPT | 1 | 1 | {'unknown': 1} | Tosafot on Shabbat [automated translation] |
| English | toseftaonline.org | 1 | 1 | {'unknown': 1} | Tosefta Berakhot [Tosefta Online] |
| English | Jerusalem Anthology | 1 | 1 | {'unknown': 1} | Tosefta Menachot [Rabbi Mike Feuer] |
| English | Toseftaonline.org | 1 | 1 | {'unknown': 1} | Tosefta Peah [Tosefta online] |
| English | The Book of Legends: Sefer Ha-Aggadah | 1 | 1 | {'unknown': 1} | Tosefta Shabbat [Tosefta Shabbat 1617] |
| English | Praying for the Government in the United Kingdom and Elsewhere | 1 | 1 | {'unknown': 1} | Tosefta Sukkah [Tosefta Sukkah 417] |
| English | Hadar lecture on Intermarriage | 1 | 1 | {'unknown': 1} | Tractate Gerim [Rabbi Ethan Tucker's translati] |
| Hebrew | urielromano.com | 1 | 1 | {'unknown': 1} | Tractate Gerim [Masejet Guerim. Tratado de los] |
| English | Rev. Dr. Abraham Cohen, The Minor Tractates of the Talmud | 1 | 1 | {'unknown': 1} | Tractate Kallah Rabbati [Kallah Rabbathi] |
| English | Personal work | 1 | 1 | {'unknown': 1} | Treatise on Logic [The Noahidic Arabic Translatio] |
| Hebrew | Personal Work | 1 | 1 | {'unknown': 1} | Treatise on Logic [The Beit Dakira Arabic transla] |
| English | Tzafnat Pa'neach on Mishneh Torah, Positive Mitzvot : Mitzvah 20 | 1 | 1 | {'unknown': 1} | Tzafnat Pa'neach on Mishneh Torah, Positive Mitzvot [Tzafnat Pa'neach na Mishneh To] |
| English | Tzafnat Pa'neach on Mishneh Torah, Positive Mitzvot : Mitzvah 7 | 1 | 1 | {'unknown': 1} | Tzafnat Pa'neach on Mishneh Torah, Positive Mitzvot [Tzafnat Pa'neach na Mishneh To] |
| English | Tzafnat Pa'neach on Mishneh Torah, Transmission of the Oral Law : Paragraph 1 | 1 | 1 | {'unknown': 1} | Tzafnat Pa'neach on Mishneh Torah, Transmission of the Oral Law [Tzafnat Pa'neach em Mishneh To] |
| English | Tzafnat Pa'neach on Mishneh Torah, Transmission of the Oral Law : Paragraph 2 | 1 | 1 | {'unknown': 1} | Tzafnat Pa'neach on Mishneh Torah, Transmission of the Oral Law [Tzafnat Pa'neach em Mishneh To] |
| English | Tzafnat Pa'neach on Mishneh Torah, Transmission of the Oral Law : Paragraph 4 | 1 | 1 | {'unknown': 1} | Tzafnat Pa'neach on Mishneh Torah, Transmission of the Oral Law [Tzafnat Pa'neach em Mishneh To] |
| English | Tzafnat Pa'neach on Mishneh Torah, Transmission of the Oral Law : Paragraph 6 | 1 | 1 | {'unknown': 1} | Tzafnat Pa'neach on Mishneh Torah, Transmission of the Oral Law [Tzafnat Pa'neach em Mishneh To] |
| English | Tzafnat Pa'neach on Mishneh Torah, Transmission of the Oral Law : Paragraph 7 | 1 | 1 | {'unknown': 1} | Tzafnat Pa'neach on Mishneh Torah, Transmission of the Oral Law [Tzafnat Pa'neach on Mishneh To] |
| Hebrew | Goldshmidt  | 1 | 1 | {'unknown': 1} | Unetaneh Tokef [Goldshmidt with ms emendation] |
| Hebrew | www.piyut.org.il | 1 | 1 | {'unknown': 1} | Unetaneh Tokef [מבוססים על המחזור של קורן בהגה] |
| English | biblebrisket.com | 1 | 1 | {'unknown': 1} | Vayikra Rabbah [Androgynous Adam in Leviticus ] |
| English | Carnal Israel: Reading Sex in Talmudic Culture | 1 | 1 | {'unknown': 1} | Vayikra Rabbah [Theodor and Albeck] |
| English | reformjudaism.org | 1 | 1 | {'unknown': 1} | Vayikra Rabbah [Vayikra Rabbah 233] |
| English | the midrash rabba by soncino | 1 | 1 | {'unknown': 1} | Vayikra Rabbah [debra robbins adapted vayikra ] |
| English | Traducción por Rab Natan Waingortin | 1 | 1 | {'unknown': 1} | Yalkut Shimoni on Torah [[es]] |
| English | fr.wikipedia.org | 1 | 1 | {'unknown': 1} | Yedid Nefesh [Yedid Nefesh, J. Wilhelm. 2024] |
| English | Zohar, Introduction : Chapter 11 | 1 | 1 | {'unknown': 1} | Zohar [Publicado em 5784, Saymon Pire] |

## Allowed versions that look inconsistent

315 versions are 'allowed' by their license field but flagged (full list in the JSON):

- claims Public Domain but edition/source mentions: 248
- commercial publisher in source but license more permissive than CC-BY-NC: 32
- source line is not a URL / citation of a source: 25
- no usable source line: 9
- Wikisource text is CC BY-SA; NC variant is stricter than needed (kept): 1

- **www.nli.org.il / Public Domain (2,560+)**: Allowed by Sefaria's label; NLI terms could not be read (403). PD claim for 20th-century editions (year in the source line >= 1960: 'claims Public Domain' list) rests on the author's death date, not on the edition. Kept, flagged.
- **fjms.genizah.org / Public Domain (1,423)**: Allowed by Sefaria's label but the portal's own terms are research-only. Kept pending the FJMS answer (see group).
- **Gur Aryeh on Torah (5 titles)**: Only allowed version is Machon Yerushalayim 1989-1995 critical edition labelled Public Domain; editorial copyright not clarified, so these 5 titles were deliberately NOT imported (HOLD in scripts/audit_licenses.py).

## Decisions taken

- Imported newly because research proved the basis: 4 Hebrew Wikisource works (see overrides in `docs/content_d/license_overrides.json`).
- Everything else unclear stays skipped; nothing from ASK groups was imported.
- The per-book Sources & licenses panel shows the license string stored per version; overridden versions show the full label (Wikisource CC-BY-SA 4.0 + Sefaria field unknown).
