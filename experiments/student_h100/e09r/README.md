# E09R — selective numerical evidence on validation

Run `OPENBLAS_NUM_THREADS=1 python experiments/student_h100/e09r/score.py` with Python 3.11+ and NumPy. No inference or test inputs. The script validates both forecast archives, checks the prompt and adapter hashes, parses the 648 answers and reproduces the six E09M tables at absolute tolerance 1e-12. Both validation slices also reproduce E09P's previously saved crowd, current and selective Brier scores (a6f19d4).

Use the original student with its current evidence (E09I A) on 103 changed packets. On 221 repeated packets, E09R uses E09M's answer with current hard-number facts removed. The timeline, guidance and quote remain. E09P uses the crowd there. Eligibility uses the original retrospective tags. No first checkpoints are in scope. No imputation.

| Strategy | Equal family Brier | Checkpoint Brier |
|---|---:|---:|
| Crowd | 0.109709 | 0.162373 |
| Always include | 0.112999 | 0.162142 |
| Always remove | 0.109738 | 0.162426 |
| E09P | 0.107846 | 0.159986 |
| E09R | 0.107730 | 0.159796 |

Positive gain is comparator loss minus strategy loss. scores.json gives point estimates and 95% percentile intervals from 10,000 paired family resamples, seed 42, plus the range of point estimates after dropping each family. There are 30 families and 324 checkpoints. Excluding Brazil leaves 29 families and 214 checkpoints. The E09R gain over the crowd stays positive in both weightings under every single-family omission. The intervals against always including evidence cross zero on the full set.

Only 16 repeated predictions differ from E09P. Eleven helped and five hurt. Among the 27 families with repeats, four benefited, two lost and 21 tied. Both bootstrap intervals against E09P exclude zero but the contrast relies on six families. As a sensitivity check, swapping strategy labels within each family gives 64 distinct sign assignments. Under independent exchangeable family labels, the exact two-sided tail fraction is 0.125 under both weightings. This check is conditional on a symmetry assumption. The small gain needs replication.

These are exploratory results on reused validation cases. The rule was proposed after inspecting subgroup outcomes, and intervals do not correct for selection or multiple comparisons. Keep the simpler crowd fallback as a comparator on held-out events.
