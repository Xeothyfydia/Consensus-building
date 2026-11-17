# NRSC diagnostic results — 17 November 2026

The NVIDIA run completed: six successful API responses, six total request attempts, and **$0 reported inference cost**. Model: `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`. The same model served both roles in separate conversations; the forecaster had no internet tools. The frozen protocol and evidence packet were retained.

The benchmark records the event as **YES**, with resolution date June 30, 2026. That is the dataset's recorded resolution date. Labels were loaded by the separate scorer only after all model forecasts completed. Resolution source: retained ForecastBench dataset at upstream commit `30c9706dd9d73509660f8983178ebec94afbc8c0`, matching `(metaculus, 42088)`; platform question https://www.metaculus.com/questions/42088/. Source-file and forecast hashes are saved with the scores.

| Arm | Probability of YES | Brier score (lower is better) |
|---|---:|---:|
| Independent AI | 35% | 0.4225 |
| Consensus-only AI | 45% | 0.3025 |
| Extra-evidence control | 30% | 0.4900 |
| Two-prong AI | 45% | 0.3025 |
| Archived crowd baseline | 72% | 0.0784 |
| Simple average: independent + crowd | 53.5% | 0.2162 |

The two-prong forecast improved on independent by 0.12 Brier points and on the extra-evidence control by 0.1875 points. It **did not improve on consensus-only**: the primary paired difference is zero. The archived crowd baseline performed best on this case, followed by the simple average.

## What the run revealed

The analyst report returned a combined 60% value but blurred the distinction between NRSC prevailing and the narrower benchmark outcome. The consensus-only forecast described the analysts as split, although both directional assessments leaned against upholding the limits. The final two-prong explanation incorrectly called the model's own independent 35% estimate an analyst estimate. These are observed interpretation/provenance failures; the raw outputs were preserved without correction.

The model proposed checking Court composition and the arguments for departing from Colorado II. The fixed archived CRS follow-up only partially addressed the second need and did not supply the first. No autonomous historical web search was executed. The run therefore tests response to a fixed extra-evidence packet, not successful discovery of facts human analysts overlooked. All four forecasts used the same general JSON schema, but prompt length and evidence selection were not fully controlled.

## Limits and next experiment

This is one coverage-selected event, one sample per arm and one model family. It cannot establish a general accuracy effect, statistical significance or calibration. Historical hosted weights remain unattested. The May 10 forecast date is simulated; the actual calls occurred November 17. Researcher discovery was not blinded to outcomes.

The next iteration should enforce source attribution and event-definition checks, allow genuinely query-directed archival retrieval, and compare it with an independent equal-budget search arm. Freeze those changes for a new run rather than modifying these results. A larger, independently selected collection of distinct events is needed for an accuracy study.

A postprocessing type error occurred after every model response had completed: ForecastBench stored the baseline as a string. Converting it to a numeric probability allowed the prescribed average to be calculated. Request-hash-matched cached responses were reused; no model forecasts or prompts were changed, and no extra inference requests were needed. A regression test now covers that input format.

Artifacts: `runs/nrsc-nemotron-diagnostic-2026-11-17/` contains exact requests, outputs, usage records, model metadata, evidence, research plan, scores and quality review. The original failed Gemma run remains intact. The scorer is `score_retrospective_diagnostic.py`.
