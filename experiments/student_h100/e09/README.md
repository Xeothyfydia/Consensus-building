# E09 · Prompt pilot on one A40

Use a checkout of codex/a40-contract-check at ~/Consensus-a40-e09. Open notebooks/e09_a40.ipynb in a fresh Political 9B (A40) kernel. Run setup, then the two-checkpoint smoke cell. Check all 12 probabilities before running the continuation and report cells. On restart rerun setup and smoke, then continue. Keep the same checkout, environment and ~/forecast-results/a40-e09-v1 directory. The manifest guards against mixing configurations. Download e09.zip from that directory after scoring.

The frozen base and student each receive the same 456 E22 validation packets in three arms. The control reproduces E22 full inputs with all stored crowd digits. Quantity distinguishes measurements from resolution probability. Freshness combines timing and contrary evidence, so its effect cannot separate the two. Each variant adds one paragraph before the output instructions. All 2,736 forecasts including the pilot are generated within E09. No historical predictions enter scoring.

The primary exploratory comparisons are student quantity and freshness against student control, with equal checkpoint weights. Scores use the intersection of all six parsed predictions. Positive gain means comparator Brier minus arm Brier. Each gain95 entry gives the estimate and 2.5th and 97.5th percentiles across 10,000 paired family bootstrap draws (seed 42). Also inspect each model against the crowd, equal-family weighting, each domain, exclusion of Brazilian elections and the 95 checkpoints that are earliest for their event across validation. Intervals are descriptive without multiplicity adjustment.

Run python test_e09.py from experiments/student_h100 to check prompts and synthetic scoring and export on CPU.
