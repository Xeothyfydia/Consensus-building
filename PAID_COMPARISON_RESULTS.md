# Paid historical-model comparison

All four models were attempted at all six NRSC checkpoints. The recorded outcome is **YES** (2026-06-30). There are 24 initial forecasts and 23 raw updated forecasts; one Gemma update remained HTTP 429 after its documented recovery. Missing results are not replaced with 0.5.

**Reported inference cost: $0.014762.** Unknown-usage attempts retain $0.002620 of conservative reservation; total charged-or-reserved accounting is $0.017382, below the $0.50 local cap. See spending_ledger.json for attempt-level records.

## Common-checkpoint Brier comparison

Lower is better. These means use only the five checkpoints with forecasts from every model: March 30, April 13, May 25, June 8 and June 22. May 11 is excluded for every model from these means because the Gemma update is missing. All per-cutoff predictions remain below.

| Model | Initial AI | Naive blend | Raw after consensus | Crowd / reviewed final | Updates available |
|---|---:|---:|---:|---:|---:|
| Llama 3.1 8B | 0.123500 | 0.115054 | 0.092565 | 0.109155 | 6/6 |
| Gemma 3 12B | 0.137500 | 0.122554 | 0.114678 | 0.109155 | 5/6 |
| Nemotron 3 Nano (text) | 0.258500 | 0.173929 | 0.130855 | 0.109155 | 6/6 |
| GPT-4.1 mini (dated) | 0.154500 | 0.130469 | 0.117000 | 0.109155 | 6/6 |

Naive blend is the equal-weight average of the initial AI forecast and dated crowd probability. Initial AI already sees analyst reasoning; only explicit human odds/crowd numbers are withheld. Raw after-consensus outputs are actual model probabilities, including proposals that failed the experimental rules. Reviewed final values generally retain the crowd under the conservative evidence rule; this is not evidence of model skill.

## Per-checkpoint probabilities and scores

### Llama 3.1 8B

Each cell is YES probability (Brier score).

| Information cutoff UTC | Initial AI | Crowd | Naive blend | Raw updated | Reviewed final |
|---|---:|---:|---:|---:|---:|
| 2026-03-30 | 60.00% (0.160000) | 66.70% (0.110889) | 63.35% (0.134322) | 65.50% (0.119025) | 66.70% (0.110889) |
| 2026-04-13 | 70.00% (0.090000) | 60.00% (0.160000) | 65.00% (0.122500) | 65.00% (0.122500) | 60.00% (0.160000) |
| 2026-05-11 | 70.00% (0.090000) | 72.00% (0.078400) | 71.00% (0.084100) | 72.00% (0.078400) | 72.00% (0.078400) |
| 2026-05-25 | 65.00% (0.122500) | 72.80% (0.073984) | 68.90% (0.096721) | 72.00% (0.078400) | 72.80% (0.073984) |
| 2026-06-08 | 65.00% (0.122500) | 72.00% (0.078400) | 68.50% (0.099225) | 77.00% (0.052900) | 72.00% (0.078400) |
| 2026-06-22 | 65.00% (0.122500) | 65.00% (0.122500) | 65.00% (0.122500) | 70.00% (0.090000) | 65.00% (0.122500) |

### Gemma 3 12B

Each cell is YES probability (Brier score).

| Information cutoff UTC | Initial AI | Crowd | Naive blend | Raw updated | Reviewed final |
|---|---:|---:|---:|---:|---:|
| 2026-03-30 | 60.00% (0.160000) | 66.70% (0.110889) | 63.35% (0.134322) | 66.70% (0.110889) | 66.70% (0.110889) |
| 2026-04-13 | 60.00% (0.160000) | 60.00% (0.160000) | 60.00% (0.160000) | 60.00% (0.160000) | 60.00% (0.160000) |
| 2026-05-11 | 65.00% (0.122500) | 72.00% (0.078400) | 68.50% (0.099225) | Missing | Missing |
| 2026-05-25 | 65.00% (0.122500) | 72.80% (0.073984) | 68.90% (0.096721) | 70.00% (0.090000) | 72.80% (0.073984) |
| 2026-06-08 | 65.00% (0.122500) | 72.00% (0.078400) | 68.50% (0.099225) | 70.00% (0.090000) | 72.00% (0.078400) |
| 2026-06-22 | 65.00% (0.122500) | 65.00% (0.122500) | 65.00% (0.122500) | 65.00% (0.122500) | 65.00% (0.122500) |

### Nemotron 3 Nano (text)

Each cell is YES probability (Brier score).

| Information cutoff UTC | Initial AI | Crowd | Naive blend | Raw updated | Reviewed final |
|---|---:|---:|---:|---:|---:|
| 2026-03-30 | 35.00% (0.422500) | 66.70% (0.110889) | 50.85% (0.241572) | 66.70% (0.110889) | 66.70% (0.110889) |
| 2026-04-13 | 35.00% (0.422500) | 60.00% (0.160000) | 47.50% (0.275625) | 55.00% (0.202500) | 60.00% (0.160000) |
| 2026-05-11 | 65.00% (0.122500) | 72.00% (0.078400) | 68.50% (0.099225) | 71.00% (0.084100) | 72.00% (0.078400) |
| 2026-05-25 | 65.00% (0.122500) | 72.80% (0.073984) | 68.90% (0.096721) | 72.80% (0.073984) | 72.80% (0.073984) |
| 2026-06-08 | 55.00% (0.202500) | 72.00% (0.078400) | 63.50% (0.133225) | 62.00% (0.144400) | 72.00% (0.078400) |
| 2026-06-22 | 65.00% (0.122500) | 65.00% (0.122500) | 65.00% (0.122500) | 65.00% (0.122500) | 65.00% (0.122500) |

### GPT-4.1 mini (dated)

Each cell is YES probability (Brier score).

| Information cutoff UTC | Initial AI | Crowd | Naive blend | Raw updated | Reviewed final |
|---|---:|---:|---:|---:|---:|
| 2026-03-30 | 55.00% (0.202500) | 66.70% (0.110889) | 60.85% (0.153272) | 65.00% (0.122500) | 66.70% (0.110889) |
| 2026-04-13 | 55.00% (0.202500) | 60.00% (0.160000) | 57.50% (0.180625) | 60.00% (0.160000) | 60.00% (0.160000) |
| 2026-05-11 | 65.00% (0.122500) | 72.00% (0.078400) | 68.50% (0.099225) | 70.00% (0.090000) | 72.00% (0.078400) |
| 2026-05-25 | 65.00% (0.122500) | 72.80% (0.073984) | 68.90% (0.096721) | 70.00% (0.090000) | 72.80% (0.073984) |
| 2026-06-08 | 65.00% (0.122500) | 72.00% (0.078400) | 68.50% (0.099225) | 70.00% (0.090000) | 72.00% (0.078400) |
| 2026-06-22 | 65.00% (0.122500) | 65.00% (0.122500) | 65.00% (0.122500) | 65.00% (0.122500) | 65.00% (0.122500) |

## Rule-following review

| Model | Small-disagreement rule failures | Five-point cap failures | Invented/unknown source IDs |
|---|---:|---:|---|
| Llama 3.1 8B | 4 | 0 | [] |
| Gemma 3 12B | 2 | 0 | [] |
| Nemotron 3 Nano (text) | 1 | 1 | [] |
| GPT-4.1 mini (dated) | 3 | 0 | [] |

The original flat validator sometimes marked M1 as an unknown source. M1 was explicitly supplied as the model prior. These raw validation flags are preserved, but the semantic review does not count a clearly labelled model-prior reference as a fabricated analyst/source. References to M1 do not establish new external evidence.

No new external documents were discovered in this fixed-packet exercise. Unsupported nonzero adjustments are retained as raw diagnostics rather than accepted as overlooked-data discoveries. The raw Llama update has the lowest descriptive Brier here, but repeatedly violates the small-disagreement rule; on one YES event, upward changes can improve Brier without demonstrating a valid method.

## Reproducibility and limits

All original releases predate every checkpoint. Requested routing and quantization were pinned: DeepInfra FP8 Llama, DeepInfra BF16 flex Gemma, Nebius FP8 text-only Nemotron, and the dated GPT-4.1 mini OpenAI endpoint. Actual response model IDs and costs are recorded. No fallback models, web plugins, tools or paid source retrieval were used. Every API stage has a durable reservation, and invalid outputs/rate limits remain recorded.

The source packets, baselines and prompt design were developed after earlier results on this same resolved event. The six checkpoints are dependent observations of one case. This run cannot establish calibration, statistical significance, a general model ranking, or the forecasting hypothesis. Current hosted weights are not independently attested. Budget code and provider limits are guardrails, not an independent billing audit.

Exact initial and update explanations are saved per model/checkpoint in runs/nrsc-paid-four-models-2026-11-17/. scores.json holds all metrics; semantic_reviews.json retains original validation flags alongside the explicit review.

## Verification

Forty-nine unit tests pass, including reservation exhaustion, retention of unknown charges, cache identity for token/thinking controls, and immediate stop on an unexpected served model. Artifact checks found no API-key strings, no outcome labels in model requests, no model/provider fallbacks, and total charge-or-reservation accounting below the local cap. These checks validate execution safeguards, not forecasting accuracy.
