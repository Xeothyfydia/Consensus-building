# Political election remainder evidence and dispositions

Work is based on `cca9a40` and kept outside the canonical training inputs. Evidence must be published before both `crowd_observed_at_utc` and `as_of_utc`; each record is also screened against the rendered timeline for duplication. House district comparisons use official 2024 results only when district boundaries are compatible, and label the 2024 map explicitly.

## Batch 1: political `neither` dispositions

`neither_dispositions_batch1.jsonl` records all 25 train checkpoints that were classified `neither` at `cca9a40`. The checkpoint IDs and strict cutoff timestamps come from `political_train_173/coverage_by_checkpoint.jsonl`. All 25 had no Timeline block in their prompt. No source passed relevance, provenance, and safety review: the 2022 UN General Assembly vote is diplomatic context rather than a measure of control of the named settlements; official Mexico framework pages returned 403 and would not measure the specific contract; the White House Cuba history page has no verified publication date and is not a meaningful indicator for the military action question. Current conflict control, locations, distances, movements, attack routes, and weapons details were excluded. These are completed no-evidence dispositions, not evidence additions.
