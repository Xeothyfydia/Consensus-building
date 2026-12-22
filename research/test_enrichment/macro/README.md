# Macro release evidence

The 62 rows in `facts.jsonl` cover 11 existing event keys. They supply at least two distinct releases for each of the 48 inventory checkpoints after filtering. For each checkpoint, match the exact event key and require `published_by` to precede **both** `crowd_observed_at_utc` and `as_of_utc` as UTC instants. The file is a pool of candidates across dates. Later releases are ineligible for earlier checkpoints.

BLS and BEA records use the release embargo date. Bank of England records use the published date. Bank of Canada and Reserve Bank of Australia records use the announcement date printed on the decision release. Each bound is 23:59:59 UTC that day. Proof excerpts normalize whitespace. March's unanimous UK vote counts the nine committee members named in the attendance list. Decision periods use announcement dates. Monthly data periods identify the reference month. GDP estimates describe revisions for the same quarter, so select the latest eligible vintage per quarter for a time series.

Overlaps with baseline observations were excluded, including May US unemployment and core CPI, April headline CPI, the UK June vote for Polymarket, the Australian May decision, and the third Q1 2025 GDP estimate. Unchanged rates and equal vote counts at separate meetings remain distinct releases.

## Treasury publication proxies

`treasury.jsonl` is separate and excluded from verified coverage. The 16 rows across two keys use monthly net customs duties in millions of dollars from the first numeric column of the Treasury receipts table. June is already in the baseline. The following month-end UTC is a **proxy** based on Treasury's normal eighth-workday schedule and archived PDF metadata. October 2025 was delayed. Its PDF has a modification time of November 25 at 18:00:25 UTC and its proxy is November 30. File modification does not prove publication. Require independent date confirmation before inclusion in a verified set.

## Reproduction

From this directory run `python fetch.py` followed by `python build.py` using Python 3.11+, curl and pdftotext. The inventory and baseline directory is set in check.py. Downloaded text is temporary and may include unrelated navigation. Only the matched excerpts in the JSONL files are intended for review.
