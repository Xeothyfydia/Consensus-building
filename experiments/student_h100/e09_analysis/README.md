# E09I follow-up analyses on the original 2B student

Run `OPENBLAS_NUM_THREADS=1 python experiments/student_h100/e09_analysis/analyze.py` from the repository root with NumPy. The script verifies the E09I ZIP at 0513c17, prompt and model metadata, 1,075 parsed answers and six score tables before rebuilding the outputs. All 324 validation checkpoints have a previous observation and a matched unrelated background. A shows current evidence once. B adds actual prior evidence, C adds unrelated background and D duplicates current evidence. B and D share outputs on 221 repeated cases where their inputs coincide.

Positive gain means a reduction in Brier loss relative to the comparator. Checkpoint averages count every row equally. Family averages first average within each family. Intervals in the JSON files are [estimate, lower, upper] using 10,000 paired family bootstrap draws, seed 42, percentile 95% intervals. These exploratory comparisons reuse validation data, with no multiplicity correction or held-out confirmation.

## E09S – frequency and cost

E09S.csv separates changes from the crowd by direction, distance from 50%, size in percentage points and domain. Among 221 checkpoints with repeated evidence, A stayed 67 times. Its 77 helpful adjustments averaged 1.98 points and saved 0.01356 Brier each. Its 77 harmful adjustments averaged 3.13 points and cost 0.02263 each. B stayed 105 times, helped 70 and hurt 46. Repetition across dates and seeing two copies in one prompt are distinct conditions.

## E09P – retrospective decision rules

E09P.json uses A on 103 changed cases and the crowd otherwise. Across 30 families the gain over the crowd was +0.001863 [0.000363, 0.003797] by family and +0.002386 [0.000696, 0.003439] by checkpoint. Excluding Brazil the corresponding gains were +0.001786 and +0.001501. Neither weighting clearly distinguishes the rule from always choosing A or always choosing B. The narrower new_gate uses A only for the 90 new measurements. These rules rely on existing evidence tags and leave first checkpoints outside scope. Only changed cases contribute nonzero gain against the crowd, so this reuses the same signal as the changed subgroup.

## E09I-B – family sensitivity

E09IB.csv gives within-family gains and estimates leaving each family out. A and B compare with the crowd, history_gain compares B with A and relevance compares B with C. categories.csv groups by domain and GDP family name. On changed evidence A beat the crowd in 11 families, tied in one and lost in one. On repeated evidence it won 11, tied two and lost 14. Its average gain retained each subgroup's sign under every single-family omission for both weightings.

## E09Q – changed minus repeated

E09Q.json uses common draws across subgroups, including separate checks for ten shared families and nine excluding Brazil. A's gain over the crowd was 0.010668 higher by checkpoint and 0.019892 higher by family on changed cases. The checkpoint difference in harmful fraction among moves was −2.33 percentage points [−37.34, +7.48]. Equal family weighting gave −29.14 points [−50.50, −6.21]. Conditional rates omit families with no qualifying moves in the subgroup and draws with undefined denominators. Different case composition and sparse families limit inference. Evidence changes were observed, not randomized.
