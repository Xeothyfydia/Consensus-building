# Development-selected linear blend

Formula: p = w × independent initial AI + (1 − w) × dated crowd proxy, with 0 ≤ w ≤ 1.

The existing development partition contains only one generated event (NRSC, metaculus:42088). Its AI forecast is 0.50, crowd forecast 0.72, and provider outcome 1. The exact development Brier minimizer is **w = 0**. No additional inference was needed. Partitions were preserved rather than retrospectively relabeling training examples as development or test.

| Subset | Events | Crowd Brier | Fixed development-selected blend Brier |
| --- | ---: | ---: | ---: |
| Existing development | 1 | 0.078400 | 0.078400 |
| Remaining training-candidate seed | 9 | 0.036863 | 0.036863 |
| All pilot events, descriptive only | 10 | 0.041017 | 0.041017 |

For all ten pilot events the exact Brier curve is:

Brier(w) = 0.0410165 + 0.066587w + 0.0686465w².

Both nonconstant coefficients are positive, so every positive convex weight is worse than crowd alone on this sample. This is an exhaustive analytic check, not just a coarse grid search. The all-event curve is descriptive and was not used to choose the development weight.

A blend can outperform both inputs even when the AI is worse on its own; standalone scores cannot answer that question. Here we find no such benefit for a single shared convex weight on these observations. This does not prove the AI contains no complementary information generally: the sample has only ten selected events, one exposed development event, no untouched test forecasts, and provider outcomes still pending adjudication. Conditional weighting or other methods are not tested. A positive development gain alone would also need confirmation on a separate test set.

Reproduce: `python evaluate_weighted_blend.py`. Machine-readable coefficients, input hash and results are in `weighted_blend_results.json`. No paid inference or model calls were used.
