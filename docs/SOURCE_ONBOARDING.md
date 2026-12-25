# Repeatable system: add more books from any website (legal check first)

For each new source site / work, in this order:
1. **License gate** (write the result in docs/reports/sources-<site>.md with the quote, URL and date; nothing is guessed):
   - Allowed automatically: Public Domain, CC0, CC-BY, CC-BY-SA, CC-BY-NC (non-commercial site). Store the license + source URL on every version.
   - Not allowed: ND, "all rights reserved", unknown/blank, "research use only". Put in the ASK list (permission request drafted, sent only with the owner's approval).
   - Site terms unreadable (403) -> ASK, never assume.
2. **Discover** (new sites: workflow `Source crawler`, results in docs/sources/REGISTRY.md) (GitHub Actions, polite UA with contact, <=3 req/s): list works + counts -> docs/<site>/discovered.json. Example: `Discover Hebrew Wikisource texts`.
3. **Config**: add the work to the site's works.json (id, categories, prefix, section word). Compare with the live catalog first; if Sefaria already has it, still import as an extra *edition* (names it clearly) so users can compare.
4. **Import** (Actions, matrix per work) -> R2 sections/manifest/catalog via upload_pack.py. Every section carries `others`: links to the same work elsewhere (Sefaria, Wikisource, Internet Archive, HebrewBooks...) shown under "Other versions to compare". Links only, no copying.
5. **Verify** live (catalog entry, one section, Sources panel), then run links/clauses/search-index workflows for the new books.
6. **License ledger** (added 25 December 2026 after 491 seforim had been imported without it): `CLOUDFLARE_API_TOKEN=... python3 scripts/ledger/build_ledger.py`, then `python3 scripts/ledger/check.py` must say 0 missing. The workflow "License ledger" checks this every day except Shabbat and rebuilds it.
7. Log it in PROJECT_STATE.md.

Multiple editions of one text (e.g. Onkelos): `scripts/add_targum_versions.py` adds every allowed version as its own commentary row named with the edition. Same pattern can be reused for other texts with many editions.
Existing site-specific tools: Sefaria export (import_more_b.py), Wikisource (scripts/wikisource/).
