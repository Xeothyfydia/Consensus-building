# Job 785 · 2B validation sensitivity

Slurm completed in 00:12:56. [Full summary](summary.json) transcribed from the VM output with its original numeric precision. Each triple is the estimate and lower and upper 95% percentile bounds from 10,000 family bootstrap draws across 33 families. See [runner](../sensitivity.py) and [queue](../NEXT_EXPERIMENTS.md).

| Model | Brier gain from data, checkpoint | Equal family | Quote response, checkpoint | Equal family |
|---|---:|---:|---:|---:|
| Base | −0.024454 | −0.018227 | 0.615148 | 0.833474 |
| Codex-trained | +0.001804 | −0.001402 | 0.869913 | 0.903117 |

Brier gain on 462 checkpoints is loss with a missing-data marker minus original loss. The instructions and timeline remained. All four intervals include zero. The student minus base point difference is positive under both weights. Estimating its uncertainty requires paired row data.

Both displayed quotes moved by ±5 percentage points, clipped at 0 and 1. Response is the forecast difference divided by the actual displayed difference. One denotes one-for-one movement on average. This measures sensitivity, not the fraction of reasoning attributable to prices. Base had 499 paired responses and student 498. One student raised-price response failed. Overall 2,919/2,920 new outputs parsed.

The individual generations remain on the VM. Aggregate consistency checks do not reproduce inference. Validation has informed experiment design, so subsequent findings on these rows are exploratory.
