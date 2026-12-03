# Fresh batch 3 (frozen claim-count test, third batch)

`fresh_batch_3.zip` is the third batch of questions from event families never used before. It is for `DIAGNOSTIC = "frozen_coverage_test"` in `notebooks/evaluate_schema_constrained_forecasts.ipynb`, and it is also the held-out test for any LoRA retrained on `news_training.zip`, since batch 2 has now been used for that.

## Contents
- 48 questions from 48 families. 8 have two in-window claims, 12 have one claim and 28 have none.
- 11 of the 59 screened candidates were dropped. The reasons are listed in `manifest.json` under `excluded`.
  - **Deciding event inside the window (6):** the CNBC rankings, the camizestrant approval, the Future and Miley Cyrus albums, the MrBeast wedding and the snow crab TAC.
  - **Possible deciding release inside the window, dropped to be safe (3):** the July business-applications release, the June 14 protests and the H5N1 case count.
  - **Family overlap (2):** credit-card delinquency shares the NY Fed Q3 household-credit release with a used question. Comey's case belongs with the used "political opponent charged" family.
- Every question without claims has a short reason in `manifest.json` under `no_claim_reasons`.
- Two screen family labels named the wrong artist. They were corrected in `build_batch.py`: row 37 is Ariana Grande, not Taylor Swift, and row 48 is Macklemore, not Charli XCX.

## Timing rule (same as batches 1 and 2)
- The crowd snapshot is the forecast cutoff minus 21 days. Crowd prices come from the screen (`candidates.jsonl`).
- Claims come only from pages published after the snapshot and before the cutoff. `build_batch.py` asserts this for every source.

## Outcome blindness
- Claims were written to `curation/claim_notes.jsonl` before outcomes were opened. There is one row per candidate, indexed by its row in `candidates.jsonl`.
- `build_batch.py` is the only step that reads `outcomes_DO_NOT_PROMPT.jsonl`, and it never prints outcomes.
- Search-result titles sometimes showed post-cutoff headlines, so selection is not fully blind.
- Where a release could settle a question, such as FRED or ADF&G pages, the fetch reported only dates, never values.

## Overlap
No event_key or family overlaps any of these:
- `teacher-packets.zip` and `updated_teacher_packets.zip`
- both earlier holdouts
- batch 1 and batch 2
- the LoRA training rows in `news_training.zip`

The check also covers the notebook aliases plus the two new ones above. The notebook now loads batch 2 for its own overlap check.

## Known weaknesses
1. **Low power for the multi-claim comparison.** Only 8 packets have two or more claims, against 30 in batch 2. The screen found only 59 candidates, and most markets had no in-window coverage. On its own, this batch cannot confirm or rule out a coverage effect of the size seen in batch 2. Pool it with batches 1 and 2 for that.
2. **Sources are not archived page captures.** `excerpt_sha256` hashes the quoted excerpt only. When a page shows only a date, the time is set to noon UTC. Two earnings previews showed a time with no time zone, and noon UTC was used for both.
3. **Some claims are previews or forecasts, not news:** earnings previews, and the Adobe and Salesforce holiday forecasts.
4. **One La Casa de los Famosos source gives the final as June 8, before the June 10 cutoff.** A later source gives June 11. The question is kept with both claims.
5. **One curator, with no second review.** Pages were read through a web reader.

## Rebuild
```
python3 -I experiments/teacher_lora/fresh_batch_3/build_batch.py
```
