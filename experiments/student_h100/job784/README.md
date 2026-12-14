# Job 784 · Codex-trained Qwen3.5-2B validation

[Results](results.csv) transcribed to six decimal places from the VM summary for evaluator 9c22d1d. Job 721 trained the adapter on 2,061 pairs for three epochs (387 steps). Job 722 skipped the separate 27B-taught student because the 27B teacher lost to the crowd. The Codex reference uses the enriched validation forecasts.

On 499 checkpoints the adapter reduced base Brier by 0.043810 (21.37%). Against the crowd the gain was 0.001930 by checkpoint and −0.001040 by equal family. Both crowd intervals include zero. The experiment does not isolate the effect of rationale supervision. Test data remain reserved.

Brier is lower-is-better. Each gain is comparator loss minus student loss. Bounds are paired 95% percentile intervals from 10,000 family bootstrap draws per domain, without multiplicity correction. One invalid base output used the crowd fallback. Both 2B arms used greedy decoding, thinking disabled and a 512-token answer limit.

## Follow-up protocol

Run diagnose.py on the VM first to verify the six tables from raw forecasts, calculate adjustment and leave-one-family-out statistics and rank the largest 27B excess losses. Outputs in paired-2b-validation-v1 are audit.json and validation-records.json. The latter includes final 27B answers for manual review. In the saved Codex series, 243 adjustments helped, 117 hurt and 139 matched the crowd exactly.

Submit sensitivity.sbatch with FORECAST_SCRATCH set. For both 2B arms, replace the dated hard-number data with a missing-data marker in 462 prompts while holding instructions and timeline fixed. Gain is ablated Brier minus original Brier with original crowd fallback. Separately perturb both displayed quotes by ±5 points (bounded to [0,1]) for all 499. Response is the forecast difference divided by actual displayed quote difference on parsed pairs. One means one-for-one response on average. Neither test alone proves reasoning. Report paired family bootstrap intervals. Keep generated files separate from job 784. Reserve test evaluation until the validation protocol is frozen.

## Completed CPU diagnostics

Job 784's VM audit matched all 499 IDs and six score tables. These files transcribe the reported VM summaries. The underlying generations remain on the VM.

- [Adjustment behaviour](behavior.csv) uses absolute percentage-point movement across all rows, including unchanged forecasts. The single invalid base answer used crowd fallback.
- [Adjustment rules](adjustments.csv) gives 40 rows at six decimal places. Cap K clips the signed difference from the crowd to ±K percentage points. Blend K retains K percent of the difference. Gains equal crowd Brier minus candidate Brier. These are retrospective sensitivity checks.
- [Family results](families.csv) gives within-family gains at five decimals and the ten reported student leave-one-out checkpoint gains at six decimals. Blank means unreported. The 27B blend retains 25% of the adjustment. The student's overall gain of +0.001930 becomes −0.002130 without the 165 Brazilian election checkpoints. Keep them in the primary analysis.

See [job 785](../job785/) for the evidence and price perturbations.
