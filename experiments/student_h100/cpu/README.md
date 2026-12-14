# E20 • Can recalibrating the crowd match the student?

On 499 validation checkpoints from 101 events and 33 families the raw crowd had Brier 0.163117, the logistic control 0.167808 and the student 0.161187. Lower is better. The fitted transformation hurt the crowd by 0.004690 (paired 95% interval 0.000699 to 0.011059). The student beat the control by 0.006621 (−0.002312 to 0.013608). This simple control failed to reproduce the student's point estimate. The uncertainty prevents a strong claim of superiority. The crowd still led the student under equal family weighting and outside Brazil.

Fit one unpenalized maximum likelihood model, logit(q) = 0.159159 + 0.898573 logit(crowd), with equal checkpoint weights. Use the 2,061 strict train rows after the ten project exclusions (426 events, 184 families). The control has access to historical outcomes while the student learned teacher answers. No validation family, event or checkpoint overlaps training. Freeze coefficients at e241fb6 before E20 scoring. Earlier validation results were known, so this is exploratory. The 10,000 paired family bootstrap draws (seed 42) condition on the fit. Secondary comparisons are unadjusted.

Run `python calibration.py` with NumPy and the archived c426dc2 commit or original job 784 output. Refit with `python calibration.py --fit /path/to/c71f235/training_data`. See [all comparisons](e20_results.txt).

# E30 • Calibration diagnostics

Run `python reliability.py` on the original VM. Use ten equal-width bins, upper endpoint assigned to the next bin except 1. ECE is mean absolute bin gap. Positive bias means average predicted Yes exceeds observed Yes. The logistic diagnostic clips only its inputs to [0.000001,0.999999]. Ideal intercept and slope are 0 and 1. It is a descriptive validation fit and is never used to change predictions. The Murphy components sum to the Brier of bin-mean forecasts. The residual reconciles them with the raw Brier. Family resampling estimates uncertainty of paired ECE differences. This analysis reuses the original crowd fallback on one unparsed base answer.

## E30 results

[VM console summary](e30_vm.csv) at cf03e8b, rounded as printed. ECE fell from 12.048% to 6.814% after tuning. The crowd was at 6.868%. All four paired ECE intervals include zero. The student slope of 0.839 is much closer to one than the base slope of 0.075. Exact zero and one predictions make the fitted slope sensitive to clipping. The student's Brier advantage over crowd primarily reflects 0.00251 higher binned resolution, partly offset by 0.00070 worse squared reliability. ECE uses absolute gaps and can rank models differently. The 27B had the smallest average signed bias but that average allows opposite errors to cancel.

## E33 • Do student adjustments resemble the teacher's?

Run `OPENBLAS_NUM_THREADS=1 python transfer.py` with archived c426dc2 available. This verifies E30 printed metrics and intervals except those requiring VM-only 27B forecasts. [Detailed results](e33_results.txt) include 10,000 paired family resamples, seed 42. Agreement counts up, down and hold from the exact stored quote. Pearson correlations use all signed changes within each subset including zeros. The base parse failure uses the crowd, with a 498-pair check. We matched 499 validation IDs, event keys, families and quotes to the job 784 Codex reference (452 updated plus 47 original). Identical teacher and student prompts are not established. These are exploratory comparisons of behavior.

The student's mean distance to Codex fell by 5.29 percentage points versus base (95% interval 4.05 to 7.22). Its 2.53-point distance was still greater than the crowd's 1.84 by 0.69 points (0.20 to 1.04). Three-way agreement improved from 35.07% to 46.09%, a difference of 11.02 points (5.22 to 19.43). On the same 129 cases where all three moved, base and student respectively matched Codex 65 and 64 times. Signed student and teacher adjustments had correlation −0.033. There is little evidence here that the student reproduced the teacher's particular adjustments. A narrower range of adjustments alone can improve proximity.

| Codex vs crowd | Student helped | Held | Hurt |
|---|---:|---:|---:|
| Helped | 111 | 49 | 83 |
| Held | 41 | 79 | 19 |
| Hurt | 53 | 24 | 40 |

These are realized Brier changes. Agreement cannot establish copying, and a realized loss alone does not establish a reasoning error. The next priority is E32, a review of consistency between stated reasoning and the direction of probability changes.
