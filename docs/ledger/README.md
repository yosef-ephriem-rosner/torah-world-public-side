# License ledger (audit trail)

What it is: a dated snapshot of every text version the site uses (book text + each commentary), with its license, source link, and what that license allows, plus every version that was skipped, plus dated copies of the license texts relied on.

* `ledger.csv` / `ledger.json`: one row per version used (`flag` marks rows that need legal review, e.g. source portal terms).
* `skipped.csv`: versions NOT used and why (unknown license etc.).
* `summary.md`: counts. `licenses/`: copies of the license texts with sha256 + retrieval date in `licenses/INDEX.json`.
* `SHA256SUMS`: hashes of every file here. Verify with `sha256sum -c SHA256SUMS`.
* Each run is committed to git, so the commit history is the dated proof of what the site contained when. A second copy of the repo lives in the private mirror repository.
* Rebuild after adding books: `python3 scripts/ledger/build_ledger.py` (takes ~5 minutes), then commit.

Meaning of the license columns: see `docs/LICENSE_GUIDE.md`. Not legal advice.
