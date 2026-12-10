# Timeline-only political evidence research

This directory contains separate, per-checkpoint evidence and source-screen ledgers for the 1,016 `domain=political`, `evidence_class=timeline_only` rows in `experiments/teacher_cpu_preflight/enriched_training/train.jsonl.gz`. Frozen inputs are not edited.

## Batch 1: 2024 House district returns

Batch 1 adds 71 checkpoints for 12 2026 U.S. House general-election districts: AL-02, AR-03, AZ-01, CO-05, GA-02, GA-11, IA-03, MD-01, MI-07, PA-01, SC-07, and WA-03. North Carolina’s NC-01 and Ohio’s OH-07 (10 checkpoints) are separately recorded as excluded because those states adopted mid-decade 2026 maps; 2024 totals do not provide compatible district baselines for those markets. It uses the official House Office of the Clerk report, *Statistics of the Presidential and Congressional Election of November 5, 2024*, downloaded directly from the House History URL. The PDF says “Published on March 10, 2025”; the conservative publication bound is end of that date in Washington, DC (EDT), or 2025-03-11T03:59:59Z. Its PDF metadata ModDate is March 19, 2025 23:53:10 +08, used as a later availability bound of 2025-03-19T15:53:10Z. Both dates precede all covered quote-observation and as-of timestamps.

Each selected checkpoint’s rendered user timeline was checked against the source district’s candidate totals. No matching 2024 candidate-vote totals were already present in these 71 timelines. Records contain only candidate totals of at least 10,000 votes; small write-in totals are omitted. All facts are explicitly labeled as historical 2024 results under 2024 congressional district boundaries. They are not presented as a like-for-like comparison to 2026 voters or candidates. Jurisdictions with known 2024-to-2026 boundary changes or mid-decade map changes were left out of this batch.

Files:

- `house_evidence_batch1.jsonl`: 71 checkpoint-keyed evidence records suitable for joining into a new training set.
- `house_coverage_batch1.jsonl`: per-checkpoint source, strict-cutoff, district grouping, and rendered-timeline duplicate-screen records for the 71 eligible checkpoints.
- `house_boundary_dispositions_batch1.jsonl`: 10 NC-01 and OH-07 checkpoint rows excluded for 2026 mid-decade map changes.

This is an initial batch, not complete coverage of all 1,016 target IDs. Other House districts and other election families remain for later passes.
