# Qwen3.5-4B weekend replication

From the repository root with FORECAST_SCRATCH set to the existing H100 scratch directory, run bash experiments/student_h100/qwen4/submit.sh. The E18 model revision must already be cached. Run the same command after jobs end to resume. Keep the checkout until completion.

Q0 is unmodified. Q1 and Q2 use original targets. Q3 and Q4 use revised targets. Q2 and Q4 append supervised feedback only after teacher adjustments. This repeats E18 training with the common full-precision input format for all four adapters. See ../gemma/README.md for the matching cohorts, target provenance and scoring rules. Uses Qwen's native non-thinking chat template, E18 training settings and train.py feedback encoding. All 797 generations per model are scored with and without the adaptive maximum. Test comparisons are exploratory.

One array runs at most one Qwen task at once. Each task gets up to four hours. A single four-hour recovery job runs only on array failure and skips completed ZIPs. Cancellation of recovery after successful training is expected. Results, logs, intermediate checkpoints and adapters are under $FORECAST_SCRATCH/qwen-four-v1. The combined qwen-four.zip excludes weights.
