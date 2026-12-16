# Macro source verification

All 62 rows matched the cited figures, periods and release days. They represent 45 distinct observations in 41 official releases. Reuse across events accounts for the other 17 rows. This audit covers `../../macro/facts.jsonl` (SHA-256 `2184be2704e6841c5142046c777f4bbc2f0e290f2f631075ae38507c48233675`). The separate treasury.jsonl is outside scope.

Run `python3 check.py "$(mktemp -d)"` from here on Linux with Python 3.11+, curl, Poppler pdftotext, English month names and internet access. A reused directory replays cached responses. A failed check returns nonzero. Columns in results.tsv give the one-based input line, period, UTC bound, value, cross-check detail and SHA-256 of the retrieved response. Live HTML can change, so byte identity across downloads is not required.

The script tests every quotation after normalizing whitespace and case. It checks end-of-day UTC against the printed release date. The evidence by release type was as follows.

* BLS CPI, 12 rows. Table A independently confirms the all-items monthly change in the penultimate column or the core 12-month change in the last column. June's monthly decline carries a negative sign.
* BLS employment, five rows. Summary table A confirms the seasonally adjusted unemployment rate for ages 16 and over in the fourth numeric column. The last column is a change.
* Bank of England, 11 rows. The minutes list nine members present in each release. March unanimity therefore means nine votes to hold. Other summaries give explicit splits. February and July pages disclose later corrections about survey expectations and a date respectively. March discloses a same-day correction about neon. None of those notices concerns the vote count.
* Bank of Canada, 12 rows, and Reserve Bank of Australia, five rows. The cited decision text identifies the overnight target and cash rate target respectively.
* BEA, 17 rows. First-page embargo notices, estimate versions and signed annualized real GDP changes agree with the cited quarters. Later revisions remain separate observations.

The checks apply to retrieved releases. They cannot establish byte-for-byte historical availability or exclude undisclosed edits. They do not test market linkage, cutoff routing or outcomes.
