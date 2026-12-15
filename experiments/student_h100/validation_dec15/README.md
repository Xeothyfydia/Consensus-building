# H100 validation results · 15 December 2026

These JSON files preserve the sections printed from the VM score files for jobs 827, 828 and 829. Both terminal exports together cover every listed score section. Original predictions remain on the VM. Run `python -X utf8 check.py` here to check all reported contrasts against the supplied Brier scores. The intervals come from the VM scorers (10,000 paired family bootstrap draws, seed 42). We did not recompute them from individual forecasts. The same 499 validation checkpoints in 33 families recur across experiments. Compare arms within each experiment because prompt wording, quote precision and valid cases differ. No new held-out inference.

| Experiment · reference → treatment | Valid pairs | Checkpoint Brier | Reference minus treatment [95% CI] | Equal-family gain [95% CI] |
|---|---:|---|---|---|
| [E40](../E40.md) hidden → visible quote, student | 491 | .253302 → .160205 | +.093097 [.047257, .192829] | +.159990 [.072129, .254412] |
| [E27](../E27.md) original → combined prompt | 497 | .161480 → .164320 | −.002839 [−.006279, .000660] | −.003558 [−.007083, −.000383] |
| [E19B](../e19b/README.md) full-precision control → revised targets | 499 | .163081 → .161801 | +.001279 [−.004095, .004606] | +.001823 [−.002497, .005946] |

## Decisions

**E40.** Keep the quote. Both arms used neutral instructions and the frozen three-decimal quote format where shown. The student was trained with quotes. Its 36.8% relative loss reduction measures the value of revealing the quote under those conditions. Checkpoint gains were +.052705 political (317 pairs) and +.166684 nonpolitical (174). Even the full-sample bounds for the student's checkpoint gain are positive [.09038, .09239]. Those bounds address missing predictions only. The base model gained .041380 [.011925, .086029]. The difference between student and base gains includes zero by checkpoint but excludes zero by family. Visible student versus crowd was +.002991 [−.014028, .011332] by checkpoint and −.011183 [−.029178, .004283] by family. A visible quote can enable copying. This cannot establish superior independent prediction.

**E27.** Keep the original prompt. Confidence guidance alone had the lowest checkpoint loss, but its gain over control was only +.000879 [−.001694, .002631] and the family estimate was negative. Distinguishing vote share from outcome probability alone yielded −.000257 by checkpoint. Combining both instructions worsened equal-family accuracy. All natural arms parsed 499 except combined (497). Successful parsing of synthetic cases does not establish endpoint stability.

**E19B.** Keep the original adapter pending stronger evidence. Both full-precision arms parsed all 499. Revising 172 training targets gave +.002013 political and −.000067 nonpolitical by checkpoint. Both intervals include zero. E19B versus crowd was +.001316 [−.006401, .005188] by checkpoint and −.001687 [−.005572, .001389] by family. This changed a subset of teacher targets. It cannot isolate the value of rationale supervision. E12 should match the full-precision control, training IDs and schedule, and document any required output-format changes.

## Robustness checks

**E40.** Dropping six indirect market signals left 485 common valid cases out of 493. Showing the price reduced student Brier from .255580 to .161790, a gain of .093789 [.047635, .196173] by checkpoint and .161087 [.073085, .255374] by family. The corresponding gains against the crowd were .002984 [−.014477, .011328] and −.011111 [−.029118, .004402]. These exclusions do not remove every possible proxy.

**E19B.** Excluding 165 Brazilian election checkpoints leaves 334 across 32 families. Checkpoint Brier was .142823 crowd, .144656 control and .144714 revised. The gain over control was −.000058 [−.005783, .005107]. Family gain over control remained positive at .001755 [−.002780, .005940]. For Brazil alone the checkpoint gain was .003987, derived by subtracting the remaining 334 summed losses from all 499 and dividing by 165. Brazil is one family. No general improvement is established.

**E27.** Across the 141 actual quotes below 10% or above 90%, confidence guidance improved on control by .001855 [.000169, .002801] per checkpoint. The gain versus crowd was .003487 [−.000926, .006359]. Vote-share guidance beat the crowd by .001655 [.000218, .002449] per checkpoint and .000485 [.000014, .000979] per family, but the checkpoint gain over control was just .000022 [−.001168, .002362]. These are exploratory, unadjusted comparisons across many subgroups. Outside Brazil the combined prompt still worsened equal-family Brier versus control by .003498 (gain interval [−.007229, −.000211]).

Separate synthetic stability test. Counts are absolute jumps of at least 50 percentage points for 0 vs 0.1% or 100 vs 99.9%. Each prediction pair parsed. These cases do not contribute to the accuracy scores.

| Prompt | Lower 66 | Original upper 3 | Other upper 15 | Total 84 |
|---|---:|---:|---:|---:|
| Original | 0 | 3 | 0 | 3 |
| Confidence | 0 | 2 | 0 | 2 |
| Vote-share distinction | 0 | 1 | 2 | 3 |
| Combined | 1 | 1 | 2 | 4 |

Keep the standard prompt and original adapter. A targeted prompt should be tested on independent families before adoption. Next run the matched probability-only comparison.
