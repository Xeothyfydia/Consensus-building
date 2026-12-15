# Training evidence audit for batches 1–55

At 6727b50, the 350 prior candidate checkpoints span 77 events, 478 evidence links and 89 distinct batch/source/text combinations. These are leads only. No outcomes were consulted and no evidence was promoted.

Run `python prior_audit.py` here with Python 3.11+ to reproduce prior_checks.jsonl offline using the checked-in prior_sources.jsonl. The reference is a local filename and one-based line, with a zero-based evidence index. Join by claim to the source audit. For a fresh comparison, run `python prior_audit.py /tmp/prior-docs --fetch` with curl and Poppler. This regenerates both files. Cached bodies are named by SHA-256 of URL, and the source ledger hashes the returned bodies. A repeat fetch can differ, especially for dynamic pages. The Clerk URL is normalized to historycms.house.gov. Excerpts collapse whitespace and dot leaders. PDF extraction produced Poppler drawing and font warnings. The relevant excerpts remain readable.

## Timing

All 478 links clear both strict cutoffs on recorded timestamps, including nested sources. Minimum gaps were 269,096 seconds before the quote and 341,096 before the checkpoint. Batches 35 and 37 understate the latest timestamp at top level across ten links. Use the latest component date. In batch 35 a press point ahead of the meeting does not prove attendance at the meeting.

These are recorded-time checks. Publication dates and file modification dates are proxies for availability. A successful live retrieval does not prove historical availability. In particular, 31 Senate links in batches 16 and 23 use the opening date of Congress as publication time. Require independent date support. Preserve the 49 existing boundary withholds.

## Source support by link

- 242 Clerk matches across 199 checkpoints. The script checks candidate names and votes together, recomputes margins, checks statewide presidential totals in one row, and reconstructs Arizona district winners. The Minnesota Senate shares are recomputed. Historical districts need explicit boundary caveats.
- 104 more links have publisher excerpts, bringing the union to 282 checkpoints. This is a narrower check of key numbers in context. It does not validate all calculations, dates or prose.
- 94 links have secondary evidence only, including pinned Wikipedia revisions. 13 have partial multi-source checks. 25 had no successful lead retrieval in batches 31, 33, 36, 38, 39, 43 and 52. The remaining 68 checkpoints outside the union above require stronger sources.
- For non-Clerk pages, not_literal tracks top-level numeric values absent as literal numbers anywhere in extracted text. Scaled quantities, decimal commas and calculated fields often differ. A number appearing on a page alone cannot establish attribution.

## Novelty and relevance

The prompt comparison screens exact numeric values after thousands-separator normalization against the rendered final user message. 91 links have some overlap, often a common small integer. The Bank of Canada rate and Trump Mobile price already appear in their prompts. Keep only independently verified incremental details. Absence of a match cannot establish semantic novelty.

23 later links repeat earlier numeric vectors within a checkpoint. Batch 49 repeats batch 6 votes, and batches 24–25 overlap rounded earnings or volume in batch 2. Deduplicate by claim before considering incremental precision. Calculated intervals remain derived, and repository creation does not establish release.

Relevance categories describe historical context. In particular, 96 statewide presidential returns attached to primary or nomination questions are weak proxies for candidate support within a party. Another 29 indirect links cover related events or metrics without directly measuring the forecast target. Do not use these counts as changes to frozen coverage.
