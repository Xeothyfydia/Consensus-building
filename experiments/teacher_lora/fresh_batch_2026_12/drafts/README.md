# Fresh-family batch, December 2026 (DRAFT, not verified, not frozen)

Packets for the frozen claim-count test (`DIAGNOSTIC = "frozen_coverage_test"`). The 26 outcome-blind candidates come from `training_data/simple_forecasting_v1/verification/fresh_batch_candidates_2026-12-02_DO_NOT_PROMPT.json` (branch `claude/eager-goldberg-oymsz8`).

## Timing rule
- The forecast cutoff (`forecast_as_of_utc`) is the same as in the screen.
- The crowd snapshot moves to **cutoff minus 21 days** (`planned_crowd_snapshot_utc`), so it is set without looking at prices or outcomes.
- Claims are used only if dated **after the snapshot and before the cutoff**. Older facts are left out because the crowd could already see them.

## Status
- 10 questions have in-window claims: 7 with 2 claims, 3 with 1 claim (`draft_packets.jsonl`).
- 16 questions have no in-window claims (`no_window_evidence.json` gives the reason for each). Under the frozen rule, both Qwen arms see an empty evidence field for these.
- `crowd_probability` / `crowd_observed_at_utc` are still empty. They need the price pull in `price_requests.md`, done with the screen's method. After that, re-apply the 3–97% band.
- `resolution_criteria` is still TODO. It must be copied verbatim from each market's rules text.

## Known weaknesses (read before freezing)
1. **No byte-hashed source captures.** This environment can't reach the Wayback Machine or fetch pages directly. Sources were read through a web reader, and `excerpt_sha256` hashes the quoted excerpt, not the page. The verification script's source-byte check is therefore not satisfied.
2. **Some publication dates are inferred.** GosuGamers shows only relative dates, and OLBG shows "Oct 12" with no year. These are noted per packet.
3. **The curator saw outcomes.** Search results often showed post-cutoff headlines while claims were being found. Claim text uses only in-window facts, but the choice of which facts to include was not fully blind.
4. **Leakage risk:** in the Jensen Huang question, a Trump "would not mind" remark of unknown date may itself settle the market. It needs a human check, or the question should be dropped.
5. **Bookmaker odds (Ballon d'Or) are a second crowd,** not news. Consider dropping those claims.
6. **Few questions test the rule.** Only 7 multi-claim packets exercise it, so this batch alone has little power.
7. **The notebook crashes on zero-claim packets:** `packet["evidence"][0]` is evaluated before the `frozen_test` override. This must be fixed in the pinning PR.

## Files
- `draft_packets.jsonl`: model-facing draft packets, plus `family`, `planned_crowd_snapshot_utc` and `curation_notes`. These fields are stripped from the final `packets.jsonl`, and `family` moves to `scores.jsonl`.
- `no_window_evidence.json`: the questions with no in-window claim, and why.
- `price_requests.md`: the price pull to paste to the session that can reach Kalshi and Polymarket.

Outcomes are deliberately absent from this folder.
