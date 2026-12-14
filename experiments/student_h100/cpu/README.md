# E20 • Can recalibrating the crowd match the student?

On 499 validation checkpoints from 101 events and 33 families the raw crowd had Brier 0.163117, the logistic control 0.167808 and the student 0.161187. Lower is better. The fitted transformation hurt the crowd by 0.004690 (paired 95% interval 0.000699 to 0.011059). The student beat the control by 0.006621 (−0.002312 to 0.013608). This simple control failed to reproduce the student's point estimate. The uncertainty prevents a strong claim of superiority. The crowd still led the student under equal family weighting and outside Brazil.

Fit one unpenalized maximum likelihood model, logit(q) = 0.159159 + 0.898573 logit(crowd), with equal checkpoint weights. Use the 2,061 strict train rows after the ten project exclusions (426 events, 184 families). The control has access to historical outcomes while the student learned teacher answers. No validation family, event or checkpoint overlaps training. Freeze coefficients at e241fb6 before E20 scoring. Earlier validation results were known, so this is exploratory. The 10,000 paired family bootstrap draws (seed 42) condition on the fit. Secondary comparisons are unadjusted.

Run `python calibration.py` with NumPy and the archived c426dc2 commit or original job 784 output. Refit with `python calibration.py --fit /path/to/c71f235/training_data`. See [all comparisons](e20_results.txt).

# E30 • Calibration diagnostics

Run `python reliability.py` on the original VM. Use ten equal-width bins, upper endpoint assigned to the next bin except 1. ECE is mean absolute bin gap. Positive bias means average predicted Yes exceeds observed Yes. The logistic diagnostic clips only its inputs to [0.000001,0.999999]. Ideal intercept and slope are 0 and 1. It is a descriptive validation fit and is never used to change predictions. The Murphy components sum to the Brier of bin-mean forecasts. The residual reconciles them with the raw Brier. Family resampling estimates uncertainty of paired ECE differences. This analysis reuses the original crowd fallback on one unparsed base answer.
