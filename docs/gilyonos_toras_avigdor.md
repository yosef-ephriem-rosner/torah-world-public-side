# Job: booklets of Toras Avigdor (Rav Avigdor Miller zt"l)
**Permission, by mail from Toras Avigdor, 27 December 2026:** "you may absolutely share our material on your site, as long as it is unaltered & attributed to Toras Avigdor." Not included: Rav Miller's printed seforim (ask Simchas HaChaim Publications).
* Source: the site's own public list, 4,277 PDF files: `scripts/gilyonos/list_toras_avigdor.py` (some pages fail at the first try: repeat them). English (`TA-<Parsha>-<year>`), children (`TA-Junior-...`), Hebrew, Yiddish, Q&A leaflets (Yiddish, Spanish).
* First step: links, no copies. On every parsha (Chumash by perek range, as PARSHA in `scripts/shiurim/build_harbracha.py`) a closed card "Toras Avigdor on this parsha": newest booklet first, language and children's edition named; leave out "EasyPrint" doubles; test that every link answers.
* Unaltered: show or link the PDF as it is. No extracted text on the page before they agree (for search, ask).
* Every card: Rav Miller zt"l, Toras Avigdor, link to https://torasavigdor.org/ for subscribing and donating.
* A page with all booklets by parsha and moed, linked from the Shiurim page or Gilyonos.

## Every week, by script (no AI)
* `scripts/gilyonos/weekly_toras_avigdor.py`, run by `.github/workflows/toras_avigdor_weekly.yml`: Wednesday 16:00 UTC (18:00 Israel in winter), retries Thursday 08:00 and Friday 05:00 UTC. A run stops at once when the week is done, on Shabbat or on Yom Tov in Israel (pyluach).
* It works out the coming Shabbat's parsha (diaspora order, Israel accepted too), finds that week's page on https://torasavigdor.org/parshah/, opens its `/hebrew/` page and takes the booklets: Hebrew (`NN_<parsha>.pdf`, new kind `he`), Hebrew children, English, English junior; "EasyPrint" doubles left out. Each link must open as a PDF. Hebrew is required; without it the run says "not yet" and the next run tries.
* It changes only that parsha's entry in `public/toras-avigdor.json` (Hebrew first) and logs to `data/gilyonos/toras_avigdor_weekly.json`; the workflow commits, starts `deploy.yml` (a push by a workflow does not start it) and checks the live card in a browser (`scripts/gilyonos/check_avigdor_card.js`).
* Their Wednesday mail carries the same files earlier; the script does not read mail. If their site stops posting the Hebrew booklet, the Friday run fails (red) and says so.
* Test without the network: `--html-dir DIR` (listing.html, booklet.html) and `--no-link-check`; `--date YYYY-MM-DD` to act as on another day.
