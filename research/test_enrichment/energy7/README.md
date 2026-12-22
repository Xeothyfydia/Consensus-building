# State gasoline price thresholds

Use Florida as the primary state target. New York is a geographic sensitivity check. Both depend on US oil and refining costs, the same nationwide fuel shock, and AAA price collection. National gasoline, diesel, oil futures and inventory questions in the broader datasets can be correlated with these state series. Do not count Florida and New York as two independent energy shocks.

| State | Rule | Captured contracts | Qualifying | Visible readings |
|---|---|---:|---:|---|
| Florida | Exceed $4.50 by December 31, 2026 | 6 | 5 | 5, 6, 8, 10, 11 |
| New York | Exceed $4.60 by December 31, 2026 | 8 | 7 | 6, 8, 10, 12, 14 |

The cached listings are restricted to contracts with positive volume and at least 42 days open. Both states have the same nominal year-end deadline. Actual closure dates differ and can convey information about the event. Use **only checkpoint input** for forecasting, never the event metadata, siblings, archived pages, candle series or final checkpoint count. The original closest-to-half middle midpoint rule runs separately on each parent. The Florida $2.90 and New York $3.50 contracts failed the quote/window screen. Questions make the state and strict upper threshold explicit using rules_primary. Full stored midpoint precision is retained.

## Evidence and replay

Run `python -B build.py` in this directory then `python -B ../audit_extensions.py`. The optional `python -B screen_new.py` uses the workspace metadata and screening helpers. The manifest maps release IDs to AAA regional newsroom URLs. Files with a .gz suffix are compressed issuer HTML and hashes are over the original bytes. The Florida February 16 page contains invalid UTF-8 bytes. Text decoding uses replacement characters, and the relevant price text is readable.

AAA Auto Club Group reports supply Sunday statewide observations for Florida. Publication dates follow the page's Chicago timezone. The February 15 observation was published February 16. The conservative availability bound is 08:00 UTC on the day after the later of local publication date and UTC modification date. Reports are an available sample, with gaps in February. Quoted statewide readings take precedence over week-over-week differences, which can differ slightly due to rounding. AAA Western and Central New York reports supply Monday New York State prices. The New York pages give a dated article with no independently verified edit history, so availability uses 08:00 UTC the day after the article date. Each release precedes the observed quote strictly and the checkpoint by at least 24 hours.

## Exclusions

The full and pilot questions and three simple verification splits showed no matching parent or state gasoline target. Both parents were absent from the earlier extension and its queue. The national Election Day parent already appears in training, and strategic reserve levels recur in the simple splits. Earlier 2024–25 gasoline, fertilizer, commercial mortgage and residential mortgage listings were exploratory and excluded to keep this addition in 2026. No outcome labels or scores were collected.
