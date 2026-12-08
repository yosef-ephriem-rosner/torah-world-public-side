# Site QA findings

| Page / URL | Problem | Severity | Status | Commit |
|---|---|---|---|---|
| Home (390 px, EN) | Hint "press / to search the texts" shows an empty box where the key label should be (the "/" is not visible in the key box). Not yet verified in code. | low | open | - |
| Home (EN) | "Mishna" (library tile) vs "Mishnah" (start tile): inconsistent spelling. | low | open - needs decision (which spelling) | - |

No glitches found on the home page at 1280 px and 390 px: no horizontal overflow, no console errors, no 4xx/5xx requests.

HANDOFF: low session stopped here
Checked: home page only, EN, 1280 px and 390 px. Not checked yet: Hebrew UI, other pages (chavrusa, topics, shiurim, links, mefarshim, bookmarks, search, about/terms/privacy, reader pages for Genesis, Mishnah, Gemara, Psalms), RTL/LTR, nikud, console errors on those pages.
