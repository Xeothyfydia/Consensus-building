# Short-instruction rerun — 17 November 2026

The system instructions were reduced from **323 to 108 words**, and task instructions were shortened. The same free NVIDIA model, event, archived source registry, crowd anchor, retrieval pool, ten-point research threshold and five-point adjustment cap were retained. The prior illustrative probability was removed. This is a post-hoc rerun, not a clean causal experiment on prompt length.

Four successful model requests reported **$0 inference cost**. The recorded outcome is YES. Brier score is `(p - 1)^2`, so lower is better.

| Category | YES probability | Brier score |
|---|---:|---:|
| Independent AI | 25% | 0.562500 |
| Archived crowd consensus | 72% | 0.078400 |
| Naive blend | 48.5% | 0.265225 |
| Two-prong AI | 72% | 0.078400 |
| Final after semantic review | 72% | 0.078400 |

Naive blend = `(25% + 72%) / 2`. The consensus is the frozen April 30 exact-event crowd forecast, not a fresh representative expert consensus.

## Observed behavior

The 47-point difference between the independent estimate and crowd anchor triggered two archive queries. The retriever returned the pre-cutoff CRS legal overview and SCOTUSblog case-issue summary. The model reported no new information sufficient for a change and proposed an adjustment of zero. Semantic review accepted the model proposal without changing its probability.

This differs from the preceding guarded run, in which the model proposed 70% and researcher review rejected its unsupported reduction. In this run the model itself retained 72%. The structured human registry stayed separate from the independent AI estimate. The analyst synthesis supplied a qualitative direction without inventing combined numerical odds. These are observations about the outputs, not a guarantee of correct hidden processing.

The archive search still covers only reviewed summaries, not every relevant full archived article. The second query misnamed the Federal Election Commission as Committee. No overlooked case-specific fact was established. The first query uses the historical cutoff; retrieved sources were strictly filtered to precede that cutoff.

## Validation and reproducibility

A host check initially misread human source IDs H1/H2 as numerical claims. The same registered-ID normalization already used for archived source IDs was applied to this check. Request-hash-matched cached responses were reused; no duplicate model requests or silent probability conversion occurred. A validation note is preserved. All 28 unit tests pass.

Artifacts: `runs/nrsc-short-v3-2026-11-17/` contains exact requests, model outputs, source registry, archive queries and results, semantic review and scores. `score_guarded_run.py` computes the descriptive scores after completion and review. The shorter system prompt is in `short_forecast_prompt.py`.

The crowd and two-prong forecasts tie on this event. This does not establish that shorter prompts improve general accuracy: there is one repeatedly examined event, stochastic model outputs, an unverified hosted historical checkpoint, and a changed prompt that explicitly anchors the final probability to crowd consensus.
