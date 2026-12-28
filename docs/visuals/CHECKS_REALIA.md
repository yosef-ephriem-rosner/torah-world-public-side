# Checks: plants and materials of Bameh Madlikin (Mishnah Shabbat chapter 2)
The checking pass is separate from the making: every text is fetched again from the site without a cache (`VIS_CACHE=$(mktemp -d) python3 scripts/visuals/build_shabbat2.py`: a quotation that is not literally in the text stops it), every license is read again at its source (`python3 scripts/visuals/check_credits.py`), and the pictures are looked at again.
iNaturalist refuses scripts on its web pages, so its licenses are read in two other places: the photo's own public record at iNaturalist and the record of the same photo at GBIF. Both must agree.

| Item | Sources opened again | License read at | Result |
|---|---|---|---|
| sh-2-1-kik, שמן קיק | Shabbos 21a with Rashi; Yerushalmi Shabbos 2:1 with Pnei Moshe; Bartenura, Rambam, Yachin on 2:1; Aruch s.v. קק, קזא; Shulchan Aruch OC 264:3; Jastrow s.v. קיק, קיקיון, קיסוסא; Löw 1881 no. 298; Elbaum no. 118 | iNaturalist records and GBIF (5), Commons file page (1), Wellcome record (1) | right; the bird is marked "not known" |
