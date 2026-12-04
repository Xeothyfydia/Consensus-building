# Fresh-family batch, December 2026

`fresh_batch_2026_12.zip` (SHA-256 `7e63ce344cbf78774bee1d83b69bc448d0506b994327e6f6d5ca2770cf0a65ea`) is the input to the frozen claim-count test (`EXPERIMENT = "diagnostics"`, `DIAGNOSTIC = "frozen_coverage_test"`). It holds `packets.jsonl` (model-facing), `scores.jsonl` (outcomes and families, never shown to the model) and `manifest.json`.

- **23 questions, 23 families**, none overlapping the original archive, the updated dataset or either earlier fresh holdout.
- **Claim counts:** 6 packets with two claims, 2 with one, 15 with none. Only the 6 two-claim packets give the claim-count arm different input from the no-evidence arm.
- **Timing:** the crowd snapshot is about 21 days before each cutoff, and every claim's source became available between the snapshot and the cutoff.
- **Excluded:** 3 candidates whose markets opened after the planned snapshot (Jensen Huang, Kai Cenat, Janesville).

Rebuild with `python3 -I experiments/teacher_lora/fresh_batch_2026_12/build_batch.py CANDIDATES_JSON` from the repo root. `CANDIDATES_JSON` is the screen file on branch `claude/eager-goldberg-oymsz8`. Inputs: `crowd_prices.jsonl` (prices and rules text) and `drafts/` (claims and sources). `manifest.json` lists known limitations: no byte-hashed captures, some inferred publication times, a single reviewer, and claim selection done after resolution.
