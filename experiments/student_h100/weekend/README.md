# Weekend report experiments

## Validation only

Run OPENBLAS_NUM_THREADS=1 python -B experiments/student_h100/weekend/validation.py from the repository root. The compact E09X and E09Z analyses use archived E09M forecasts, family resampling with 10,000 draws and seed 42. Positive gains mean lower Brier loss. These are exploratory analyses of reused validation data.

* E09X compares the benefit of including numbers against removing them. Equal-family gain was +0.014874 for new measurements (90 checkpoints, 9 families) and −0.006100 for repeats (221 checkpoints, 27 families). The difference was +0.020974 [0.006473, 0.040658]. Thirteen other changes were excluded. Only six families had both types. Restricting to those families gave +0.021101 [0.003651, 0.047023]. The comparison cannot establish causality or the frequency of wrong adjustments.
* E09Z compares simple baselines on 324 checkpoints in 30 families. Family Brier was 0.129000 for the previous quote, 0.118011 for training-only logistic calibration, 0.115469 for 10% shrinkage toward half, 0.109709 for the current crowd, 0.112999 for always including evidence, 0.107846 for P and 0.107730 for R. The R gain against the crowd was +0.001979 [0.000477, 0.003896]. The margin against P was only 0.000116. The interval against always including evidence includes zero. No multiplicity correction, covariate adjustment or further model fitting.

## Locked E17

See PROTOCOL.md from research/test-verification-v2, with inputs prepared by blind.py and the lock from a6a9b23. The runner consumes the precomputed messages and verifies each row. Fetch research/test-verification-v2 at 6e64d74 before submission for the second pinned outcome blob. Keep the worktree and original repository available until completion. The original adapter is primary. No candidate additions, tuning or pooling of cohorts.

Run python -B experiments/student_h100/weekend/test_cpu.py for synthetic checks, then bash experiments/student_h100/weekend/submit.sh on the H100 VM with FORECAST_SCRATCH set. E17 depends on successful job 931 and runs independently of validation job 946. It saves batches in ~/forecast-results/e17-weekend-v1. Rerunning submit.sh skips active or completed jobs and reuses existing batches if interrupted with an identical manifest. Investigate failures before resubmitting. Preserve the directory. Never delete the freeze or regenerate predictions after scoring.

The archive e17.zip includes exact messages, protocol, predictions, manifest, hashes and scores. Report primary.family.gain95.old_R_vs_crowd first, then secondary results including failures and overlap. All gains use reference loss minus model loss. A confidence interval containing zero is inconclusive. The exposure screen cannot exclude pretraining leakage.
