# Does seeing the market price help Codex?

On the 499 validation checkpoints, Codex with the price beat the market under both weighting schemes. Its advantage over Codex without the price was uncertain. The latter comparison directly tests the contribution of showing the price.

The [raw answers](responses) were frozen at 5a2e6ed7ebadb24ec46533809e548d9a30cafc60 before scoring. All 499 visible and 499 hidden answers parsed, with 330 fresh sessions across 165 paired batches. The two prompts differed only in a single field containing the exact market price or “unavailable”. Six checkpoints had possible indirect market signals. Excluding them gave a similar checkpoint gain over hidden of 0.006865 (95% interval −0.009451 to 0.025580).

| Weight | Crowd Brier | Hidden | Visible | Gain over hidden [95%] | Gain over crowd [95%] |
|---|---:|---:|---:|---:|---:|
| Checkpoint (primary) | .163117 | .154974 | .148146 | +.006828 [−.009149, +.025287] | +.014972 [+.008422, +.028457] |
| Family | .123155 | .116233 | .107153 | +.009080 [−.015678, +.038471] | +.016002 [+.002596, +.028600] |

Lower Brier is better. Gain subtracts visible loss from comparator loss. Paired percentile intervals resample the 33 families together across arms 10,000 times with seed 42. Political family weighting reversed the visible advantage over hidden (−.004976 across ten families). Domain checks are exploratory. See [scores](scores.txt) for all intervals.

This retrospective comparison cannot rule out model recall. Unrelated cases shared batch context, the model snapshot was unverified, and the intervals do not capture variation across runs. Validation has been used in earlier analyses. Independent confirmation is needed before changing training targets. Run `python experiments/student_h100/codex_fresh/batches.py --score` to reproduce from the archived responses.
