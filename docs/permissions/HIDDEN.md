# Hidden for lack of permission

Made 2 January 2027 on the owner's words: "hide anything done without permission."

Checked against his Gmail (permission threads) and the license ledger: every other source on both sites has a written yes, or an open license read on the source's own page (Sefaria's license per version, Torat Emet CC BY-NC-SA, Yeshivat Har Bracha CC BY 4.0, Taamu's download terms, archive.org CC licenses of Rabbi Yitzhak Grossman and Rabbi Klein).

| Source | Versions | What is hidden |
|---|---|---|
| Friedberg (fjms.genizah.org) | 1,423 | 70 books whose main text is theirs (Maaseh Rokeach, Tzafnat Paneach and others) and their commentaries on the Mishneh Torah books (Ohr Sameach, Kiryat Sefer, Even HaAzel and others) |
| On Your Way (tora.ws) | 241 | 15 books whose main text is theirs and their versions of commentaries (Bartenura, Ikar Tosafot Yom Tov, Metzudot and others) |

How: `docs/permissions/hidden_sources.json` -> `scripts/hidden/build_hidden.py` -> `worker/hidden.js` (server: 404 for the books and their page photos; commentaries left out of pages, manifests, search, links, tie lists) and `public/hidden.js` (book lists, finder). The strict address uses the same server code. Nothing was deleted: the texts stay in R2.

Bring one back (after a yes in writing): remove its entry from `hidden_sources.json`, run `python3 scripts/hidden/build_hidden.py`, push to main.

The two public offline releases of 14 and 15 December contained Friedberg books; they were set to draft (not deleted). Publish again with `gh release edit <tag> --draft=false` once permission comes.
