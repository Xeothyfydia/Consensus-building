# Political 9B evidence rerun

The 26 revised forecasts improved slightly over the first run and still trailed the crowd. The estimated gain over the first run changes sign when Hungary is excluded. The strongest direct evidence comparison is the rerun's paired with/without contrast.

| Sample and weighting | Crowd | First with | Updated with | Updated without | Crowd minus updated with (95% CI) |
|---|---:|---:|---:|---:|---:|
| 26 changed, equal families | .226475 | .255893 | .245964 | .248527 | −.019489 [−.054212, +.002858] |
| 90 political, equal families | .195851 | .218161 | .215293 | .213801 | −.019442 [−.042906, −.001375] |
| 90 political, original category weights | .191722 | .214723 | .211976 | .210110 | −.020254 [−.044903, −.000608] |
| 90 political, checkpoint volume | .077340 | .093333 | .083252 | .082274 | −.005912 [−.022870, +.000874] |
| 252 overall, original category weights | .184301 | .194682 | .193724 | .194854 | −.009423 [−.023035, +.002367] |
| 252 overall, population checkpoint mix | .113896 | .126341 | .120091 | .118594 | −.006195 [−.017998, +.001716] |

Lower Brier is better. The 26 equal-family gain over the first run was +.009929 [−.038551, +.060897], with 6 better, 6 worse and 14 unchanged. Excluding Hungary gives −.007701 and excluding Lyon gives +.027241. These are exploratory sensitivity checks. The within-rerun advantage over the no-numbers control was +.002563 [−.020635, +.033341]. The no-numbers arm itself worsened from .226458 to .248527 despite identical messages. The original vLLM and mixed Transformers runs differ in execution and sampling, so changes across runs cannot be attributed solely to the evidence.

Each sampled checkpoint represents one unique family. The 90 and 252 estimates replace both arms for 26 rows and retain all remaining predictions. Weights by checkpoint volume extrapolate a single observation per family. Political families sampled represent 1,809 of 1,868 political checkpoints by volume. The overall population estimate restores the political share of 1,868/3,013. Only 11 of the 26 were test rows, with 13 training and 2 validation. This is a diagnostic on selected families, not a held-out performance claim.

## Integrity and reproduction

Run python -X utf8 score_political_mixed.py from this directory with NumPy, after fetching the OLD, NEW and DATA commits in the script. The scorer reads the pushed ZIP directly from a086289 and the first-run forecasts from 1d169f2. It verifies the pinned dataset da1a7e6 reproduces the original published Brier scores. It checks the frozen notebook payload, both prompt arms, IDs, crowd prices, and all 24 T4 samples against the recovery ZIP. The other 80 samples came from the A40. Both arms parsed 52/52 with nonempty rationales. Budget forcing occurred 46 times with numbers and 44 without. The pinned Qwen3.5-9B revision c202236235 used 4,096 thinking tokens and 512 continuation tokens.

The scorer aggregates two samples per arm by the project's clipped mean log-odds rule. Percentile intervals use 4,000 paired family bootstrap draws, seed 0, stratified by category for the category-weighted tables and by domain for the overall checkpoint mix. They omit generation uncertainty. In political_mixed_scores.json, comparisons use the literal subtraction order in the field name. The population summaries preserve the original score_mix.py convention of model minus crowd. Control means no hard numbers.
