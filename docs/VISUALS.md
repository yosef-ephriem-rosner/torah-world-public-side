# Visuals: a "mefaresh" made of pictures, charts, dates and numbers
Ordered by the owner on 28 December 2026. This file is the contract for every session that works on it.

## First round
Study of 3-16 January 2027 (weeks of Vaera and Bo). Live by Thursday 31 December, evening, or as much as is really checked.
| What | Where |
|---|---|
| Parshas Vaera, Shemos 6:2-9:35 | tanakh-exodus |
| Parshas Bo, Shemos 10:1-13:16 | tanakh-exodus |
| Daf yomi, Temurah 14-27 | bavli-temurah |
| Amud hayomi (Dirshu), Sukkah 40a-46b | bavli-sukkah |
| Daf HaYomi B'Halacha (Dirshu), Mishnah Berurah 453:5-455:6 | halakhah-mishnah-berurah, sections 267, 268, 269 = simanim 453, 454, 455 |
| Mishnah yomi, Negaim 13:4-14:13, Parah 1:1-2:2 | mishnah-negaim, mishnah-parah |
| Bameh Madlikin, Mishnah Shabbat chapter 2, explained by the Gemara Shabbat 20b-35b | mishnah-shabbat |

Found places and the schedule day by day: `docs/visuals/found/` (77 places, 33 of usefulness 3; outside Exodus the opinions are mostly not compared yet). Ramban on Exodus: `tanakh-ramban-on-exodus`, section = chapter + 1.

## Four steps
1. **Find** (light AI): place, kind of visual, why, usefulness 1-3. Only 3 goes on in the first round.
2. **Make** (stronger AI, scripts draw).
3. **Check:** a separate pass reads the visual against the text and each mefaresh it names. Doubtful = held, with the reason.
4. **Show** on the page, with its sources, marked "drawing made with AI" or with the credit of the photo.

## Rules
* **Every opinion.** Look in the pshat, Rashi, Ramban and the other rishonim and acharonim on the place (Gemara: also Tosafos, Rambam, Tur and Shulchan Aruch). Where they agree, one visual names them. Where they differ, one view for each, side by side or with a switch, each with the name and the exact place. Never decide between them and never join two into one picture. What no mefaresh states is written as "not stated", not invented.
* A quotation is copied from the text on our site and its place is given. Nothing from memory.
* **Dates** only from Seder Olam Rabbah, Seder Olam Zuta, Seder HaDoros, Tzemach David, Sefer Yuchasin, Iggeres Rav Sherira Gaon and seforim of that kind that are in the public domain or openly licensed. Each date has its place in the sefer. Where they differ, all are shown. The secular year is only calculated from the Jewish year and is marked "calculated"; no other chronology.
* **People:** no pictures of girls or women; where the subject needs one, only a plain icon or stick figure. Nothing immodest in any way. Men too: simple figures, no invented faces of the Avos, Moshe Rabbeinu or Tannaim. No picture of HaKadosh Baruch Hu or malachim. No idols or signs of other religions.
* **Plants, animals, materials, tools, coins, measures:** every identification has a source (Gemara, Rashi, Aruch, Rambam, a named researcher). If it is not certain or disputed, say so and show the options. A real photo or an old drawing is best.
* **Photos:** only public domain, CC0, CC BY or CC BY-SA, read on the page of the file itself. Keep author, address, license. No picture whose license is unclear.
* Holy names are never written in a picture or a data file: use ד', אלקים, קל, שקי, צבקות.
* The repository is public: no contacts, no private mail.

## Tool
Decide for each visual, the simplest that explains it: text table or timeline, then SVG (charts, family trees, maps, plans; sharp, small, can be corrected), then three.js (when turning or opening it helps; runs in the browser), CAD (OpenSCAD, CadQuery: exact measures, gives a model for three.js and a drawing), Blender (only for a rendered picture or a complicated form; slow, large files). PDF only as a page to print.
A page must stay fast on a phone: a picture up to 150 KB, 3D loads only after a tap.

## Files
`public/visuals/<work>.json`, pictures in `public/visuals/img/`:
```
{ "<sec>": [ { "id": "ex-7-9-tanin", "at": "7:9", "label": {"he": "", "en": ""} (only if "at" is not the printed place), "kind": "chart|tree|timeline|map|plan|photo|drawing|numbers|3d",
  "title": {"he": "", "en": ""}, "text": {"he": "", "en": ""},
  "views": [ { "who": {"he": "", "en": ""}, "source": "Rashi, Exodus 7:9", "quote": "", "file": "/visuals/img/x.svg", "text": {"he": "", "en": ""} } ],
  "credit": {"author": "", "url": "", "license": ""}, "made": "ai-drawing|photo|old-drawing", "checked": false } ] }
```
Only `"checked": true` is shown. The checker is not the pass that made it.

## Who does what
| Session | Branch | Work |
|---|---|---|
| Visuals 1, finder | claude/visuals-find | step 1: `docs/visuals/found/<work>.md` |
| Visuals 2, builder | claude/visuals-build | display on the site, tool decision, steps 2 and 3 for Vaera and Bo, then the daf |
| Visuals 3, plants and materials | claude/visuals-realia | Bameh Madlikin: steps 1 to 3, data and photos |
Nobody pushes to `main`; the lead looks first.
