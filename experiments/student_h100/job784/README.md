# Job 784 · Codex-trained Qwen3.5-2B validation

[Results](results.csv) transcribed to six decimal places from the VM summary for evaluator 9c22d1d. Job 721 trained the adapter on 2,061 pairs for three epochs (387 steps). Job 722 skipped the separate 27B-taught student because the 27B teacher lost to the crowd. The Codex reference uses the enriched validation forecasts.

On 499 checkpoints the adapter reduced base Brier by 0.043810 (21.37%). Against the crowd the gain was 0.001930 by checkpoint and −0.001040 by equal family. Both crowd intervals include zero. The experiment does not isolate the effect of rationale supervision. Test data remain reserved.

Brier is lower-is-better. Each gain is comparator loss minus student loss. Bounds are paired 95% percentile intervals from 10,000 family bootstrap draws per domain, without multiplicity correction. One invalid base output used the crowd fallback. Both 2B arms used greedy decoding, thinking disabled and a 512-token answer limit.

## Follow-up protocol

Run diagnose.py on the VM first to verify the six tables from raw forecasts, calculate adjustment and leave-one-family-out statistics and rank the largest 27B excess losses. Outputs in paired-2b-validation-v1 are audit.json and validation-records.json. The latter includes final 27B answers for manual review. In the saved Codex series, 243 adjustments helped, 117 hurt and 139 matched the crowd exactly.

Submit sensitivity.sbatch with FORECAST_SCRATCH set. For both 2B arms, replace the dated hard-number data with a missing-data marker in 462 prompts while holding instructions and timeline fixed. Gain is ablated Brier minus original Brier with original crowd fallback. Separately perturb both displayed quotes by ±5 points (bounded to [0,1]) for all 499. Response is the forecast difference divided by actual displayed quote difference on parsed pairs. One means one-for-one response on average. Neither test alone proves reasoning. Report paired family bootstrap intervals. Keep generated files separate from job 784. Reserve test evaluation until the validation protocol is frozen.
