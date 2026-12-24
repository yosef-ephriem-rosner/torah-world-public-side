# Seforim checklist: what the library has and what is missing

758 works in `data/checklist/seforim.json`, compared on 2026-12-24 with the live catalog and with the commentaries inside its books. Made by `scripts/checklist/check.py`. Priority 1 = base seforim and the mefarshim on them.

**How far to trust this.** The list was compiled by AI from general knowledge; death years and first prints were not checked. "Have" means that a book or commentary with that name is on the site, not that it is complete. Scan matches rest on titles, authors and dates given by archive.org; except for the entries in `data/checklist/ocr_queue.json`, no title page was opened. "No source found" means that these searches found none, not that none exists (HebrewBooks and the National Library were not searched).

| Class | Works | Priority 1 |
|---|---|---|
| Have | 409 | 207 |
| Missing, a legal digital text seems to exist | 6 | 2 |
| Missing, public-domain scan only (needs image-to-text): title and author agree | 31 | 8 |
| Missing, possible public-domain scan (UNCERTAIN: check title page before use) | 7 | 0 |
| Perhaps already on the site (similar name only: check) | 12 | 6 |
| Missing, no legal source found | 293 | 113 |

| Subject | Works | Have | Not found, or uncertain |
|---|---|---|---|
| Tanakh commentaries | 97 | 64 | 33 |
| Mishnah | 26 | 12 | 14 |
| Gemara, Yerushalmi, Tosefta | 122 | 65 | 57 |
| Halakhah | 161 | 88 | 73 |
| Responsa | 95 | 37 | 58 |
| Midrash | 49 | 30 | 19 |
| Musar | 37 | 20 | 17 |
| Machshavah | 40 | 21 | 19 |
| Chasidut | 62 | 41 | 21 |
| Kabbalah | 40 | 22 | 18 |
| Siddur and prayer | 22 | 9 | 13 |
| Language and dictionaries | 7 | 0 | 7 |

## Missing, a legal digital text seems to exist

| P | Work | Hebrew | Author | Source |
|---|---|---|---|---|
| 1 | Korban Aharon on the Sifra | קרבן אהרן | Aaron ibn Chaim | [Wikisource](https://he.wikisource.org/wiki/%D7%A7%D7%A8%D7%91%D7%9F_%D7%90%D7%94%D7%A8%D7%9F) (? subpages) |
| 1 | Gur Aryeh | גור אריה | Judah Loew (Maharal) | [Sefaria export: Gur Aryeh on Bamidbar, Public Domain](https://storage.googleapis.com/sefaria-export/json/Tanakh/Acharonim%20on%20Tanakh/Gur%20Aryeh/Torah/Gur%20Aryeh%20on%20Bamidbar/Hebrew/Gur%20Aryeh%2C%20Machon%20Yerushalyim%2C%201989-1995.json) |
| 2 | Shem HaGedolim | שם הגדולים | Chaim Yosef David Azulai | [Sefaria export: Shem HaGedolim, Maarekhet Sefarim, Public Domain](https://storage.googleapis.com/sefaria-export/json/Reference/Encyclopedic%20Works/Shem%20HaGedolim/Shem%20HaGedolim%2C%20Maarekhet%20Sefarim/Hebrew/Podgorze%2C%201905%20Wikisource%20edition.json) |
| 2 | Sefer HeArukh | ערוך | Nathan ben Jehiel | [Sefaria export: Sefer HeArukh, Public Domain](https://storage.googleapis.com/sefaria-export/json/Reference/Dictionary/Sefer%20HeArukh/Hebrew/Sefer%20HeArukh%2C%20Lublin%201883.json) |
| 2 | Machberet Menachem | מחברת מנחם | Menachem ben Saruk | [Sefaria export: Machberet Menachem, Public Domain](https://storage.googleapis.com/sefaria-export/json/Reference/Grammar/Machberet%20Menachem/Hebrew/Mahberet%20Menahem%2C%20London%2C%201854..json) |
| 2 | Devash LeFi | דבש לפי | Chaim Yosef David Azulai | [Sefaria export: Devash LeFi, Public Domain](https://storage.googleapis.com/sefaria-export/json/Reference/Encyclopedic%20Works/Devash%20LeFi/Hebrew/Livorno%2C%201801.json) |

## Missing, public-domain scan only (needs image-to-text): title and author agree

| P | Work | Hebrew | Author | Source |
|---|---|---|---|---|
| 1 | Ahavat Tzion ViYerushalayim | אהבת ציון וירושלים | Dov Ber Ratner | [archive.org seferahavattsiyo01ratn](https://archive.org/details/seferahavattsiyo01ratn): title page read on the scan: Vilna, Romm, 1901, Traktat Berachot |
| 1 | Agadat Shir HaShirim (Schechter) | אגדת שיר השירים | S. Schechter (ed.) | [archive.org agadatshirhashi00schegoog](https://archive.org/details/agadatshirhashi00schegoog): printed 1896 |
| 1 | Mahari Kurkus | יד החזקה פירוש הר״י קורקוס | Joseph Corcos | [archive.org haisifradeverav00corc](https://archive.org/details/haisifradeverav00corc): title page and text seen on the scan; catalogue record: Izmir 1757; The site has the Kurkus-Radbaz commentary on three Avodah treatises only; the Zeraim part is missing |
| 1 | Yalkut HaMakhiri | ילקוט המכירי | Machir ben Abba Mari | [archive.org yalkuthamakhiria01mach](https://archive.org/details/yalkuthamakhiria01mach): dedication, running heads and text read on the scan; catalogue record: Berlin 1894. Editor's death year not found |
| 1 | Baraita on the Tabernacle | ברייתא דמלאכת המשכן |  | [archive.org baraitadimelekhe00frie](https://archive.org/details/baraitadimelekhe00frie): catalogue record: Vienna 1908, editor died 1908; running head and half title seen on the scan |
| 1 | Eliyahu Rabbah on Taharot | אליהו רבא על טהרות | Vilna Gaon | [archive.org sefereliyahrabae00elij](https://archive.org/details/sefereliyahrabae00elij): title page read on the scan: Brünn (Brin), printer Joseph Rossmann, dated 5562 (1801-02) |
| 1 | Mishnat Rabbi Natan | משנת רבי נתן | Nathan Adler | [archive.org sefermishnatrabi00adle](https://archive.org/details/sefermishnatrabi00adle): title page read on the scan: Frankfurt am Main 1862; author and editor died before 1900 |
| 1 | Ohel Yaakov (Dubno Maggid) | אהל יעקב | Jacob Kranz | [archive.org seferohelyaakova008800](https://archive.org/details/seferohelyaakova008800): printed 1909, author died 1804 (check any editor) |
| 2 | Seder HaDorot | סדר הדורות | Jehiel Heilprin | [archive.org sefersederhadoro01heiluoft](https://archive.org/details/sefersederhadoro01heiluoft): NOT_IN_COPYRIGHT (archive.org status) |
| 2 | Sefer HaManhig | ספר המנהיג | Abraham ben Nathan HaYarchi | [archive.org sefer-ha-manhig-constantinople-1519-images](https://archive.org/details/sefer-ha-manhig-constantinople-1519-images): printed 1519 |
| 2 | Torat HaAdam | תורת האדם | Nachmanides | [archive.org torathaadamaldiv00nahm](https://archive.org/details/torathaadamaldiv00nahm): printed 1595 |
| 2 | Sefer HaHashlamah | ספר ההשלמה | Meshullam ben Moses | [archive.org seferhahashlama00grosgoog](https://archive.org/details/seferhahashlama00grosgoog): NOT_IN_COPYRIGHT (archive.org status) |
| 2 | Kitzur Shelah | קיצור של״ה | Jehiel Michel Epstein | [archive.org seferitsurshenel00epst](https://archive.org/details/seferitsurshenel00epst): printed 1879 |
| 2 | Pachad Yitzchak (Lampronti) | פחד יצחק | Isaac Lampronti | [archive.org seferpaadyitsayi561lamp](https://archive.org/details/seferpaadyitsayi561lamp): printed 1864 |
| 2 | Peat HaShulchan | פאת השולחן | Israel of Shklov | [archive.org criticaletterar00romagoog](https://archive.org/details/criticaletterar00romagoog): NOT_IN_COPYRIGHT (archive.org status) |
| 2 | Ginnat Egoz | גינת אגוז | Joseph Gikatilla | [archive.org ginategoz00gika](https://archive.org/details/ginategoz00gika): printed 1615 |
| 2 | Sefer HaShorashim | ספר השרשים | David Kimchi | [archive.org seferhashorashim00kimh](https://archive.org/details/seferhashorashim00kimh): printed 1847 |
| 2 | Sefer HaTishbi | תשבי | Elijah Levita | [archive.org sefer-ha-tishbi-isny-1541-nnl-aleph-11371930370005171-ie-190200418-images](https://archive.org/details/sefer-ha-tishbi-isny-1541-nnl-aleph-11371930370005171-ie-190200418-images): printed 1541 |
| 2 | Masoret HaMasoret | מסורת המסורת | Elijah Levita | [archive.org cu31924029276306](https://archive.org/details/cu31924029276306): printed 1867 |
| 2 | Arukh HaShalem (Kohut) | ערוך השלם | Alexander Kohut | [archive.org arukh-hashalem-vienna-1892-images](https://archive.org/details/arukh-hashalem-vienna-1892-images): printed 1892 |
| 2 | Even Bochan | אבן בוחן | Kalonymus ben Kalonymus | [archive.org evenboankalonymu01qalo](https://archive.org/details/evenboankalonymu01qalo): printed 1865 |
| 2 | Tzemach Tzedek (Krochmal) | שו״ת צמח צדק הקדמון | Menachem Mendel Krochmal | [archive.org tsematsedek04schn](https://archive.org/details/tsematsedek04schn): printed 1870 |
| 2 | Tzemach Tzedek (Lubavitch) | שו״ת צמח צדק | Menachem Mendel Schneersohn | [archive.org tsematsedek04schn](https://archive.org/details/tsematsedek04schn): printed 1870 |
| 2 | Responsa of Maharsham | שו״ת מהרש״ם | Shalom Mordechai Schwadron | [archive.org sheelotuteshuvot01shva](https://archive.org/details/sheelotuteshuvot01shva): printed 1902, author died 1911 (check any editor) |
| 2 | Meshiv Davar | שו״ת משיב דבר | Naftali Zvi Yehuda Berlin | [archive.org sheelotuteshuvot01berluoft](https://archive.org/details/sheelotuteshuvot01berluoft): printed 1894 |
| 2 | Seder Rav Amram Gaon | סדר רב עמרם גאון | Amram Gaon | [archive.org sederravamramhas02sidduoft](https://archive.org/details/sederravamramhas02sidduoft): NOT_IN_COPYRIGHT (archive.org status) |
| 2 | Siddur Avodat Yisrael (Baer) | סידור עבודת ישראל | Seligman Baer | [archive.org Seder_Avodat_Yisrael_Polin_1868](https://archive.org/details/Seder_Avodat_Yisrael_Polin_1868): printed 1868 |
| 2 | Siddur Yaavetz | סידור יעב״ץ | Jacob Emden | [archive.org Siddur_Beit_Yaaqov_Sefard_Lemberg_1897](https://archive.org/details/Siddur_Beit_Yaaqov_Sefard_Lemberg_1897): printed 1897 |
| 2 | Commentary on the Siddur (Rokeach) | סידור הרוקח | Eleazar of Worms | [Sefaria export: Commentary on Sefer Hamitzvot of Rasag, Public Domain](https://storage.googleapis.com/sefaria-export/json/Halakhah/Commentary/Commentary%20on%20Sefer%20Hamitzvot%20of%20Rasag/Commentary%20on%20Sefer%20Hamitzvot%20of%20Rasag/Hebrew/Sefer%20Hamitzvot%20L%27Rasag%2C%20Warsaw%2C%201914%20--%20vol.%201.json); [archive.org commentariesonla00elieuoft](https://archive.org/details/commentariesonla00elieuoft): printed 1879 |
| 2 | Shaarei Tzion | שערי ציון | Nathan Nata Hannover | [archive.org sefershaaretsiyo00hann](https://archive.org/details/sefershaaretsiyo00hann): printed 1916, author died 1683 (check any editor) |
| 2 | Tze'enah URe'enah | צאינה וראינה | Jacob ben Isaac Ashkenazi | [archive.org nybc202029](https://archive.org/details/nybc202029): printed 1895 |

## Missing, possible public-domain scan (UNCERTAIN: check title page before use)

| P | Work | Hebrew | Author | Source |
|---|---|---|---|---|
| 2 | Sefer HaMinhagim (Tyrnau) | מנהגי מהרי״ק טירנא | Isaac Tyrnau | [archive.org sidurhaminhagi3v4tyrn](https://archive.org/details/sidurhaminhagi3v4tyrn): printed 1888 |
| 2 | Sefer HaBrit | ספר הברית | Pinchas Hurwitz | [archive.org nybc204349](https://archive.org/details/nybc204349): printed 1889 |
| 2 | Musar HaSechel | מוסר השכל | Hai Gaon | [archive.org musarhakel00unse](https://archive.org/details/musarhakel00unse): printed 1877 |
| 2 | Chemdah Genuzah | חמדה גנוזה |  | [archive.org emdahgenuzahmabe00maim](https://archive.org/details/emdahgenuzahmabe00maim): printed 1856 |
| 2 | Avnei Nezer | שו״ת אבני נזר | Avraham Borenstein | [archive.org derioanitsertseh00amoy](https://archive.org/details/derioanitsertseh00amoy): printed 1877 |
| 2 | Zemirot | זמירות |  | [archive.org song-and-praise-for-sabbath-eve-israel-goldfarb-israel-levinthal-1920](https://archive.org/details/song-and-praise-for-sabbath-eve-israel-goldfarb-israel-levinthal-1920): public-domain mark by uploader |
| 2 | Chemdat Yamim | חמדת ימים |  | [archive.org MN40163ucmf_6](https://archive.org/details/MN40163ucmf_6): printed 1861 |

## Perhaps already on the site (similar name only: check)

| P | Work | Hebrew | Author | Source |
|---|---|---|---|---|
| 1 | Shitah Mekubetzet on Kodashim | שיטה מקובצת לקדשים | Bezalel Ashkenazi | site: Shita Mekubetzet on Berakhot (`bavli-berakhot`); [Sefaria export: Shita Mekubbetzet on Nazir, Public Domain](https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Acharonim%20on%20Talmud/Shita%20Mekubetzet/Seder%20Nashim/Shita%20Mekubbetzet%20on%20Nazir/Hebrew/Vilna%20Ed.json) |
| 1 | Machaneh Ephraim | מחנה אפרים | Ephraim Navon | site: Chidushim of Machaneh Ephraim (inside Mishneh Torah) (``) |
| 1 | Radbaz on Mishneh Torah | רדב״ז על הרמב״ם | David ibn Zimra | site: Responsa of the Radbaz (Wikisource edition) (`responsa-radbaz`); The site has a combined Kurkus-Radbaz commentary on three Avodah treatises only |
| 1 | Beer Yitzchak on Rashi | באר יצחק על רש״י | Isaac Horowitz | site: Be'er Yitzchak (`responsa-be-er-yitzchak`); [Sefaria export: Be'er Yitzchak, Public Domain](https://storage.googleapis.com/sefaria-export/json/Responsa/Acharonim/Be%27er%20Yitzchak/Hebrew/K%C3%B6nigsberg%2C%201858.json) |
| 1 | Commentaries on Esther, Ruth and Eikhah (Jellinek) | פירושים על אסתר רות ואיכה | Menachem ben Chelbo, Tuviah ben Eliezer, Joseph Kara, Samuel ben Meir | site: Commentaries on Midrashei Aggadah (Wikisource edition) (`midrash-perushim-midrashei-aggadah`); [Sefaria export: Commentary of the Rosh on Nazir, Public Domain](https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Rishonim%20on%20Talmud/Commentary%20of%20the%20Rosh/Seder%20Nashim/Commentary%20of%20the%20Rosh%20on%20Nazir/Hebrew/Vilna%20Edition.json); [archive.org perushimalester00meirgoog](https://archive.org/details/perushimalester00meirgoog): archive.org status NOT_IN_COPYRIGHT; Leipzig 1855 title page of the Esther-Ruth-Eikhah part read on the second copy (00egoog) |
| 1 | Rashbam on Song of Songs | רשב״ם על שיר השירים | Samuel ben Meir (attributed) | site: Rashbam on Genesis (Wikisource edition) (`tanakh-rashbam-bereshit`); [Sefaria export: Rashbam on Bava Batra, Public Domain](https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Rishonim%20on%20Talmud/Rashbam/Seder%20Nezikin/Rashbam%20on%20Bava%20Batra/Hebrew/Vilna%20Edition.json); [archive.org perushimalester00meirgoog](https://archive.org/details/perushimalester00meirgoog): archive.org status NOT_IN_COPYRIGHT; Leipzig 1855 title page of the Esther-Ruth-Eikhah part read on the second copy (00egoog) |
| 2 | Chesed LeAvraham (HaMalach) | חסד לאברהם המלאך | Abraham the Angel | site: Chesed LeAvraham (`kabbalah-chesed-leavraham`); [Sefaria export: Chesed LeAvraham, Public Domain](https://storage.googleapis.com/sefaria-export/json/Kabbalah/Other%20Kabbalah%20Works/Chesed%20LeAvraham/Hebrew/Chesed%20le-Avraham%20--%20grimoar.json) |
| 2 | Avodat HaKodesh (Chida) | עבודת הקודש לחיד״א | Chaim Yosef David Azulai | site: Avodat HaKodesh (`halakhah-avodat-hakodesh`); [Sefaria export: Avodat HaKodesh, CC0](https://storage.googleapis.com/sefaria-export/json/Halakhah/Rishonim/Avodat%20HaKodesh/Hebrew/Gerlitz%20edition%2C%20published%20by%20Oraita.json) |
| 2 | Derech HaChaim | דרך החיים | Jacob Lorberbaum | site: Derekh Chayyim (`mishnah-derekh-chayyim`); [Sefaria export: Derekh Chayyim, Public Domain](https://storage.googleapis.com/sefaria-export/json/Mishnah/Acharonim%20on%20Mishnah/Derekh%20Chayyim/Hebrew/Derech%20Chaim%2C%20with%20footnotes%20and%20annotations%20by%20Rabbi%20Yehoshua%20D.%20Hartman%2C%20Machon%20Yerushalyim%2C%202005-2010.json) |
| 2 | Chiddushei Aggadot (Maharal) | חידושי אגדות למהר״ל | Judah Loew (Maharal) | site: Chidushei Agadot on Berakhot (`bavli-berakhot`); [Sefaria export: Chidushei Agadot on Arakhin, Public Domain](https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Acharonim%20on%20Talmud/Chidushei%20Agadot/Seder%20Kodashim/Chidushei%20Agadot%20on%20Arakhin/Hebrew/Vilna%20Edition.json) |
| 2 | Shaarei Tzedek (Geonic responsa) | שערי צדק תשובות הגאונים |  | site: Teshuvot HaGeonim (`responsa-teshuvot-hageonim`) |
| 2 | Shaarei Teshuvah (Geonic responsa) | שערי תשובה תשובות הגאונים |  | site: Sha'arei Teshuvah (`musar-sha-arei-teshuvah`); [Sefaria export: Sha'arei Teshuvah, CC0](https://storage.googleapis.com/sefaria-export/json/Musar/Rishonim/Sha%27arei%20Teshuvah/Hebrew/Sefaria%20Vocalized%20Edition.json) |

## Missing, no legal source found

| P | Work | Hebrew | Author | Source |
|---|---|---|---|---|
| 1 | Tosafot Rabbeinu Peretz | תוספות רבנו פרץ | Peretz of Corbeil |  |
| 1 | Talmidei Rabbeinu Yonah on Berakhot | תלמידי רבנו יונה על ברכות | Students of Jonah Gerondi |  |
| 1 | Aliyot DeRabbeinu Yonah | עליות דרבנו יונה | Jonah Gerondi |  |
| 1 | Maharam Chalavah on Pesachim | מהר״ם חלאווה | Moses Halawa |  |
| 1 | Piskei HaRid | פסקי הרי״ד | Isaiah di Trani |  |
| 1 | Kitzur Piskei HaRosh | קיצור פסקי הרא״ש | Jacob ben Asher |  |
| 1 | Rabbeinu David on Pesachim | רבנו דוד בונפיל | David Bonfil |  |
| 1 | Tosafot of Maharam on Yoma | מהר״ם מרוטנבורג על יומא | Meir of Rothenburg |  |
| 1 | Commentary attributed to Rashi on Taanit | פירוש רש״י המיוחס לתענית |  |  |
| 1 | Tziyun LeNefesh Chayah (Tzlach) | צל״ח | Ezekiel Landau |  |
| 1 | Chatam Sofer on the Talmud | חתם סופר על הש״ס | Moses Sofer | [Sefaria export: Chatam Sofer on Shulchan Arukh, Choshen Mishpat, Public Domain](https://storage.googleapis.com/sefaria-export/json/Halakhah/Shulchan%20Arukh/Commentary/Chatam%20Sofer/Chatam%20Sofer%20on%20Shulchan%20Arukh%2C%20Choshen%20Mishpat/Hebrew/Shulhan%20Arukh%2C%20Hoshen%20ha-Mishpat%2C%20Lemberg%2C%201898.json) |
| 1 | Turei Even | טורי אבן | Aryeh Leib Gunzberg |  |
| 1 | Avnei Miluim | אבני מילואים | Aryeh Leib Heller |  |
| 1 | Hagahot HaGra | הגהות הגר״א | Vilna Gaon |  |
| 1 | Chiddushei Rabbeinu Chaim HaLevi | חידושי רבנו חיים הלוי | Chaim Soloveitchik |  |
| 1 | Ein Mishpat Ner Mitzvah | עין משפט נר מצוה | Joshua Boaz |  |
| 1 | Derush VeChiddush | דרוש וחידוש רעק״א | Akiva Eiger |  |
| 1 | Maginei Shlomo | מגיני שלמה | Joshua Heschel of Krakow |  |
| 1 | Sfat Emet on the Talmud | שפת אמת על הש״ס | Yehudah Aryeh Leib Alter | [Sefaria export: Sefat Emet, Public Domain](https://storage.googleapis.com/sefaria-export/json/Chasidut/Other%20Chasidut%20Works/Sefat%20Emet/Hebrew/Sefat%20emet%2C%20Piotrk%C3%B3w%2C%201905-1908.json) |
| 1 | Arukh LaNer | ערוך לנר | Jacob Ettlinger |  |
| 1 | Beit Yaakov on Ketubot | בית יעקב על כתובות | Jacob Lorberbaum |  |
| 1 | Tiferet Yaakov | תפארת יעקב | Jacob Gesundheit |  |
| 1 | Gilyonei HaShas | גליוני הש״ס | Joseph Engel | [Sefaria export: Gilyon HaShas on Arakhin, Public Domain](https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Acharonim%20on%20Talmud/Gilyon%20HaShas/Seder%20Kodashim/Gilyon%20HaShas%20on%20Arakhin/Hebrew/Vilna%20Edition.json) |
| 1 | Keren Orah | קרן אורה | Isaac Minkowski |  |
| 1 | Sefer Nir on the Yerushalmi | ספר ניר | Meir Marim of Kobrin |  |
| 1 | Yefeh Einayim | יפה עינים | Aryeh Leib Yellin |  |
| 1 | Dikdukei Soferim | דקדוקי סופרים | Raphael Nathan Nata Rabbinovicz |  |
| 1 | Chasdei David on the Tosefta | חסדי דוד | David Pardo |  |
| 1 | Minchat Bikkurim on the Tosefta | מנחת ביכורים | Samuel Avigdor |  |
| 1 | Atzmot Yosef | עצמות יוסף | Joseph ibn Ezra |  |
| 1 | Siach Yitzchak | שיח יצחק | Isaac Nunez Vaez |  |
| 1 | Sdeh Yehoshua on the Yerushalmi | שדה יהושע | Joshua Benveniste |  |
| 1 | Mahara Fulda on the Yerushalmi | פירוש מהר״א פולדא | Elijah of Fulda |  |
| 1 | Sefer Charedim on Yerushalmi Berakhot | ספר חרדים על הירושלמי | Eleazar Azikri |  |
| 1 | Noam Yerushalmi | נועם ירושלמי | Joshua Isaac Shapira |  |
| 1 | Tosefet Yerushalayim | תוספת ירושלים |  |  |
| 1 | Gra on the Tosefta | ביאור הגר״א על התוספתא | Vilna Gaon |  |
| 1 | Likkutim from Midrash Eleh HaDevarim Rabbah (Zuta) | ליקוטים ממדרש אלה הדברים רבה | S. Buber (ed.) |  |
| 1 | Beurim on the sayings of Chazal in Midrash Tehillim | ביאורים על מאמרי חז״ל במדרש תהלים | Yedaiah Bedersi |  |
| 1 | Hagahot Maimoniyot | הגהות מיימוניות | Meir HaKohen |  |
| 1 | Rema (HaMapah) | הגהות הרמ״א | Moses Isserles |  |
| 1 | Shaar HaTziyun | שער הציון | Yisrael Meir Kagan |  |
| 1 | Eliyah Zuta | אליה זוטא | Elijah Spira |  |
| 1 | Chavat Daat | חוות דעת | Jacob Lorberbaum |  |
| 1 | Mekor Chaim (Lorberbaum) | מקור חיים | Jacob Lorberbaum |  |
| 1 | Birkei Yosef | ברכי יוסף | Chaim Yosef David Azulai |  |
| 1 | Machzik Berachah | מחזיק ברכה | Chaim Yosef David Azulai |  |
| 1 | Knesset HaGedolah | כנסת הגדולה | Chaim Benveniste |  |
| 1 | Shiyarei Knesset HaGedolah | שיירי כנסת הגדולה | Chaim Benveniste |  |
| 1 | Mor UKetziah | מור וקציעה | Jacob Emden |  |
| 1 | Sidrei Taharah | סדרי טהרה | Elchanan Ashkenazi |  |
| 1 | Beit Lechem Yehudah | בית לחם יהודה | Zvi Hirsch ben Azriel |  |
| 1 | Magen Gibborim | מגן גיבורים | Joseph Saul Nathanson |  |
| 1 | Darkei Teshuvah | דרכי תשובה | Zvi Hirsch Shapira |  |
| 1 | Shiyurei Berachah | שיורי ברכה | Chaim Yosef David Azulai |  |
| 1 | Tosefet Shabbat | תוספות שבת | Raphael Meisels | [Sefaria export: Tosefta Shabbat, Public Domain](https://storage.googleapis.com/sefaria-export/json/Tosefta/Vilna%20Edition/Seder%20Moed/Tosefta%20Shabbat/Hebrew/Tosefta%20Shabbat.json) |
| 1 | Merkevet HaMishneh | מרכבת המשנה | Solomon of Chelm |  |
| 1 | Arba'ah Turei Even | ארבעה טורי אבן | Eleazar Rokeach |  |
| 1 | Olat Tamid | עולת תמיד | Samuel ben Joseph |  |
| 1 | Yad Shaul | יד שאול | Joseph Saul Nathanson |  |
| 1 | Eshel Avraham (Butchatch) | אשל אברהם (בוטשאטש) | Abraham David of Buczacz | [Sefaria export: Eshel Avraham on Shulchan Arukh, Orach Chayim, Public Domain](https://storage.googleapis.com/sefaria-export/json/Halakhah/Shulchan%20Arukh/Commentary/Eshel%20Avraham/Eshel%20Avraham%20on%20Shulchan%20Arukh%2C%20Orach%20Chayim/Hebrew/Maginei%20Eretz%20Shulchan%20Aruch%20Orach%20Chaim%2C%20Lemberg%2C%201893.json) |
| 1 | Daat Kedoshim | דעת קדושים | Abraham David of Buczacz |  |
| 1 | Midrash Mishlei | מדרש משלי |  |  |
| 1 | Aggadat Esther | אגדת אסתר | S. Buber (ed.) |  |
| 1 | Midrash HaGadol | מדרש הגדול | David Adani |  |
| 1 | Batei Midrashot | בתי מדרשות | S. A. Wertheimer (ed.) |  |
| 1 | Zayit Raanan | זית רענן | Abraham Gombiner |  |
| 1 | Yefeh Mareh | יפה מראה | Samuel Jaffe Ashkenazi |  |
| 1 | Rabbeinu Hillel on the Sifra | פירוש רבנו הלל על הספרא | Hillel ben Eliakim |  |
| 1 | Rash MiShantz on the Sifra | פירוש הר״ש משאנץ על הספרא | Samson of Sens | [Sefaria export: Rash MiShantz on Mishnah Bikkurim, Public Domain](https://storage.googleapis.com/sefaria-export/json/Mishnah/Rishonim%20on%20Mishnah/Rash%20MiShantz/Rash%20MiShantz%20on%20Mishnah%20Bikkurim/Hebrew/Talmud%20Bavli%2C%20Vilna%2C%201880..json) |
| 1 | Emek HaNetziv on the Sifrei | עמק הנציב | Naftali Zvi Yehuda Berlin |  |
| 1 | Birkat HaNetziv on the Mekhilta | ברכת הנציב | Naftali Zvi Yehuda Berlin |  |
| 1 | Shevut Yehudah on the Mekhilta | שבות יהודה | Judah Najar |  |
| 1 | Merkevet HaMishneh on the Mekhilta | מרכבת המשנה על המכילתא | David Moses Abraham Treves Ashkenazi |  |
| 1 | Toldot Adam on the Sifrei | תולדות אדם על הספרי | David Moses Abraham Treves Ashkenazi |  |
| 1 | Middot Soferim on the Mekhilta | מדות סופרים | Isaac Hirsch Weiss |  |
| 1 | Nezer HaKodesh on Bereishit Rabbah | נזר הקודש | Jehiel Michel ben Uzziel |  |
| 1 | Rosh on the Mishnah | פירוש הרא״ש על משניות | Asher ben Jehiel |  |
| 1 | Rivmatz on the Mishnah | פירוש ריבמ״ץ | Isaac ben Melchizedek |  |
| 1 | Geonic Commentary on Taharot | פירוש הגאונים לסדר טהרות |  |  |
| 1 | Meiri on Avot (Beit HaBechirah) | מאירי על אבות | Menachem Meiri |  |
| 1 | Mishnah Rishonah | משנה ראשונה | Ephraim Isaac of Przemysl |  |
| 1 | Mishnah Acharonah | משנה אחרונה | Ephraim Isaac of Przemysl |  |
| 1 | Shnot Eliyahu | שנות אליהו | Vilna Gaon |  |
| 1 | Nachalat Avot | נחלת אבות | Isaac Abarbanel |  |
| 1 | Sidrei Taharot | סדרי טהרות | Gershon Henoch Leiner |  |
| 1 | Kav VeNaki | קב ונקי |  |  |
| 1 | Shoshanim LeDavid | שושנים לדוד | David Pardo |  |
| 1 | Kol HaRemez | קול הרמ״ז | Moses Zacuto |  |
| 1 | Moshav Zekenim | מושב זקנים | Tosafists |  |
| 1 | Paaneach Raza | פענח רזא | Isaac ben Judah HaLevi |  |
| 1 | Commentary of R. Yosef Kara | פירוש ר׳ יוסף קרא | Joseph Kara |  |
| 1 | Rabbeinu Yonah on Proverbs | פירוש רבי יונה על משלי | Jonah Gerondi |  |
| 1 | Meiri on Proverbs | מאירי על משלי | Menachem Meiri |  |
| 1 | Commentary of R. Avraham ben HaRambam | פירוש ר׳ אברהם בן הרמב״ם על התורה | Abraham Maimonides |  |
| 1 | R. Isaiah di Trani on Nach | פירוש רבי ישעיה מטראני על נ״ך | Isaiah di Trani |  |
| 1 | Sefer HaZikaron on Rashi | ספר הזכרון על רש״י | Abraham Bakrat |  |
| 1 | Alshich Torat Moshe | אלשיך תורת משה | Moses Alshich |  |
| 1 | Marot HaTzovot (Alshich on the Prophets) | אלשיך על נביאים | Moses Alshich |  |
| 1 | Rav Hirsch on the Torah | רש״ר הירש על התורה | Samson Raphael Hirsch |  |
| 1 | Maaseh HaShem | מעשי ה׳ | Eliezer Ashkenazi |  |
| 1 | Panim Yafot | פנים יפות | Pinchas Horowitz |  |
| 1 | Gra on Proverbs | ביאור הגר״א על משלי | Vilna Gaon | [Sefaria export: Vilna Gaon on Seder Olam Rabbah, Public Domain](https://storage.googleapis.com/sefaria-export/json/Midrash/Aggadah/Seder%20Olam%20Rabbah/Commentary/Vilna%20Gaon%20on%20Seder%20Olam%20Rabbah/Hebrew/Seder%20Olam%2C%20Warsaw%201904.json) |
| 1 | Rinah Shel Torah (Song of Songs) | רינה של תורה | Naftali Zvi Yehuda Berlin |  |
| 1 | Chomat Anakh | חומת אנך | Chaim Yosef David Azulai |  |
| 1 | Ktav Sofer on the Torah | כתב סופר על התורה | Abraham Samuel Benjamin Sofer |  |
| 1 | Imrei Shefer | אמרי שפר | Shlomo Kluger |  |
| 1 | Minchah Belulah | מנחה בלולה | Abraham Menachem Rapa Porto |  |
| 1 | Klei Chemdah | כלי חמדה | Meir Dan Plotzki |  |
| 1 | Beer Mayim Chaim on Rashi | באר מים חיים על רש״י | Chaim ben Betzalel | [Sefaria export: Be'er Mayim Chaim on Chafetz Chaim, CC-BY-SA](https://storage.googleapis.com/sefaria-export/json/Halakhah/Commentary/Be%27er%20Mayim%20Chaim/Be%27er%20Mayim%20Chaim%20on%20Chafetz%20Chaim/Hebrew/Be%27er%20Mayim%20Chaim%20on%20Chofetz%20Chaim.json) |
| 1 | Lev Aryeh | לב אריה | Judah Aryeh Leib of Turbin |  |
| 1 | Beurei HaGra on Nach | ביאור הגר״א על נ״ך | Vilna Gaon | [Sefaria export: Beur HaGra on Jerusalem Talmud Bikkurim, Public Domain](https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Commentary/Beur%20HaGra%20on%20Jerusalem%20Talmud/Beur%20HaGra%20on%20Jerusalem%20Talmud%20Bikkurim/Hebrew/Piotrk%C3%B3w%2C%201898-1900.json) |
| 1 | Hoffmann on Leviticus | כתבי רד״צ הופמן ויקרא | David Zvi Hoffmann |  |
| 2 | Tzafnat Paneach (Polonne) | צפנת פענח לבעל התולדות | Jacob Joseph of Polonne | [Sefaria export: Tzafnat Pa'neach on Mishneh Torah, Appraisals and Devoted Property, Public Domain](https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Commentary/Tzafnat%20Pa%27neach/Sefer%20Haflaah/Tzafnat%20Pa%27neach%20on%20Mishneh%20Torah%2C%20Appraisals%20and%20Devoted%20Property/Hebrew/Tzafnat%20Pa%27neach%20on%20Mishneh%20Torah%2C%20Warsaw-Piotrk%C3%B3w%2C%201903-1908.json) |
| 2 | Ketonet Passim | כתונת פסים | Jacob Joseph of Polonne |  |
| 2 | Or Torah | אור תורה למגיד | Dov Ber of Mezeritch |  |
| 2 | Likutei Tefilot | ליקוטי תפילות | Nathan of Breslov |  |
| 2 | Beit Yaakov (Izbica) | בית יעקב איזביצא | Jacob Leiner |  |
| 2 | Igra DePirka | אגרא דפרקא | Zvi Elimelech of Dinov |  |
| 2 | Derech Pikudecha | דרך פיקודיך | Zvi Elimelech of Dinov |  |
| 2 | Sidduro Shel Shabbat | סידורו של שבת | Chaim Tyrer of Chernowitz |  |
| 2 | Tiferet Uziel | תפארת עוזיאל | Uziel Meisels |  |
| 2 | Zichron Zot | זכרון זאת | Jacob Isaac of Lublin |  |
| 2 | Zot Zikaron | זאת זכרון | Jacob Isaac of Lublin |  |
| 2 | Imrei Emet | אמרי אמת | Abraham Mordechai Alter |  |
| 2 | Teshuot Chen | תשואות חן | Gedaliah of Linitz |  |
| 2 | Yismach Yisrael | ישמח ישראל | Jerachmiel Israel Isaac Danziger |  |
| 2 | Yetev Lev | ייטב לב | Yekutiel Yehudah Teitelbaum |  |
| 2 | Kedushat Yom Tov | קדושת יום טוב | Chananiah Yom Tov Lipa Teitelbaum |  |
| 2 | Divrei Chaim on the Torah | דברי חיים על התורה | Chaim Halberstam | [Sefaria export: Yad Avraham on Shulchan Arukh, Yoreh Deah, Public Domain](https://storage.googleapis.com/sefaria-export/json/Halakhah/Shulchan%20Arukh/Commentary/Yad%20Avraham%20on%20Shulchan%20Arukh%2C%20Yoreh%20Deah/Hebrew/Ashlei%20Ravrevei%20Shulchan%20Aruch%20Yoreh%20Deah%2C%20Lemberg%2C%201888.json) |
| 2 | Esh Kodesh | אש קודש | Kalonymus Kalman Shapira |  |
| 2 | Shaarei Orah (Chabad) | שערי אורה חב״ד | Dov Ber Schneuri |  |
| 2 | Torei Zahav (Benjamin of Zalozitz) | תורי זהב | Benjamin of Zalozitz | [Sefaria export: Turei Zahav on Shulchan Arukh, Choshen Mishpat, Public Domain](https://storage.googleapis.com/sefaria-export/json/Halakhah/Shulchan%20Arukh/Commentary/Turei%20Zahav/Turei%20Zahav%20on%20Shulchan%20Arukh%2C%20Choshen%20Mishpat/Hebrew/Shulhan%20Arukh%2C%20Hoshen%20ha-Mishpat%2C%20Lemberg%2C%201898.json) |
| 2 | Torat Gittin | תורת גיטין | Jacob Lorberbaum |  |
| 2 | Kehillat Yaakov (Lorberbaum) | קהלת יעקב | Jacob Lorberbaum |  |
| 2 | Amudei Or | עמודי אור | Yechiel Heller |  |
| 2 | Atvan DeOraita | אתוון דאורייתא | Joseph Engel |  |
| 2 | Lekach Tov (Engel) | לקח טוב לר״י ענגיל | Joseph Engel |  |
| 2 | Beit HaOtzar | בית האוצר | Joseph Engel |  |
| 2 | Yad Malachi | יד מלאכי | Malachi HaKohen |  |
| 2 | Shaarei Yosher | שערי יושר | Shimon Shkop |  |
| 2 | Asifat Zekenim | אסיפת זקנים | Bezalel Ashkenazi |  |
| 2 | Sefer Yuchasin | ספר יוחסין | Abraham Zacuto |  |
| 2 | Sefer HaKabbalah | ספר הקבלה לראב״ד | Abraham ibn Daud |  |
| 2 | Mevo HaYerushalmi | מבוא הירושלמי | Zacharias Frankel |  |
| 2 | Sefer Raaviah | ראבי״ה | Eliezer ben Joel HaLevi |  |
| 2 | Even HaEzer (Raavan) | ראב״ן אבן העזר | Eliezer ben Nathan |  |
| 2 | Orchot Chaim (Lunel) | ארחות חיים | Aaron of Lunel |  |
| 2 | Sefer HaIttur | העיטור | Isaac ben Abba Mari |  |
| 2 | Sefer HaEshkol | האשכול | Abraham ben Isaac of Narbonne |  |
| 2 | Sefer HaPardes | ספר הפרדס | School of Rashi |  |
| 2 | Sefer HaRokeach | ספר הרוקח | Eleazar of Worms |  |
| 2 | Sefer HaYashar (Rabbeinu Tam) | ספר הישר לרבנו תם | Jacob Tam |  |
| 2 | Sefer HaShtarot | ספר השטרות | Judah of Barcelona |  |
| 2 | Sefer HaAgur | האגור | Jacob Landau |  |
| 2 | Sefer HaAgudah | האגודה | Alexander Suslin HaKohen |  |
| 2 | Tanya Rabbati | תניא רבתי |  |  |
| 2 | Hilkhot Semachot of Maharam | הלכות שמחות מהר״ם | Meir of Rothenburg |  |
| 2 | Toldot Adam VeChavah | תולדות אדם וחוה | Jeruham ben Meshullam |  |
| 2 | Sefer HaTerumot | ספר התרומות | Samuel HaSardi |  |
| 2 | Tzeidah LaDerech | צידה לדרך | Menachem ibn Zerach |  |
| 2 | Shaarei Dura | שערי דורא | Isaac of Duren |  |
| 2 | Kaftor VaFerach | כפתור ופרח | Ishtori HaParchi |  |
| 2 | Sefer HaMeorot | ספר המאורות | Meir of Narbonne |  |
| 2 | Sefer HaMichtam | ספר המכתם | David ben Levi of Narbonne |  |
| 2 | Yavin Shemuah | יבין שמועה | Simeon ben Zemach Duran |  |
| 2 | Sefer HaBattim | ספר הבתים | David ben Samuel Kokhavi |  |
| 2 | Yam Shel Shlomo | ים של שלמה | Solomon Luria |  |
| 2 | Beit Ephraim | בית אפרים | Ephraim Zalman Margolioth |  |
| 2 | Yosef Ometz (Hahn) | יוסף אומץ | Joseph Yuspa Hahn |  |
| 2 | Torat Chatat | תורת חטאת | Moses Isserles |  |
| 2 | Minchat Yaakov | מנחת יעקב | Jacob Reischer |  |
| 2 | Iyun Yaakov | עיון יעקב | Jacob Reischer |  |
| 2 | Tevuot Shor | תבואות שור | Alexander Sender Schor |  |
| 2 | Chesed LaAlafim | חסד לאלפים | Eliezer Papo |  |
| 2 | Sdei Chemed | שדי חמד | Chaim Hezekiah Medini |  |
| 2 | Lechem VeSimlah | לחם ושמלה | Solomon Ganzfried |  |
| 2 | Taklin Chadatin | תקלין חדתין | Israel of Shklov |  |
| 2 | Chokhmat Manoach | חכמת מנוח | Manoach Hendel |  |
| 2 | Zivchei Tzedek | זבחי צדק | Abdallah Somekh |  |
| 2 | Mateh Moshe | מטה משה | Moses Mat |  |
| 2 | Zohar | זוהר |  |  |
| 2 | Shaarei Tzedek (Gikatilla) | שערי צדק לגיקטיליה | Joseph Gikatilla |  |
| 2 | Elimah Rabbati | אלימה | Moses Cordovero |  |
| 2 | Tolaat Yaakov | תולעת יעקב | Meir ibn Gabbai |  |
| 2 | Maarekhet HaElokut | מערכת האלקות |  |  |
| 2 | Emek HaMelech | עמק המלך | Naftali Bacharach |  |
| 2 | VaYakhel Moshe | ויקהל משה | Moses Graf |  |
| 2 | Adir BaMarom | אדיר במרום | Moshe Chaim Luzzatto |  |
| 2 | Mishnat Chasidim | משנת חסידים | Immanuel Chai Ricchi |  |
| 2 | Yosher Levav | יושר לבב | Immanuel Chai Ricchi |  |
| 2 | Shomer Emunim (Ergas) | שומר אמונים הקדמון | Joseph Ergas |  |
| 2 | Leshem Shevo VeAchlamah | לשם שבו ואחלמה | Shlomo Elyashiv |  |
| 2 | Nahar Shalom | נהר שלום | Shalom Sharabi |  |
| 2 | Gra on Sifra DiTzniuta | ספרא דצניעותא ביאור הגר״א | Vilna Gaon |  |
| 2 | Kisse Melech | כסא מלך | Shalom Buzaglo |  |
| 2 | Sefer HaTemunah | ספר התמונה |  |  |
| 2 | Sodei Razaya | סודי רזיא | Eleazar of Worms |  |
| 2 | Sefer Mikhlol | מכלול | David Kimchi |  |
| 2 | Derashot HaRan | דרשות הר״ן | Nissim of Gerona |  |
| 2 | Emunah Ramah | אמונה רמה | Abraham ibn Daud |  |
| 2 | HaEmunah VeHaBitachon | אמונה ובטחון | Nachmanides (attributed) |  |
| 2 | Sefer HaGeulah | ספר הגאולה | Nachmanides |  |
| 2 | Vikuach HaRamban | ויכוח הרמב״ן | Nachmanides |  |
| 2 | Iggeret Teiman | אגרת תימן | Maimonides |  |
| 2 | Maamar Techiyat HaMetim | מאמר תחיית המתים | Maimonides | [Sefaria export: Treatise on Logic, CC-BY-SA](https://storage.googleapis.com/sefaria-export/json/Jewish%20Thought/Rishonim/Treatise%20on%20Logic/Hebrew/Milot%20Higayon%2C%20Warsaw%2C%201928.json) |
| 2 | Rosh Amanah | ראש אמנה | Isaac Abarbanel |  |
| 2 | Maayanei HaYeshuah | מעייני הישועה | Isaac Abarbanel |  |
| 2 | Yeshuot Meshicho | ישועות משיחו | Isaac Abarbanel |  |
| 2 | Horeb | חורב | Samson Raphael Hirsch |  |
| 2 | Torat HaNeviim (Maharatz Chajes) | תורת הנבואה | Zvi Hirsch Chajes |  |
| 2 | Olat Raiyah | עולת ראי״ה | Abraham Isaac Kook |  |
| 2 | Mateh Dan (Kuzari Sheni) | מטה דן | David Nieto |  |
| 2 | Daat Tevunot | דעת תבונות | Moshe Chaim Luzzatto |  |
| 2 | Hegyon HaNefesh | הגיון הנפש | Abraham bar Hiyya |  |
| 2 | Tzemach David | צמח דוד | David Gans |  |
| 2 | Josippon | יוסיפון |  |  |
| 2 | Menorat HaMaor (Al-Nakawa) | מנורת המאור אלנקאוה | Israel Al-Nakawa | [Sefaria export: Menorat HaMaor, Public Domain](https://storage.googleapis.com/sefaria-export/json/Musar/Rishonim/Menorat%20HaMaor/Hebrew/Menorat%20HaMaor%2C%20Alnakawa%2C%20H.G.%20Enelow%20ed.%20N.Y.%201929-1934.json) |
| 2 | Cheshbon HaNefesh | חשבון הנפש | Menachem Mendel Lefin |  |
| 2 | Sefer HaYirah | ספר היראה | Jonah Gerondi |  |
| 2 | Even Shlomo | אבן שלמה | Samuel Maltzan |  |
| 2 | Chochmah UMussar | חכמה ומוסר | Simcha Zissel Ziv |  |
| 2 | Tikkun Middot HaNefesh | תיקון מידות הנפש | Solomon ibn Gabirol |  |
| 2 | Midrash Talpiot | מדרש תלפיות | Elijah HaKohen of Izmir |  |
| 2 | Sefer Charedim | ספר חרדים | Eleazar Azikri |  |
| 2 | Shemirat HaLashon | שמירת הלשון | Yisrael Meir Kagan |  |
| 2 | Madregat HaAdam | מדרגת האדם | Yosef Yozel Horwitz |  |
| 2 | Iggeret HaTeshuvah (Rabbeinu Yonah) | אגרת התשובה | Jonah Gerondi |  |
| 2 | Tzavaat Rabbi Yehudah HaChasid | צוואת רבי יהודה החסיד | Judah HeChasid |  |
| 2 | Yesod HaTeshuvah | יסוד התשובה | Jonah Gerondi |  |
| 2 | Sefer HaMusar (Kalatz) | ספר המוסר | Judah Kalatz |  |
| 2 | Tzemach Tzaddik | צמח צדיק | Leon of Modena |  |
| 2 | Teshuvot Rashi | תשובות רש״י | Rashi |  |
| 2 | Responsa of Mahariv | שו״ת מהרי״ו | Jacob Weil |  |
| 2 | Responsa of the Ritva | שו״ת הריטב״א | Yom Tov of Seville |  |
| 2 | Yachin UVoaz | שו״ת יכין ובועז | Duran family |  |
| 2 | Responsa of the Rif | תשובות הרי״ף | Isaac Alfasi |  |
| 2 | Kovetz Teshuvot HaRambam | קובץ תשובות הרמב״ם | Maimonides |  |
| 2 | Responsa of Maharam Lublin | שו״ת מהר״ם לובלין | Meir of Lublin |  |
| 2 | Responsa of Maharalbach | שו״ת מהרלב״ח | Levi ibn Habib |  |
| 2 | Chacham Tzvi | חכם צבי | Zvi Ashkenazi |  |
| 2 | Sheilat Yaavetz | שאילת יעבץ | Jacob Emden |  |
| 2 | Shvut Yaakov | שו״ת שבות יעקב | Jacob Reischer |  |
| 2 | Responsa Pnei Yehoshua | פני יהושע תשובות | Joshua Heschel of Krakow | [Sefaria export: Penei Yehoshua on Bava Kamma, Public Domain](https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Acharonim%20on%20Talmud/Penei%20Yehoshua/Penei%20Yehoshua%20on%20Bava%20Kamma/Hebrew/Penei%20Yehoshua%2C%20Warsaw%201861.json) |
| 2 | Shaagat Aryeh | שאגת אריה | Aryeh Leib Gunzberg |  |
| 2 | Avodat HaGershuni | שו״ת עבודת הגרשוני | Gershon Ashkenazi |  |
| 2 | Responsa of Maharitatz | שו״ת מהריט״ץ | Yom Tov Tzahalon |  |
| 2 | Responsa of the Mabit | שו״ת המבי״ט | Moses di Trani |  |
| 2 | Binyamin Zeev | בנימין זאב | Benjamin Zeev of Arta |  |
| 2 | Responsa of Re'em (Mizrachi) | שו״ת הרא״ם | Elijah Mizrachi |  |
| 2 | Responsa of Mahari ibn Lev | שו״ת מהר״י בן לב | Joseph ibn Lev |  |
| 2 | Ginat Veradim | גינת ורדים | Abraham ben Mordecai HaLevi |  |
| 2 | Chaim Shaal | שו״ת חיים שאל | Chaim Yosef David Azulai |  |
| 2 | Yosef Ometz (Chida) | שו״ת יוסף אומץ | Chaim Yosef David Azulai |  |
| 2 | Knesset Yechezkel | כנסת יחזקאל | Ezekiel Katzenellenbogen |  |
| 2 | Zichron Yosef | שו״ת זכרון יוסף | Joseph Steinhardt |  |
| 2 | Besamim Rosh | שו״ת בשמים ראש | Saul Berlin |  |
| 2 | Responsa Ktav Sofer | שו״ת כתב סופר | Abraham Samuel Benjamin Sofer |  |
| 2 | Divrei Chaim | שו״ת דברי חיים | Chaim Halberstam | [Sefaria export: Yad Avraham on Shulchan Arukh, Yoreh Deah, Public Domain](https://storage.googleapis.com/sefaria-export/json/Halakhah/Shulchan%20Arukh/Commentary/Yad%20Avraham%20on%20Shulchan%20Arukh%2C%20Yoreh%20Deah/Hebrew/Ashlei%20Ravrevei%20Shulchan%20Aruch%20Yoreh%20Deah%2C%20Lemberg%2C%201888.json) |
| 2 | Responsa of Maharam Schick | שו״ת מהר״ם שיק | Moses Schick |  |
| 2 | Ein Yitzchak | שו״ת עין יצחק | Isaac Elchanan Spektor |  |
| 2 | Nachal Yitzchak | נחל יצחק | Isaac Elchanan Spektor |  |
| 2 | Torah Lishmah | תורה לשמה | Yosef Chaim of Baghdad |  |
| 2 | Achiezer | שו״ת אחיעזר | Chaim Ozer Grodzinski |  |
| 2 | Chelkat Yoav | שו״ת חלקת יואב | Yoav Yehoshua Weingarten |  |
| 2 | Responsa of Mahari Assad (Yehudah Yaaleh) | שו״ת מהר״י אסאד | Judah Aszod |  |
| 2 | Tuv Taam VaDaat | שו״ת טוב טעם ודעת | Shlomo Kluger |  |
| 2 | Imrei Esh | שו״ת אמרי אש | Meir Eisenstadter |  |
| 2 | Panim Meirot | פנים מאירות | Meir Eisenstadt |  |
| 2 | Yeshuot Malko | שו״ת ישועות מלכו | Israel Joshua Trunk |  |
| 2 | Oneg Yom Tov | עונג יום טוב | Raphael Yom Tov Lipman Halpern |  |
| 2 | Zichron Yehudah | זכרון יהודה | Judah ben Asher |  |
| 2 | Yad HaLevi | יד הלוי | Isaac Dov Bamberger |  |
| 2 | Lev Chaim | לב חיים | Chaim Palachi | [Sefaria export: Lev Hakhamim on Tractate Semachot, Public Domain](https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Commentary%20on%20Minor%20Tractates/Lev%20Hakhamim/Lev%20Hakhamim%20on%20Tractate%20Semachot/Hebrew/Talmud%20Bavli%2C%20Vilna%201883%20ed..json) |
| 2 | Chikrei Lev | חקרי לב | Raphael Joseph Hazan |  |
| 2 | Chaim BeYad | שו״ת חיים ביד | Chaim Palachi |  |
| 2 | Siddur Rav Saadia Gaon | סידור רב סעדיה גאון | Saadia Gaon |  |
| 2 | Siddur HaGra | סידור הגר״א | Vilna Gaon |  |
| 2 | Siddur Im Dach | סידור עם דא״ח | Shneur Zalman of Liadi |  |
| 2 | Otzar HaTefillot | אוצר התפילות |  |  |
| 2 | Hoshanot | הושענות |  |  |
| 2 | Tikkun Chatzot | תיקון חצות |  |  |
| 2 | Meam Loez | ילקוט מעם לועז | Jacob Culi |  |
| 3 | Otzar HaGeonim | אוצר הגאונים | B. M. Lewin (ed.) |  |
| 3 | Sefer HaNeyar | ספר הנייר |  |  |
| 3 | Halakhot Pesukot | ספר הלכות פסוקות | Yehudai Gaon |  |
| 3 | Responsa of the Raavad | תשובות הראב״ד | Abraham ben David |  |
| 3 | Seridei Esh | שרידי אש | Yechiel Yaakov Weinberg |  |
| 3 | Igrot Moshe | אגרות משה | Moshe Feinstein |  |
| 3 | Yabia Omer | יביע אומר | Ovadia Yosef |  |
| 3 | Tzitz Eliezer | ציץ אליעזר | Eliezer Waldenberg |  |
| 3 | Chazon Ish | חזון איש | Avraham Yeshaya Karelitz |  |
| 3 | Michlal Yofi | מכלל יופי | Solomon ibn Melech |  |
