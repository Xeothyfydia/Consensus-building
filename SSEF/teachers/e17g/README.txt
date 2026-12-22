E17G   /   Codex without the displayed market price
149 primary test checkpoints, 34 families, 12 fresh Codex contexts. E17F revised uses the same cases, evidence, grouping and order with the price shown. No outcomes were joined until the E17G forecasts were frozen.
Gain = E17G hidden Brier minus comparator Brier. Positive values favour the comparator. Family wins mean a lower comparator score than hidden Codex for that family. Scores are losses, so lower is better.
Family weights each event family equally. Checkpoint weights each checkpoint equally. Paired percentile intervals resample 34 whole families 10,000 times with seed 42, without multiplicity correction.
The main contrast is E17F revised versus E17G. Other comparisons are exploratory. The earlier test results were known before the study. No new holdout was created.
Contexts were separated by instructions and fresh chat history, with shared filesystem access. Historical knowledge, indirect signals, run timing and unverified model versions limit causal interpretation.
G = Gemma 3 4B. Q = Qwen3.5-4B. 0 = untuned, 1 = original teacher, 2 = original with feedback, 3 = revised teacher, 4 = revised with feedback. These models used conservative instructions.
Full retains all hard numbers. Removed omits them. P holds on repeats. R or E09R removes repeats. Cap clips shifts to ±0.20c(1−c), where c is the market probability.
H100 old and fresh = original and revised Qwen3.5-2B students. feedback = original teacher with outcome supervision. E17C = retrained revised student. Missing benchmark predictions use the crowd.
E17B B = revised student with conservative prompt. C and D = original and revised students with neutral prompt. E18 denotes the separate Qwen 4B experiment. Rows can share forecasts and are not independent.
To reproduce from the archive, run python freeze.py then python score.py with numpy, pandas and xlsxwriter installed. The included references.csv contains benchmarks and labels. prepare.py and join.py document the original workspace inputs.
