# Remainder hard-number research

This isolated branch starts at `d59b0c9`. Scope is the 568 training checkpoints with no integrated `hard_numbers` class at that commit. Frozen inputs and training outputs are never edited.

## Coverage reconciliation batch 0

`coverage_reconcile_batch0.jsonl` has one record per target checkpoint. At the start of this pass the target set contained 540 `timeline_only`, 25 `neither`, and 3 `dated_fallback` rows: 474 political and 94 nonpolitical. Cross-checking prior checkpoint-specific research found 111 raw hard-number records not integrated in the frozen preflight, 208 prior dispositions without integrated hard-number evidence, and 249 checkpoints with no prior research record (all political election questions).

Each record points to prior artifact paths and statuses, includes the canonical crowd timestamp when present, or the matching audited timestamp record when the checkpoint was appended after the canonical snapshot. The latter covers 94 checkpoints; all 568 timestamp records agree across their available sources. Prior facts/dispositions are candidates for re-review, not treated as integrated evidence. Strict inclusion still requires publication and availability before both crowd quote and checkpoint, plus relevance and prompt novelty.

## Batch 1: unsearched statewide-election baselines

`unsearched_state_baselines_batch1.jsonl` adds official 2024 presidential-elector party vote totals for 24 previously unsearched U.S. state-election events, replicated only to their eligible timeline-only checkpoints (116 records). The source is the U.S. House Clerk's 2024 election report; the prompt text was screened for the exact R/D/total/margin counts and none was already present. Every source publication/availability timestamp precedes both cutoffs. These figures are labeled as historical statewide partisan context, not candidate polling or primary support. `coverage_state_baselines_batch1.jsonl` provides one disposition per added checkpoint and marks each event as zero-integrated-HN at the `d59b0c9` baseline.
