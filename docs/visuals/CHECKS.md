# Checks of the visuals (step 3 of docs/VISUALS.md)
The checking pass is made after the drawing, with every source opened again on the live site. Two parts:
1. **Machine:** `python3 scripts/visuals/check.py <work>` loads each source fresh and compares every quotation word by word (vowels and trope left out).
2. **Reading:** `check.py <work> <id> --read` prints the visual beside its sources in full; every cell, number and name is compared with them.

Who checked: the builder session in a separate pass, not a second person. A rav or talmid chacham has not looked at them yet.

## Shemos, Vaera and Bo
| Visual | Sources opened | Result |
|---|---|---|
| ex-makkos (7:14) | Shemos 7:15-10:23, 11:4-8, 12:13, 12:29; Rashi 7:19, 8:12; Ibn Ezra 8:12 | Corrected: pestilence, 9:6 "all the livestock" added. Now agrees. Shown |
| ex-hasraah (7:26) | Rashbam 7:26, Sforno 8:12, Chizkuni 8:15, Rabbeinu Bachya 10:1, Ramban 8:15 | Agrees. Shown |
| ex-makkah-yamim (7:25) | Rashi, Daas Zekenim, Ibn Ezra, Rashbam, Rabbeinu Bachya 7:25; Ibn Ezra 9:10; Lekach Tov 8:10; Shemos Rabbah 9 | Agrees. The midrash does not say which Tanna said which; written so. Shown |
| ex-makkos-chodesh (10:4) | Seder Olam 3, Eduyos 2:10, Rabbeinu Bachya 10:5, Ramban 10:4, Lekach Tov 8:10 and 10:24, Tur HaAroch 9:32, Ibn Ezra 9:10 | Agrees. Months that a mefaresh gives only by his order are marked "follows from the order". Shown |
| ex-makkos-yisrael (7:24) | Ibn Ezra 7:24, Shemos Rabbah 9, Ramban 8:18, Tur HaAroch 7:25 | Agrees. Shown |
| ex-lev-paroh (7:3) | All pesukim named in it; Rashi and Ramban 7:3 | Agrees. Shown |
| ex-levi-tree (6:16) | Shemos 6:16-25, 7:7; Rashi, Rashbam, Ibn Ezra, Chizkuni, Daas Zekenim, Ramban on them | Corrected: Ramban 6:23 does speak of Yocheved ("daughter of Levi"); it was marked "not stated". Shown |
| ex-levi-shanim (6:18) | Rashi 6:16, 6:18, 12:40; Seder Olam 3; Seder Olam Zuta 1; Seder HaDoros (years 2195-2448) | Corrected: the opinion of Shalsheles HaKabbalah on Kehos added, which Seder HaDoros rejects. The years of Kehos and Amram are marked as in doubt. Shown |
| ex-430 (12:40) | Rashi, Rashbam, Ibn Ezra, Sforno, Ramban 12:40-42; Seder Olam 1, 3 | Agrees. Of Ramban only the explanation that he calls the clearest is drawn; the text says that he brings others too. Shown |
| ex-nisan (12:3) | Shabbos 87b with Tosafos; Seder Olam 5 | Agrees. Days that no source names are marked "calculated". Shown |
| ex-bein-haarbayim (12:6) | Rashi, Ramban, Ibn Ezra 12:6 | Corrected: Ramban's reason for "evenings" was too free; now his words, and that he also allows Rashi's. Shown |
| ex-dam (12:7) | Mechilta on 12:7 and 12:22; Rashi 12:13, 12:22; Ibn Ezra 12:7; Rashbam, Chizkuni, Sforno 12:22 | Corrected: Rabbi Yonasan and Sforno's order added. The form of the door is not from a source; the text says so. Shown |
| ex-pesach-doros (12:11) | Pesachim 9:5 with Bartenura; Rashi 12:3; Ramban 12:24 | Corrected: a view taken out, because Ibn Ezra 12:3 brings it only in the name of Yefes, a Karaite. Shown |
| ex-tefillin (13:16) | Menachos 34b with Rashi and Tosafos | Agrees. Shown. Left out on purpose: Rashbam 13:9 "by the depth of the pshat", which is not about the order; the lead decides |

Open: Mizrachi, Kli Yakar, Or HaChaim, Malbim and Haamek Davar were searched by key words for these subjects, not read from end to end.

## Temurah 14-27 (made 28 December 2026, not shown yet)
All 11 are `"checked": false` until a second session has read them. The maker's own pass: every quotation compared by script with the live text; each table read against the Gemara, Rashi and the Rambam named in it. Two corrections: the wording on Rabbi Akiva and the bechor (21a-b), and the eighth case of the Mishnah 22b, which was missing.
For the reader, places to look at first: tem-vlados (six korbanos in one table), tem-nekeva (what the Mishnah does not say of the female for an olah), tem-tachas (the drawing takes the four animals of chullin in Rav Ashi's question as whole, as in the question before; the Gemara does not say it).
Not compared: Rabbeinu Gershom place by place, Shitah Mekubetzes, Tur and Shulchan Aruch (they have no laws of these korbanos), Raavad and Kessef Mishneh on the Rambam.

## Sukkah 40a-46b (made 28 December 2026, not shown yet)
All 12 are `"checked": false` until a second session has read them. The maker's own pass: 146 quotations compared by script with the live text, tables written from the Gemara, Rashi, Tosafos, Rambam and Shulchan Aruch named in them. Generator: `scripts/visuals/make_sukkah.py`.
For the reader, places to look at first:
* suk-aravah-mizbeach: the measures are Rashi's; the slant of the branch is calculated from them (11 amos long, over the corner of the sovev). Whether "over 2 amos" and "under 2 amos" say what Rashi means.
* suk-hakafos: the plan has no measures and no ramp; the row "Rabbi Elazar: how the aravah is done, not stated here".
* suk-sheviis-shimush: firewood for Rabbi Yose follows Rashi's own reading on 40a; his other explanation (Bava Kamma, brought by Tosafos) stands only in the text.
* suk-lulav-shabbos: the third view sets the start of the sugya (43a) beside its conclusion (44a).
* suk-esrog-muktzah: on the bar of Rabbi Yochanan the twilight before the eighth is not drawn apart.
Not compared: Rosh, Ran, Rabbeinu Chananel place by place, Reshimos Shiurim, Raavad. Not made: 43a-b "yamim" (the derivation), the double colonnade of 45a (no measures in the sources), "derech gedilasan" 45b.

## Mishnah Berurah 453:4-455:4 (made 28 December 2026, not shown yet)
All 10 are `"checked": false`. The maker's own pass: 82 quotations compared by script with the live text (Mishnah Berurah, Shulchan Aruch, Biur Halacha, Tur, Biur HaGra, Rambam, Pesachim with Rashi). Every one says that a rav should be asked. Generator: `scripts/visuals/make_mb.py`.
For the reader, places to look at first:
* mb-mayim-zman: the hours are drawn roughly; "the whole night, twelve hours" for water drawn at twilight is put together from s.k. 4 and 6.
* mb-pesach-yom-alef: "night of the 13th" is read as Thursday evening; the row of Shabbos twilight follows from the reason in s.k. 15 and is marked so.
* mb-mayim-dieved: "on purpose" and "by mistake" are set apart from one sentence of Shulchan Aruch 455:3 with s.k. 33-37.
* mb-bor and mb-shemesh: the drawings show the idea; no source gives the form.
* mb-gezulah: "no berachah" for the thief in every case follows s.k. 18.
Not compared: Kaf HaChaim, Pri Megadim, Shulchan Aruch HaRav, Aruch HaShulchan. Not made: 453:1 (the five grains need a researcher as source), 454:1 (bran: the names are disputed), 454:3, 455:5-6 (salt, spices).
