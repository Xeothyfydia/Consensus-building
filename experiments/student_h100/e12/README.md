# E12 · Probability-only distillation

Freeze this design before the H100 run. Compare a new Qwen3.5-2B LoRA student with the saved **control** arm of E19B, using job 829's full-precision prices and original Codex labels. Neither the 172 replacement targets nor the 27B outputs enter this run.

* Preserve 2,061 ordered training records and 499 validation records after the ten existing training exclusions. Remove the one RATIONALE instruction line from both sets. Retain each PROBABILITY target line verbatim. No validation targets are trained. Test and frozen follow-up stay untouched.
* Reuse train.py, including rank 16, alpha 32, dropout 0.05, learning rate 0.0001, seed 42, BF16, batch 2, accumulation 8 and three epochs (387 steps). Models receive the same examples and update count. Probability-only supervision shortens output sequences and changes the loss-bearing token count. This tests the joint change in supervision and requested response format. It does not establish a mechanism for internal reasoning.
* Reuse validate.py with greedy decoding, thinking off, batch 16 and 512 output tokens. The shared parser accepts a single valid terminal probability field after EOS. Report strict single-line compliance separately. The runner also caches base predictions, which are excluded from the primary comparison.
* Primary gain = control Brier minus probability-only Brier on all 499 checkpoints, using crowd fallback. Positive favors probability-only. Report 95% paired percentile intervals from 10,000 whole-family bootstrap samples, seed 42, and equal-family, political, nonpolitical, excluding Brazil and complete-case results. An interval spanning zero leaves the comparison unresolved. It does not establish equivalence. Single training seed, exploratory validation only.

## Run

With FORECAST_SCRATCH pointing at the previous student scratch root, run bash experiments/student_h100/e12/submit.sh from the checkout root. Preflight checks the stored E19B control data fingerprint, label alignment, model cache and all eight control and crowd Brier pairs against validation_dec15/E19B.json. Only then does it request one GPU for up to four hours. Run the same submit command to resume an interrupted allocation after checking the log. No automatic second job. Training checkpoints under students-e12-v1/probability_only in scratch are saved every 25 steps. Persistent files are in ~/forecast-results/e12-2b-v1 including logs, adapter, manifest.json, validation batches, predictions.json and scores.json. Leave the checkout unchanged while queued or running.

For local CPU checks run python -X utf8 experiments/student_h100/e12/test_cpu.py with Python 3.10+ and NumPy. These checks do not exercise the live GPU or read VM-only forecasts.
