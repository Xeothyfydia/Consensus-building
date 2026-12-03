# Fresh batch 2 (frozen claim-count test, second batch)

`fresh_batch_2.zip` is the second batch of questions from event families never used before, for `DIAGNOSTIC = "frozen_coverage_test"` in `notebooks/evaluate_schema_constrained_forecasts.ipynb`.

## Contents
- 92 questions, 92 families. 30 have two or more in-window claims (28 with 2, 2 with 3), 8 have one claim and 54 have none.
- 9 of the 101 screened candidates were dropped. The reasons are listed in `manifest.json` under `excluded`. Most were dropped because the deciding event happened inside the claim window, for example the Bristol Bay forecast release, the COMP360 NDA submission, the Lollapalooza set and the VMAs.
- Every no-claim question has a short reason in `manifest.json` under `no_claim_reasons`.

## Timing rule (same as batch 1)
- The crowd snapshot is the forecast cutoff minus 21 days. Crowd prices come from the screen (`candidates.jsonl`).
- Claims come only from pages published after the snapshot and before the cutoff. `build_batch.py` asserts this for every source.

## Outcome blindness
- Claims were written to `curation/claim_notes.jsonl` (one row per candidate, indexed by row in `candidates.jsonl`) before outcomes were opened.
- `build_batch.py` is the only step that reads `outcomes_DO_NOT_PROMPT.jsonl`, and it never prints outcomes.
- The curator still saw some post-cutoff headlines in search-result titles, so selection is not fully blind.

## Overlap
No event_key or family (including the two notebook aliases) overlaps `teacher-packets.zip`, `updated_teacher_packets.zip`, either earlier holdout, or batch 1 (`fresh_batch_2026_12.zip`). The notebook now checks batch 1 too.

## Known weaknesses
1. There are 30 multi-claim packets, short of the 40+ target. Combined with batch 1 (6), that is 36 rule-exercising questions.
2. Sources are not archived page captures. `excerpt_sha256` hashes the quoted excerpt only. When a page shows only a date, the time is set to noon UTC. One time is inferred from image filenames (ISM October).
3. Some claims are second-crowd signals, not news: expert award picks, Kalshi Nobel rankings, and S&P flash PMIs used for ISM questions.
4. Some markets accumulate during the window, such as box office and judicial confirmations, so in-window running totals carry part of the answer.
5. One curator, with no second review. Pages were read through a web reader.

## Rebuild
```
python3 -I experiments/teacher_lora/fresh_batch_2/build_batch.py
```
