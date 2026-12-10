# Political election remainder evidence and dispositions

Work is based on `cca9a40` and kept outside the canonical training inputs. Evidence must be published before both `crowd_observed_at_utc` and `as_of_utc`; each record is also screened against the rendered timeline for duplication. House district comparisons use official 2024 results only when district boundaries are compatible, and label the 2024 map explicitly.

## Batch 1: political `neither` dispositions

`neither_dispositions_batch1.jsonl` records all 25 train checkpoints that were classified `neither` at `cca9a40`. The checkpoint IDs and strict cutoff timestamps come from `political_train_173/coverage_by_checkpoint.jsonl`. All 25 had no Timeline block in their prompt. No source passed relevance, provenance, and safety review: the 2022 UN General Assembly vote is diplomatic context rather than a measure of control of the named settlements; official Mexico framework pages returned 403 and would not measure the specific contract; the White House Cuba history page has no verified publication date and is not a meaningful indicator for the military action question. Current conflict control, locations, distances, movements, attack routes, and weapons details were excluded. These are completed no-evidence dispositions, not evidence additions.

## Batch 2: 2024 House returns for map-compatible review

`house_2024_results_batch1.jsonl` contains 130 per-checkpoint records for direct 2026 district race questions, across 32 district/event groups. It uses the official House Clerk 2024 election report. Candidate totals of 10,000 or more are listed. Each item records the source publication day, a conservative PDF availability upper bound from its ModDate, the 2024 observation date, both checkpoint cutoffs, and the rendered timeline ID list. Prompt text was checked for exact duplication of each cited vote total. The text labels these only as historical 2024 returns under 2024 district boundaries.

`house_boundary_dispositions_batch1.jsonl` records all 135 direct House checkpoints from 29 other district groups withheld from integration. NC and OH rows remain held for map-compatibility review as previously requested. The remaining jurisdictions are withheld pending independent verification of 2024/2026 district correspondence. These are not represented as confirmed map changes.

## Batch 3: previously inspected event-specific election records

`reused_event_evidence_batch1.jsonl` rechecks dated official records from the earlier 173-row political research audit against the exact election-market checkpoint. It adds 52 sourced hard-number facts across 40 checkpoint rows and 11 events, including federal campaign filing/receipt reports, state presidential vote baselines, and historical district results for candidate-nomination events. Each source record is carried only when its publication and availability timestamps precede both the current crowd quote and checkpoint; source quantities were screened against the current rendered prompt. `reused_event_coverage_batch1.jsonl` records 14 additional matched-event rows where the old source was either post-cutoff or already duplicated; those facts are not added again.
