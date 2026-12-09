# Political train 173 evidence research

This directory records independently sourced facts for the 173 rows selected from the frozen `inputs.jsonl.gz` by `split=train`, `domain=political`, and `evidence_class=neither`. Frozen inputs are not edited.

## Files

- `evidence_by_event.jsonl`: evidence grouped by exact event key; each item lists all checkpoint IDs it can serve.
- `coverage_by_checkpoint.jsonl`: one record for each of the 173 target IDs, including source query/disposition status and both cutoff timestamps.
- `fallback_facts_by_event.jsonl`: separate event-specific qualitative fallback facts; empty in batch 1.

## Cutoff policy

A fact is admitted only when its original source publication precedes both the canonical `crowd_observed_at_utc` and `as_of_utc` in `/workspace/work/expansion/training_data/multi_checkpoint_v1/full/checkpoints.jsonl` at `c71f235`. The CPU preflight gzip omits quote-observation timestamps, so they are joined from that canonical checkpoint file. Date-only publication dates are treated conservatively as the end of the publisher's local day in UTC. No forecasts are included. For active military or security questions, no operational locations, distances, routes, weapons, or deployment details are collected.

## Batch 1

The first source is the U.S. House Office of the Clerk's *Statistics of the Presidential and Congressional Election of November 5, 2024*, which includes official-source candidate returns by congressional district and states “Published on March 10, 2025.” The report PDF was accessed directly at the official House History site and inspected. The source publication bound is 2025-03-11T03:59:59Z (end of March 10 in Washington, DC, EDT). It predates both canonical timestamps for all 74 covered checkpoints.

Batch 1 records 2024 U.S. House vote totals for House-district event groups. It covers 74 checkpoints grouped under 42 exact event keys (39 distinct district facts, because some markets independently ask about the same district). The remaining 99 checkpoint IDs stay pending for later source passes. The results are historical official counts, not forecasts.

## Batch 2

Batch 2 adds four event-group baselines covering 15 checkpoints: the Carter Center's 2024 Venezuela election-result analysis (published February 17, 2025), the prior 2021 Cyprus House seat result (official IPU Parline table, using a previously audited September 18, 2024 archive snapshot), the DOJ's October 21, 2022 Bannon sentencing release, and the House Historian's 2024 Senate composition table (published March 10, 2025; upper-bound timestamp conservatively set to end of that date in Washington, DC). The Carter Center item is strictly electoral context and records no military activity. The IPU archive endpoint currently returns HTTP 503, so that access limitation is preserved in its verification note; the source was already independently audited in an earlier pass. All publication timestamps precede both canonical timestamps for each covered checkpoint. Coverage after batch 2: 89 hard-number checkpoints and 84 pending.

## Batch 3

Batch 3 adds 19 distinct checkpoint records. It includes official 2024 statewide presidential-elector totals from the House Clerk report as prior party baselines for Iowa, Georgia, Maine, Rhode Island, Texas, Maryland, and California races (these are state-level context, not the named candidates' own votes). It also adds prior 2021 party-seat/vote-share tables for Tyumen Oblast (five checkpoints) and Leningrad Oblast (three later checkpoints only). The Leningrad article revision was published August 13, 2026, after the August 2 and August 13 quote times; those earlier checkpoints remain pending and were excluded. The Russian regional tables use immutable, timestamp-checked Wikipedia revisions as secondary historical sources, with the underlying articles citing regional election/legislature sources; no operational conflict information is included.

This batch also adds three supplemental FEC records to already-covered candidacy groups: Josh Turek's Q3 2025 report, Connor Burbridge's 2025 year-end report, and Derek Dooley's Form 2 candidate statement. The FEC PDFs were directly inspected and their publication timestamps precede both applicable cutoffs. After batch 3, 108 checkpoints have hard-number evidence and 65 remain pending. A full-record audit confirms strict precedence to both canonical timestamps for every evidence item.
