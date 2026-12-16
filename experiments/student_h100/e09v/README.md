# E09V · Does displaying publication age make the student more conservative?

Run OPENBLAS_NUM_THREADS=1 python -B analyze.py with Python 3.11+ and NumPy from this directory. Uses the pinned E09U archive from bcba464 and E09I A for the secondary original prompt comparison. The script checks the archive, prompt digest, adapter, IDs and parses and reproduces five E09U groups including their Brier intervals. Validation only. All 324 pairs parsed. No inference.

## Displaying age

Neutral and age both retain source dates. The neutral label says unspecified. Age supplies elapsed days. Adjustment size is the absolute difference from the crowd in percentage points. Positive gain means a lower Brier score. The 95% intervals resample families together across arms, 10,000 draws with seed 42.

| Group | Families | Age minus neutral adjustment size, equal family (95% interval) | Age Brier gain over neutral, equal family |
|---|---:|---:|---:|
| All | 30 | +0.322 [0.117, 0.559] | +0.000522 |
| Repeated | 27 | +0.473 [0.233, 0.746] | +0.001610 |
| Changed | 13 | −0.415 [−1.698, 0.636] | −0.008138 |

Across checkpoints the mean absolute move rose from 1.450 to 1.839 points. On repeats it rose from 1.109 to 1.659. Of 118 helpful neutral adjustments, 20 became harmful and 12 returned to crowd. Of 99 harmful ones, 19 became helpful. Compared with archived full, 26 of 122 helpful moves became harmful. A reversal crosses the crowd quote. A helpful move reduces realized squared error, which does not establish that its reasoning was correct.

## Evidence age

For multiple items use the newest publication. Days are elapsed whole days before the earlier quote or checkpoint. Band rows in results.json use lower bounds. Help, hurt and stay are relative to crowd in the age arm.

| Days | N | Neutral absolute pp | Age absolute pp | Help | Hurt | Stay |
|---|---:|---:|---:|---:|---:|---:|
| 0–6 | 45 | 2.558 | 2.780 | 17 | 23 | 5 |
| 7–29 | 94 | 1.843 | 2.056 | 36 | 41 | 17 |
| 30–89 | 74 | 1.152 | 1.743 | 22 | 30 | 22 |
| 90–364 | 68 | 1.175 | 1.815 | 29 | 23 | 16 |
| 365+ | 43 | 0.381 | 0.581 | 21 | 5 | 17 |

Regress each outcome on an intercept, log2(1 + days) and a new-measure indicator. Compare 90 new measurements with 221 repeated packets, excluding 13 revisions, rotations or same-value cases. Each family receives unit total weight. Per doubling of 1 + days the age arm moved 0.250 points less [−0.509, −0.044]. Neutral also moved less. The paired slope difference was −0.080 [−0.204, 0.038]. Older packets differ in subject and relevance. Age itself was not randomized.

The age-adjusted new-measure coefficient for gain versus crowd was +0.01962 [0.00313, 0.04188] in neutral, +0.01112 [−0.00056, 0.02347] in age and +0.00338 [−0.02839, 0.03155] in full. The paired difference includes zero. Only six families have both types. With family fixed effects even neutral includes zero. Results include checkpoint weighting, dropping Brazil, oldest age and within-family checks. Rank-deficient bootstrap draws are omitted and counted via valid_draws. Exploratory comparisons share validation data and have no multiplicity adjustment.

## Rationale screen

The post hoc English phrase screen in analyze.py located two age and three neutral rationales with possible discounting language. The five matches are in screen.csv. Age case 55 gave a May survey limited weight and moved closer to crowd. Case 218 retained the quote in both arms. Neither quantifies days elapsed. No numeric elapsed-day phrase matched the narrow screen. Paraphrases may be missed and text cannot establish internal reasoning. The index is zero-based in cases.csv.
