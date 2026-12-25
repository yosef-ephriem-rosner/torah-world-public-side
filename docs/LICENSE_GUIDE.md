# License guide: what each license lets this site do

Plain-language summary for the site owner. **Not legal advice**; have a lawyer confirm before relying on it, especially for the "commercial" questions.
The machine-readable version of this table is `RULES` in `scripts/ledger/build_ledger.py` (columns `commercial_ok`, `edits_ok`, `share_alike`, `attribution_required` in `docs/ledger/ledger.csv`).

| License | Free, large-scale | Commercial use (ads, fees, paid features) | Editing / adapting (reformat, split, tag, translate) | Conditions |
|---|---|---|---|---|
| Public Domain / CC0 | yes | yes | yes | none (still credit the source as good practice). Public-domain status can differ by country; Sefaria's label is the basis we rely on |
| CC-BY | yes | yes | yes | credit the author/source, link the license, say if changed |
| CC-BY-SA | yes | yes | yes | credit + any adapted version must be shared under the same (or a compatible) license |
| CC-BY-NC | yes, while non-commercial | **no** | yes | credit; non-commercial only |
| CC-BY-NC-SA | yes, while non-commercial | **no** | yes | credit; non-commercial; adaptations under the same license |
| CC-BY-ND | yes | yes | **no** (only the unchanged work) | credit |
| CC-BY-NC-ND | yes, while non-commercial | **no** | **no** | credit; unchanged work only |
| "unknown", empty, all rights reserved | **not without permission** | no | no | ask the rights holder (Sefaria says "unknown" means *unverified*, and advises assuming at least CC-BY-NC duties; that is not a grant). **Exception since 25 December 2026:** Sefaria's support answered the owner in writing on 16 December 2026 that versions marked "unknown" in Sefaria may be treated as CC-BY-NC. Such a version is used only when the author died before 1956, the print is old, the source site does not forbid copying, and it is no protected edition. It is Sefaria's word, not a license from whoever typed the text: on an objection the book comes down |

## What "non-commercial" means for a nonprofit
* The CC NonCommercial definition (BY-NC 4.0, section 1) is about the **use**: "not primarily intended for or directed towards commercial advantage or monetary compensation". Being a nonprofit does not by itself decide it, and a nonprofit can still use NC texts commercially.
* A free site with no ads, no fees, no paid tier and no sponsored placement is the clearest case, and **size/traffic alone does not make it commercial**.
* Gray areas to ask a lawyer about before doing them: ads, sponsorship or paid placement, paid accounts, selling the data, donation buttons tied to access, fundraising campaigns that use the texts.
* If the site ever becomes commercial, the NC rows in the ledger (`commercial_ok = False`, currently about 200 versions) must be removed or re-licensed first. The ledger makes that a one-line filter.

## What the site actually does with the texts
It displays them unchanged, adds notes beside them, cuts them into display clauses, indexes them for search, and tags topics. Those are the "editing" activities above; the site only imports versions whose license allows editing (NC-ND/ND are never imported).
