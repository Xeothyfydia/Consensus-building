# E19B • Refresh stale Codex targets

## Design

The original student learned from 2,061 examples. E19B retains the same evidence, ordering, ten exclusions, model revision, adapter configuration, seed and training schedule. Between the matched arms only the 172 assistant targets flagged by the [E19 screen](../cpu/E19.md) change. An independent GPT-6.3 Astra worker at medium reasoning effort received the original system and enriched user messages and IDs, sorted by checkpoint timestamp. It was instructed to use only each packet, address dated evidence and the precise Yes condition, explain the direction and size of a move or justify a hold, and keep rationales within 80 words. It received no previous targets or outcomes. Cases shared context in chronological batches, so this is retrospective and cannot rule out model knowledge of past events.

The worker's final decisions are in replacements.jsonl. Both arms use the full stored crowd probability everywhere it appears in a prompt, including the introductory quote and final instruction. precision.py preserves the original three-decimal string when exact and adds the fourth digit wherever needed. The original files remain frozen. This corrects 256 training and 111 validation prompts. Both mentions on all 2,560 rows were compared with canonical checkpoint prices using decimal equality. The worker reconsidered all 18 affected replacement cases with full precision in the same context after the first pass. No fourth digit was inferred from a rounded quote.

Astra held 169 prices. New Glenn moved from 35.5% to 33%, the Glencore/Rio Tinto announcement from 14.55% to 12.05%, and the Olivia Rodrigo album release from 52% to 69%. This tests the joint effect of revised language and any genuine reforecasts. Differences in teacher style and version are potential confounders.

## Integrity

The quote times in dates.csv were extracted from the 172 matching training IDs in training_data/multi_checkpoint_v1/full/checkpoints.jsonl at c71f2357ad7a64c907a6acd42aecec8f83bb66ed. The builder checks the stored availability timestamp for each added bullet against both the quote and checkpoint. This is a metadata check, not an independent re-verification of all publisher documents. Run `python dataset.py` to reproduce verified.json and `python test_cpu.py` with the c426dc2 archive present to check scoring on identical adapters' saved forecasts.

## Run and decision

From a dedicated checkout with FORECAST_SCRATCH set, run `bash experiments/student_h100/e19b/submit.sh`. Preflight verifies the baseline against the VM's 27B records, the SHA256 fingerprints and validation inputs before Slurm submission. Two serial Slurm tasks each train from the pinned 2B and validate in a separate process. Task 1 uses all original targets, task 2 uses the 172 replacements. Each task requests one GPU for up to three hours. The second task to finish calculates the paired report. Intermediate checkpoints stay under students-e19b-precision-v1 in scratch. The adapter, manifest, logs, answers and scores are under ~/forecast-results/e19b-2b-v1. Resubmit in the same checkout to resume after timeout.

The primary comparison is full-precision control student Brier minus E19B Brier on 499 validation checkpoints with job 784 crowd fallback. Also report equal-family weighting, gains over crowd, parse counts, complete cases, political and nonpolitical subgroups, and sensitivity excluding Brazil elections. Each gain95 array contains the estimate and paired 95% family-bootstrap limits (10,000 draws, seed 42). Positive favors E19B. Evaluation is exploratory. Do not infer better reasoning from Brier alone. Review explanations separately before replacing the original adapter. No test rows enter this experiment.
