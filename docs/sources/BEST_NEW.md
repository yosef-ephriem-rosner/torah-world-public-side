# Best sources from the ordinary web search, 2026-12-24

Full records, quotes and dates: [REGISTRY.md](REGISTRY.md). "Lacks" means: no such title was found by name in `docs/ledger/ledger.csv` on 2026-12-24; spelling differences can hide a match, so check before importing. Nothing here has been imported. Not legal advice.

## A. Legal to copy now

| # | Source | Kind and number of seforim | License | Import method | Adds base seforim or mefarshim the site lacks? |
|---|---|---|---|---|---|
| 1 | [Dicta library](https://github.com/Dicta-Israel-Center-for-Text-Analysis/Dicta-Library-Download) | 1205 volumes: about 250 on Shas, 74 on Shulchan Aruch, 42 on Rambam, 13 on Mishnah, 7 on Yerushalmi, over 400 of responsa | CC BY-SA 4.0 | `books.json` has a text link per volume, plain and with nikud | **Yes, the most.** Aruch LaNer, Avnei Miluim, Beit Meir, Darkei Teshuvah, Mishnah Acharonah, Kol HaRemez, Noam Yerushalmi, Ritva on Gittin and Shabbat, Ri Migash, Tosafot R. Yehudah HaChassid. Machine-read: expect errors |
| 2 | [Pninim](https://pninim.org/) | About 35, proofread by kollel men | GNU FDL 1.3 with fixed notices | `git clone` from gitlab.com/pninim.org/pninim | **Yes, best quality.** Pri Megadim (Mishbetzot Zahav, Eshel Avraham), Birkei Yosef, Artzot HaChaim, Yad David on Shas, Zecher Yehosef, Asifat Zekenim on Kodashim, Tzeidah LaDerech. The GFDL text and their cover lines must go with each book |
| 3 | [HaMeshiv OCR books](https://github.com/Otzaria/otzaria-library/tree/main/hameshivToOtzaria) | 78 | Public domain, credit asked | one folder in git | **Yes.** Mordechai on 22 tractates, Meromei Sadeh on Shas and Taharot, Levush (4 parts), Yam Shel Shlomo on Bava Kamma, Rashba responsa 1-3. Machine-read. Leave out R. Shimon Shkop's posthumous notebooks until their edition is checked |
| 4 | [Torat Emet](https://www.toratemetfreeware.com/contents/copyrights2.html) | Hundreds, with modern works given by their authors | CC BY-NC-SA 2.5; Wikisource part GFDL | installer files | Partly; much is already in Sefaria. The modern halacha works are the new part. License notice needed at the head of each book |
| 5 | [Hebrew Wikisource](https://he.wikisource.org/) | Thousands of pages on all base seforim | CC BY-SA 4.0 | API or monthly dump | Known source; still the first place to fill gaps |
| 6 | [Yam HaHachma](https://github.com/torahtyh/yam-HaHachma) | 17 | Own permission for free Torah databases | folder `yam-HaHachmaToOtzaria` | A few: Zichron LeAvraham on Mishnah, notes on the Semag, Sefer HaManhig. **Conditions:** take all the books, credit with logo and link, send corrections back. Chazon Ish, R. Aryeh Leib Malin and the Hebrew MeAm Loez may belong to others: this conflicts with "take all", so settle it first |
| 7 | [Peninei Halakha, Har Bracha](https://ph.yhb.org.il/terms/) | About 20, modern halacha | CC BY 4.0, no selling of whole copies | page by page | The series is already on the site; newer volumes may be missing |
| 8 | [LikuteiTorah.com](https://likuteitorah.com/print/) | Torah Or and Likkutei Torah in English | CC BY-NC 4.0 | PDF | Chassidus, second priority. They ask that Kehot be written to before big printings of the Hebrew |
| 9 | [Talmud en francais](https://talmud-francais.com/a-propos) | Bavli and Yerushalmi in French, 76 tractates | CC BY-SA 4.0 | HTML | French only, machine translation with no human review: probably not suitable |
| 10 | [Ben-Yehuda](https://benyehuda.org/), [Open Siddur](https://opensiddur.org/license-index/) | Literature; siddurim | Public domain / CC, per item | dump; per item | Little for the base seforim |

**Aggregators.** [HaMeshiv](https://hameshiv.com/library/credits) (6,948 books), [Heichal HaSefarim](https://e-sfarim.com/en/credits) (7,225), [Chavruti](https://chavruti.ai/sources), [TorahToolkit](https://torahtoolkit.com/license), [Ohr HaChaim Library](https://ohrhachaimtorah.com/licenses) and [Lomdim Emunah](https://uriel.org.il/credits) are legal, but almost all their texts come from Sefaria, Dicta, Wikisource and Pninim. Take from those directly.

## B. Best sites to ask for permission

Nobody has been contacted. "Contact" is the public contact page if one was found, otherwise the site page to look on.

| # | Site | What it holds | Why ask | Contact |
|---|---|---|---|---|
| 1 | Otzaria | 8,372 books, among them 918 made by its own members | Its README says to nonprofits: write to us, we give approval gladly. Two projects already have it | [README](https://github.com/Otzaria/otzaria-library) |
| 2 | Otzar HaSefarim HaYehudi HaShitufi | About 210,000 wiki pages, typed, annotated, cross-referenced | Gave Otzaria special permission; public use is closed without one | [site](https://wiki.jewishbooks.org.il/mediawiki/wiki/) |
| 3 | AlHaTorah.org | Mikraot Gedolot, Shas, Rambam, Tur, corrected from manuscripts | Best quality for rishonim | [site](https://alhatorah.org/) |
| 4 | National Library / Friedberg Yad HaRambam | About 270 commentators on the Rambam | Otzaria says CC BY-NC-SA, the Friedberg site says study only: needs a clear answer | [site](https://rambam.genizah.org/) |
| 5 | HebrewBooks | 66,212 scans | Terms allow personal use; old prints are free as works, the scans need a yes | [terms](https://hebrewbooks.org/media/terms.html) |
| 6 | Machon Beit Aharon VeYisrael | Hundreds of edited seforim | Already said yes to Otzaria | [site](https://machon.co.il/) |
| 7 | Or Breslev (Or HaGanuz) | Typed seforim in Word, some on the Rambam | Wants to spread free seforim, but the footer reserves all rights | [contact](https://or-breslev.co.il/צור-קשר/) |
| 8 | Kollel Iyun HaDaf | Notes, charts and summaries on all Shas | Pages already grant copying with their header; ask if a website is included | [site](https://www.dafyomi.co.il/) |
| 9 | Mechon Mamre | Rambam from manuscripts, Shas, Tanakh | Not allowed today; gave Wikisource a permission in 2004 | [site](https://mechon-mamre.org/) |
| 10 | SephardAI | New Hebrew version of the Rambam on the Mishnah | Its own work is all rights reserved | [credits](https://sephardai.com/credits) |
| 11 | On Your Way (tora.ws) | Many typed seforim | No license on the site; Sefaria marks them public domain | [site](https://mobile.tora.ws/) |
| 12 | Breslev Sheli | Seforim of Rav E. S. Schick, over 100 volumes | He wrote that they are free for all, unchanged: confirm for a website | [his answer](https://breslevsheli.co.il/questions/2002) |
| 13 | Breslevpedia | Breslov seforim as text | Several publishers print a permission to reprint | [contact](https://breslevpedia.com/צור-קשר) |
| 14 | Asif | Hesder yeshivot: books and 12,000 articles | Self-study only | [site](https://asif.co.il/) |
| 15 | Daat | About 1,000 books, some Kapach editions | Expressly forbids moving books to other sites | [terms](https://daat.ac.il/daat/bibliogr/tnaey.htm) |
| 16 | ChabadText | Chassidus in text | Contributions are CC BY-NC-SA; source books may be Kehot's | [site](https://text.chabadpedia.com/) |
| 17 | Lubavitch library | Books of the Chabad rebbes | No license found | [site](https://chabadlibrary.org/books/) |
| 18 | Ta Shma | Torah database | All rights reserved according to Otzaria | [site](https://tashma.co.il/) |
| 19 | Shema Yisrael | Many parsha series | Series carry "permission is granted to redistribute": confirm for a website | [site](https://shemayisrael.com/parsha/) |
| 20 | Yad Meir | Seforim uploaded by their authors | Authors want readers; ask each | [contact](https://www.yadmeir.co.il/?CategoryID=273) |

## C. Looks free, but not legal to republish

| Site | Reason |
|---|---|
| [Otzaria, own books](https://github.com/Otzaria/otzaria-library) | Free app, but personal use only since the license change (see B1) |
| [Snunit Kodesh](https://kodesh.snunit.k12.il/) | "Private use only" |
| [Machon Beit Aharon VeYisrael](https://machon.co.il/) | Free download buttons, all rights reserved |
| [Torat Har Etzion](https://etzion.org.il/), [Machon HaTorah VeHaaretz](https://www.toraland.org.il/), [Machon Mishnat HaRambam](https://net-sah.org/) | All rights reserved |
| [Baal Shem Tov House](https://baalshemtovhouse.com/manuscripts) | Copies of scans that belong to libraries; go to the libraries |
| [Otzar HaChochma](https://www.otzar.org/), Bar-Ilan, and copies of them on forums or drives | Commercial; "free" from an uploader changes nothing |
| [Steinsaltz Center](https://www.steinsaltz-center.org/) | All rights reserved; only what was released through Sefaria under CC BY-NC is open |
| [Daf Yomi Portal](https://www.daf-yomi.com/) | Forbids public republishing even without profit |
| [TorahAnytime](https://www.torahanytime.com/), [Hadran](https://hadran.org.il/), [TorahWeb](https://www.torahweb.org/), [Breslov Torah](https://www.breslovtorah.com/), [Kerem BeYavneh](https://torah.kby.org/terms) | Shiurim: personal use only, all rights reserved, or written approval needed |

## D. Shiurim

Counts are archive.org items whose own license field is open. "Allowed" = open license and no sign that the uploader is a stranger. "Ask" = a license is there, but it is not shown that the uploader is the speaker, or there is no license.

| Verdict | Speaker or source | Topic | Number | Language | License and evidence |
|---|---|---|---|---|---|
| Ask (likely fine) | Rav Dan Be'eri | **All of Tanakh read aloud**, by book, verse and parsha; Torah with te'amim | 41 items | Hebrew | "creativecommons.org/licenses/by-sa/3.0/" [items](https://archive.org/search?query=creator%3A%22Dan+Be%27eri%22); the uploader is not the reader but had his original files. Missing: his own written permission |
| Ask (likely fine) | Kol Aliyah | Torah reading, Sephardi and Ashkenazi, with word timings | all parshiyot | Hebrew | "The changed recordings are shared under the same licence, CC BY-SA 3.0." [sources](https://kolaliyah.app/sources) |
| Allowed | PocketTorah | The whole Torah chanted | 1 item, all parshiyot | Hebrew | "licenses/by-sa/3.0/" [item](https://archive.org/details/PockettorahAudioFiles) |
| Allowed | Yeshivat Har Bracha (Rav Melamed) | Halacha, weekly articles | not counted | Hebrew, English | "Content on Yeshivat Har Bracha website is licensed under CC BY 4.0" [site](https://en.yhb.org.il/) |
| Allowed | Mikraot | Te'amim lessons and recordings | small | Hebrew | "מותר להעתיק, לשתף ולעבד את השיעורים, התרגולים וההקלטות שבאתר" CC BY-NC-SA [terms](https://mikraot.net/terms/) |
| Allowed | Len Fellman (Open Siddur) | Haftarot and parshiyot set to English | 57 | English | "licenses/by-sa/4.0/" [items](https://archive.org/search?query=creator%3A%22Fellman%2C+Len%22) |
| Ask | Rabbi Breitowitz | **Gemara** Beitzah, Hallel in Pesachim | 45 | English | "licenses/by/2.5/" [items](https://archive.org/search?query=creator%3A%22Rabbi+Breitowitz%22); the uploader is not shown to be the speaker |
| Ask | Rabbi Henoch Dov Hoffman | **Gemara** Berachos | 26 open of 278 | English | 26 public domain, the rest no-derivatives; the uploader is not the speaker [items](https://archive.org/search?query=creator%3A%22Henoch+Dov+Hoffman%22) |
| Ask | JCOR (a shul) | Parsha | about 105 | English | "publicdomain/zero/1.0/" [items](https://archive.org/search?query=creator%3AJCOR); the uploader is not shown to be the speaker |
| Ask | Rabbi Nuchem Rosenberg | Parsha, hilchos niddah | about 224 open of 1,259 | Yiddish | "licenses/by-nc-sa/3.0/" [items](https://archive.org/search?query=creator%3A%22Nuchem+Rosenberg%22); the owner should have a rav judge suitability |
| Ask | Valley Community Kollel | **Daf Yomi** | 2,871 | English | no license seen [site](https://valleycommunitykollel.com/daf-yomi) |
| Ask | Daily Gemara shiur, Crown Heights | **Daf Yomi** | more than a full cycle | English | no license, direct MP3 files [site](https://gemara.org/) |
| Ask | Young Israel of Century City | **Daf Yomi**, about 20 minutes each | about all Shas | English | "All rights reserved" [site](https://www.dafyomiyicc.org/audio/) |
| Ask | Tosafos Helper (R. Yaakov A. Katon), printed notes | **Tosafot** on parts of 8 tractates | about 15 booklets | English | "Everyone has permission to copy and distribute this sefer, but not to sell it, and not to change it." [PDF](https://www.kolhalashon.com/PDF/Shiurim/42572/42572189.pdf) No changes allowed: ask |

The existing `docs/shiurim/ia_candidates.json` must be filtered: it also holds missionary, Christian and unrelated items (for example John Gill's commentary, Madame Guyon, a messianic congregation).

## Do tens of open sites exist?

Tens of free **sites**: yes. Tens of independent, truly open **libraries**: not found. Most open sites reuse the same few sources: Sefaria, Hebrew Wikisource, Dicta, Pninim and Torat Emet. Of these, Dicta, Pninim and the HaMeshiv books are the ones that add many base mefarshim now.

## Added 2026-12-26

| Source | What | License | Status |
|---|---|---|---|
| [Tosefta of Rabbi Dan Be'eri, Hebrew Wikisource](https://he.wikisource.org/wiki/%D7%AA%D7%95%D7%A1%D7%A4%D7%AA%D7%90_(%D7%91%D7%90%D7%A8%D7%99)) | Vowelled Tosefta, 16 masechtot | CC BY-SA 4.0 | Prepared: docs/gaps/REPORT.md, round 7 |
| [defus](https://github.com/openseforim/defus) with the Bavarian State Library | Open scans of works still missing: 9 items there, 1 at archive.org | Index CC BY-SA 4.0; scans mostly non-commercial use only | Listed in round 7, not imported |
| [Mikraot Gedolot HaKeter](https://www.mgketer.org/home/rights) | Tanakh with corrected mefarshim | Copying allowed for articles and non-commercial study material, with credit | Ask before taking the text |
