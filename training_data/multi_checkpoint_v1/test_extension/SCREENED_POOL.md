# Held-out extension screening scope

The saved screen contains 69 qualifying contract entries across 17 Kalshi parent events. It covers selected climate and economic series queried in this collection pass. This count excludes unsuccessful raw searches and does not estimate the number of eligible markets across Kalshi.

The original screen required a window of at least 42 days and used five candidate checkpoint fractions (10%, 30%, 50%, 70%, 90%), a seven-day minimum spacing, quotes no more than seven days old and a maximum YES spread of 0.10. Admission required at least three usable checkpoints. Contracts were grouped by native parent ticker. The representative contract minimized the distance between its middle checkpoint midpoint and 0.5, using the upper middle for even counts and market ID to resolve ties. Dated evidence and independent-family checks followed.

To reconstruct the saved pool at commit 05a448b, combine each batch event's `parent_event` and `eligible_sibling_contracts` with the `parent_event` and `screened_contracts` arrays in `remaining_screened_queue.jsonl`. Three parents were admitted across batches 1–3. The other 14 were frozen in commit 00a12e1. Join these 14 by parent ticker to `remaining_screened_dispositions.jsonl`. Every queue parent has a disposition. The two unverified-vintage cases would require new historical source material to reopen.

The three admitted families contribute 12 checkpoints and 27 dated evidence records. Venue settlement is stored separately. The repository preserves the qualifying-contract inventory and selected price-history provenance. It does not preserve a full exchange-wide discovery snapshot or a rejection log for every raw contract.
