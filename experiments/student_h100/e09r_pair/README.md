# E09R paired H100 validation

Run bash experiments/student_h100/e09r_pair/submit.sh from a separate checkout with FORECAST_SCRATCH set to the existing H100 scratch directory. No training. If the job 931 adapter is still being trained the launcher queues after its successful completion. The Python runner checks its training manifest and both adapter file hashes. Logs, scores.json and e09r-paired.zip go under ~/forecast-results/e09r-paired-v1.

All 324 E09M cases are paired on the same H100 using the original E09I A prompt and E09M removal prompt for both adapters, 512 generated tokens, greedy, thinking disabled. This is a common prompt transfer check. The fresh adapter was trained on differently worded prompts. The runner retains exact quotes and uses the same batch boundaries. A failed parse falls back to crowd and parse counts are reported. P uses crowd on repeated packets. R uses the removed prediction there. Both use full on changed packets.

Primary contrast fresh_R_vs_old_R on equal family Brier. Secondary contrasts include each R against crowd and P, plus checkpoint weighting and excluding Brazil. Positive gain favors the first named policy. Intervals resample whole families with replacement 10,000 times, seed 42. Multiple validation comparisons are exploratory. This study never reads held-out test cases.

CPU smoke test with python experiments/student_h100/e09r_pair/run.py check replays archived A40 predictions as identical controls. This checks scoring only.
