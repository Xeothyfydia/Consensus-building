# E13 · Family-balanced 2B rationale distillation

Use the saved E19B precision control, its unchanged Codex targets and its 499 validation prompts. Within the 2,061 strict training rows across 184 families allocate 2,061 slots by largest remainder, breaking ties with seed 42. Draw without replacement within each family until exhausted, then reshuffle for another pass. Freeze each resulting list across all three epochs, shuffled by Trainer. Keep LoRA settings, seed, 387 steps and decoding fixed. The total tokens and number of distinct examples can differ.

* Primary equal-family allocation uses 11 or 12 slots per family, 1,047 distinct checkpoints and up to four repetitions per epoch.
* Secondary square-root allocation gives a family weight proportional to the square root of its size. This retains 1,244 distinct checkpoints with up to three repetitions per epoch.

Primary endpoint is validation equal-family Brier gain over the precision control with crowd fallback. Report checkpoint weighting, complete cases, gains over crowd, both domains and exclusion of Brazil as sensitivity checks. Positive favors the new model. Paired whole-family bootstrap with 10,000 draws and seed 42. One training seed cannot isolate optimization variability. Reduced diversity and oversampling are part of these interventions. Do not use test labels.

From a dedicated worktree with FORECAST_SCRATCH set run bash experiments/student_h100/e13/submit.sh. Wait for job 878 to terminate regardless of its outcome because E13 depends on the earlier E19B control. The array runs one task at a time, each limited to one GPU and four hours. Logs, adapters, sample IDs and scores are in ~/forecast-results/e13-2b-v1. Resume unfinished arms by rerunning submit.sh after the array exits. Trainer checks for complete checkpoints in scratch every restart, saved every 25 steps. No automatic requeue.
