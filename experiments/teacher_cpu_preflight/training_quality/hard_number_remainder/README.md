# Remainder hard-number research

This isolated branch starts at `d59b0c9`. Scope is the 568 training checkpoints with no integrated `hard_numbers` class at that commit. Frozen inputs and training outputs are never edited.

## Coverage reconciliation batch 0

`coverage_reconcile_batch0.jsonl` has one record per target checkpoint. At the start of this pass the target set contained 540 `timeline_only`, 25 `neither`, and 3 `dated_fallback` rows: 474 political and 94 nonpolitical. Cross-checking prior checkpoint-specific research found 111 raw hard-number records not integrated in the frozen preflight, 208 prior dispositions without integrated hard-number evidence, and 249 checkpoints with no prior research record (all political election questions).

Each record points to prior artifact paths and statuses, includes the canonical crowd timestamp when present, or the matching audited timestamp record when the checkpoint was appended after the canonical snapshot. The latter covers 94 checkpoints; all 568 timestamp records agree across their available sources. Prior facts/dispositions are candidates for re-review, not treated as integrated evidence. Strict inclusion still requires publication and availability before both crowd quote and checkpoint, plus relevance and prompt novelty.
