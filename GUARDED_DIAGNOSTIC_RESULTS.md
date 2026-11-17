# Guarded diagnostic rerun — 17 November 2026

The retry completed four model requests at **$0 reported inference cost**, using the same free NVIDIA model. The earlier guarded attempt produced three invalid responses, also reporting zero cost; its records remain separate. Twenty-eight unit tests pass.

| Quantity | Value | Ownership |
|---|---:|---|
| Independent estimate | 20% | Model output M1 |
| Consensus anchor | 72% | Frozen April 30 crowd forecast C1; not fresh expert consensus |
| Model's proposed final estimate | 70% | A proposed two-point reduction from C1 |
| Accepted final estimate | **72%** | Controller retained C1 after explicit semantic rejection |

The independent-to-anchor difference was 52 percentage points, so the ten-point operational disagreement threshold triggered two archival queries. The model's proposed reduction was within the five-point adjustment cap, but size alone did not make it acceptable.

## What was searched and why the proposal was rejected

A deterministic keyword retriever searched three already reviewed, pre-cutoff archive summaries: CRS case context, an FEC Citizens United summary and the archived SCOTUSblog case issue. Only the FEC summary matched the queries. This is a limited local archive search, not comprehensive autonomous browsing or inspection of every historical page.

The model asked about the eventual merits decision and Court composition. Neither need was adequately answered by the retrieved FEC material. The future-resolution query was inappropriate for the simulated May forecast; strict capture filtering prevented post-cutoff information from entering anyway.

The model proposed reducing C1 because Citizens United left corporate contribution prohibitions intact. That fact does not establish that the different limits on coordinated party spending are likely to survive. Citizens United is also discussed in the full Perkins Coie source supplied earlier, so it is not demonstrated information overlooked by that analyst. The explicit semantic review rejected the reduction and retained C1. **The final 72% is a controller decision after review, not a model prediction of 72%.**

## Attribution controls

Human analyst probabilities were supplied in an immutable host-owned H registry. AI 1 did not see the model's independent estimate. The crowd anchor remained C1 and the model estimate M1. The analyst synthesis produced no combined numerical estimate. The recorded human 60% estimate remained attached to NRSC prevailing, explicitly not numerically equivalent to the narrower benchmark YES event. No model estimate was inserted into the human registry in this run.

These controls protect structured fields. They do not prove arbitrary narrative is free of factual mistakes. Semantic review remains necessary, as the weak queries and unsupported adjustment demonstrate.

## Failures retained and repaired

The first guarded attempt returned a percentage-like value outside the permitted probability interval and was rejected. The replacement system prompt had omitted the explicit zero-to-one convention; the retry restored it. Values were not silently divided by one hundred.

The retry's final proposal initially failed an overly strict narrative check because the legitimate source ID A2 contains a digit. Registered evidence IDs are now stripped before that check; unknown IDs and numerical estimate claims remain rejected. The initial rejection is preserved separately. Raw model outputs were unchanged. The independent rationale also included year digits despite the no-digit narrative instruction; that instruction-following issue is recorded, without confusing years with human probability estimates.

## Interpretation

The revised workflow exercised conditional retrieval, source separation and conservative retention of the anchor when evidence did not justify an adjustment. It did not find a defensible adjustment in this case. This is a post-hoc quality check on a previously examined event, with an unverified hosted checkpoint and incomplete archive retrieval. These descriptive same-event Brier scores do not establish an accuracy improvement: changing the final anchor from the prior AI forecast to the crowd baseline prevents a controlled comparison with the earlier experiment.

Artifacts are in `runs/nrsc-guarded-v2-retry-2026-11-17/`, including the source registry, exact requests and outputs, retrieved evidence, rejected candidate and explicit semantic review. The failed first guarded attempt is retained at `runs/nrsc-guarded-v2-2026-11-17/`.

## Brier scores and naive blend

Added at the user’s request after the forecasts and review were complete. The
recorded outcome is YES (one). Brier score is `(p - 1)^2`; lower is better.
Naive blend is the equal-weight average of the independent AI estimate and C1.

| Category | YES probability | Brier score |
|---|---:|---:|
| Independent AI | 20% | 0.6400 |
| Archived crowd consensus | 72% | 0.0784 |
| Naive blend | 46% | 0.2916 |
| Model proposal, rejected | 70% | 0.0900 |
| Final after semantic review | 72% | 0.0784 |

The rejected proposal remains a diagnostic output, not an accepted forecast.
Scores are descriptive on one previously examined event; no new model calls were
made. Machine-readable provenance is in the retry run’s `scores.json`.
In future reports use **naive blend** for this equal-weight baseline; the older
experiment’s **simple average** is the same formula with its own independent
estimate, yielding 53.5% rather than this run’s 46%.
