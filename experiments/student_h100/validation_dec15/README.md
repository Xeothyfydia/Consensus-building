# H100 validation results · 15 December 2026

These JSON files preserve the sections printed from the VM score files for jobs 827, 828 and 829. They are partial exports. Run `python -X utf8 check.py` here to check all reported contrasts against the supplied Brier scores. The intervals come from the VM scorers (10,000 paired family bootstrap draws, seed 42). We did not recompute them from individual forecasts. The same 499 validation checkpoints in 33 families recur across experiments. Compare arms within each experiment because prompt wording, quote precision and valid cases differ. No new held-out inference.

| Experiment · reference → treatment | Valid pairs | Checkpoint Brier | Reference minus treatment [95% CI] | Equal-family gain [95% CI] |
|---|---:|---|---|---|
| [E40](../E40.md) hidden → visible quote, student | 491 | .253302 → .160205 | +.093097 [.047257, .192829] | +.159990 [.072129, .254412] |
| [E27](../E27.md) original → combined prompt | 497 | .161480 → .164320 | −.002839 [−.006279, .000660] | −.003558 [−.007083, −.000383] |
| [E19B](../e19b/README.md) full-precision control → revised targets | 499 | .163081 → .161801 | +.001279 [−.004095, .004606] | +.001823 [−.002497, .005946] |

## Decisions

**E40.** Keep the quote. Both arms used neutral instructions and the frozen three-decimal quote format where shown. The student was trained with quotes. Its 36.8% relative loss reduction measures the value of revealing the quote under those conditions. Checkpoint gains were +.052705 political (317 pairs) and +.166684 nonpolitical (174). Even the full-sample bounds for the student's checkpoint gain are positive [.09038, .09239]. Those bounds address missing predictions only. The base model gained .041380 [.011925, .086029]. The difference between student and base gains includes zero by checkpoint but excludes zero by family. Visible student versus crowd was +.002991 [−.014028, .011332] by checkpoint and −.011183 [−.029178, .004283] by family. A visible quote can enable copying. This cannot establish superior independent prediction.

**E27.** Keep the original prompt. Confidence guidance alone had the lowest checkpoint loss, but its gain over control was only +.000879 [−.001694, .002631] and the family estimate was negative. Distinguishing vote share from outcome probability alone yielded −.000257 by checkpoint. Combining both instructions worsened equal-family accuracy. All natural arms parsed 499 except combined (497). Successful parsing of synthetic cases does not establish endpoint stability.

**E19B.** Keep the original adapter pending stronger evidence. Both full-precision arms parsed all 499. Revising 172 training targets gave +.002013 political and −.000067 nonpolitical by checkpoint. Both intervals include zero. E19B versus crowd was +.001316 [−.006401, .005188] by checkpoint and −.001687 [−.005572, .001389] by family. This changed a subset of teacher targets. It cannot isolate the value of rationale supervision. E12 should match the full-precision control, training IDs and schedule, and document any required output-format changes.

## Missing sections

Collect E40 exclude_indirect, E27 extreme, without_brazil, low, high, motivating and other_upper, and E19B without_brazil from the original scores.json files before drawing conclusions on those checks.
