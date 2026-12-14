# E28 • Quality of written forecast rationales

The Codex-distilled 2B earned higher ratings than its original Qwen3.5-2B base on 338 checkpoints, tied on 36 and scored lower on 125. Its largest gain was in factual grounding. Justifying a numerical adjustment remains a weakness.

## Paired validation results

Scores are percentages of applicable rubric points, higher is better. Intervals are paired 95% family bootstrap intervals for the change in percentage points.

| Sample | Pairs | Families | Base | Student | Change [95% interval] |
|---|---:|---:|---:|---:|---:|
| All | 499 | 33 | 45.02 | 63.92 | +18.90 [15.62, 25.13] |
| Equal family weights | 499 | 33 | 45.77 | 67.80 | +22.03 [15.13, 28.74] |
| Political | 323 | 10 | 45.00 | 62.73 | +17.72 [14.90, 29.78] |
| Nonpolitical | 176 | 24 | 45.04 | 66.10 | +21.06 [13.66, 28.44] |
| Same parsed probability | 154 | 27 | 51.87 | 74.56 | +22.69 [18.09, 34.92] |
| Excluding pilot | 487 | 33 | 45.55 | 63.87 | +18.32 [15.07, 24.23] |
| Excluding Brazil elections and US–Iran–Israel | 220 | 31 | 44.51 | 66.58 | +22.06 [15.90, 28.19] |

One family spans both domains. The student won 26 families, tied one and lost six. The two largest families cannot by themselves explain the difference. Within the identical-probability subset the student won 108, tied 14 and lost 32. In R001 both gave 40%. The student cited the lack of recent evidence, while the base overstated the time available and claimed there were no announcements outside the packet. Identical forecasts can conceal meaningful differences in explanations.

| Criterion (0–2) | N | Base | Student | Change [95% interval] |
|---|---:|---:|---:|---:|
| Grounding | 499 | 1.096 | 1.792 | +0.695 [0.612, 0.812] |
| Numbers | 421 | 0.705 | 1.102 | +0.397 [0.265, 0.562] |
| Contract | 499 | 0.822 | 1.337 | +0.515 [0.369, 0.701] |
| Logic | 499 | 0.737 | 1.349 | +0.611 [0.519, 0.848] |
| Adjustment justification | 499 | 0.729 | 0.782 | +0.052 [−0.105, 0.249] |
| Explanation and probability consistency | 499 | 1.637 | 1.451 | −0.186 [−0.298, 0.006] |
| Uncertainty | 499 | 0.527 | 1.088 | +0.561 [0.480, 0.663] |

## Discussion

The student often identified evidence correctly but struggled to turn it into a defensible adjustment. In R009 it wrote that a rate change was slightly more likely while increasing the probability of no change from 67% to 68%. Neither the small gain in justification nor the apparent decline in consistency is conclusive. The student moved off the crowd 347 times versus 183 parsed base moves. Consistency on moves averaged 1.225 vs 1.541 respectively. These are different subsets, so this is descriptive.

Across checkpoints the Pearson correlation between rubric improvement and Brier improvement (base loss minus student loss) was weak, r = 0.162 [0.062, 0.247]. The base parse failure used the original crowd fallback for Brier only. Excluding it gave r = 0.162. [Job 784](../job784/results.csv) showed a +0.043810 Brier gain over base but just +0.001930 over crowd [−0.004687, 0.006586]. Better written explanations do not establish that rationale supervision caused forecast gains, that the student used a particular internal reasoning process, or that it reliably beats the crowd.

## Methods and limitations

We froze [12 pilot](E28_Codex_pilot.json) and [487 subsequent](E28_Codex_remaining.json) paired Codex ratings before applying the key. These are AI judgments. The subsequent reviewer had a separate context. The pilot reviewer had prior project knowledge. Model labels and actual outcomes were withheld from the rating packets. Style may reveal model identity. Codex also authored the teacher targets and could favor familiar phrasing. The Mistral notebook was not used for these scores. No independent human agreement estimate is available. Review a stratified subset independently before treating rubric gains as externally validated.

Each case received seven 0–2 scores per response. Both sides omitted numerical interpretation on 78 pairs where the reviewer judged it inapplicable. Normalize by 12 or 14 before averaging. Intervals resample whole families jointly 10,000 times with replacement, seed 42. They reflect family variation conditional on fixed ratings, excluding evaluator uncertainty. Subgroups and criteria are exploratory without multiplicity correction. Political inference rests on only ten families.

Run `OPENBLAS_NUM_THREADS=1 python analyze.py` here with NumPy and archive commit c426dc2 available locally. The script checks input hashes, exact IDs, assignment against archived texts, scores and the earlier Brier gain. See [full output](results.txt). No new inference, training or test split use.
