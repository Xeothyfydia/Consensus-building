# Zero-shot test: does the background beat the crowd?

**Answer: no.** (Follow-ups with a ~2,000-token background and the multi-checkpoint pilot are in FOLLOWUPS.md; they also find nothing. FOLLOWUPS.md also flags 72 rows of this round, 61 of them in validation, that could see a later-dated related row in the same batch; the test-set conclusion holds without them.) A strong reasoning model (Claude, forecasting blind, reasoning first) did no better with the pre-cutoff background than without it, and neither arm beat the crowd by a meaningful margin. On test, the Platt-scaled crowd is still the best forecast. This agrees with the LoRA results (0.5B to 9B): the background text carries little or no signal beyond the crowd price.

## Setup

* 250 questions: validation (100) and test (150), mixed together under opaque ids (`z001`…`z250`) with a fixed shuffle, so forecasters could not tell the splits apart. Build script: `build_blinded_batches.py`. Exact inputs shown to forecasters: `blinded_inputs/`.
* **With background** arm: question, resolution criteria, background text (`event_details`), forecast date, crowd probability and source.
* **No background** arm: the same without the background text.
* Each arm ran as 5 separate subagents of 50 questions, so no forecaster saw both versions of a question. Prompts: `forecast_prompt.txt`. No web, no files beyond the batch, no labels. Forecasters were told to treat the crowd as a strong prior and to ignore any later knowledge of the outcome.
* **Leakage pass** (`recall_prompt.txt`): a third, separate run saw only the question and criteria and reported whether it actually remembered the outcome.
* Forecasts were frozen in commit `33eab1b` before `score.py` first joined any labels.
* Platt is fitted on train crowd prices (L2, C=1, matching sklearn's default). It reproduces the LoRA notebooks' test Platt Brier of 0.15150 exactly.

## Test (150 questions, 121 families)

| slice | n (q/fam) | crowd | Platt | with background | no background |
|---|---|---|---|---|---|
| overall | 150/121 | 0.15344 | **0.15150** | 0.15340 | 0.15296 |
| political | 94/65 | 0.15781 | **0.15521** | 0.15554 | 0.15669 |
| nonpolitical | 56/56 | 0.14611 | **0.14528** | 0.14979 | 0.14670 |
| family-weighted | 150/121 | 0.15146 | **0.15035** | 0.15167 | 0.15093 |

Brier differences, with 95% family-bootstrap intervals and the share of resamples in which the first forecast is better:

| test, overall | diff | 95% CI | share better |
|---|---|---|---|
| with background − crowd | −0.0000 | −0.0038 to +0.0035 | 50% |
| no background − crowd | −0.0005 | −0.0026 to +0.0016 | 68% |
| **with background − no background** | +0.0004 | −0.0031 to +0.0034 | 38% |
| with background − Platt | +0.0019 | −0.0045 to +0.0079 | 28% |

On nonpolitical questions the background slightly *hurt*: it was +0.0031 worse than no background (CI −0.0003 to +0.0074), and better in only 4% of resamples.

## Validation (100 questions, 34 families; dominated by Brazil (39) and US–Iran–Israel (28))

| slice | crowd | Platt | with background | no background |
|---|---|---|---|---|
| overall | 0.15784 | 0.15930 | 0.15593 | **0.15432** |
| political (72/6) | 0.19584 | 0.19923 | 0.19285 | **0.19050** |
| nonpolitical (28/28) | 0.06013 | **0.05661** | 0.06099 | 0.06130 |
| family-weighted | 0.07885 | 0.07776 | **0.07676** | 0.07755 |

With background − no background: +0.0016 (CI −0.0025 to +0.0033). The background made things slightly worse here too.

## Direction skill vs crowd-implied accuracy (95% family bootstrap)

*Raw* counts only the questions a forecaster actually moved (|shift| ≥ 0.5 pt). *Centred* calls a question "up" when its log-odds lean is above the median lean, which removes any constant tilt.

| | with background, centred | no background, centred | with background, raw | no background, raw |
|---|---|---|---|---|
| test | +0.020 (−0.037, +0.080) | +0.074 (+0.009, +0.135) | −0.017 (−0.092, +0.062) | −0.012 (−0.091, +0.067) |
| validation | +0.015 (−0.041, +0.106) | +0.006 (−0.058, +0.074) | +0.000 (−0.084, +0.101) | +0.059 (−0.112, +0.197) |
| combined 250 | +0.020 (−0.023, +0.063) | +0.040 (−0.006, +0.090) | −0.011 (−0.069, +0.051) | +0.013 (−0.071, +0.092) |

The one interval that excludes zero (test, no background, centred) is one cell out of many, it does not replicate on validation (+0.006), and it is *higher* without the background. I read it as noise, not as evidence that the background helps.

## What the forecasters did

* The shifts were tiny: mean |shift| was 1.5 pts with background and 1.1 pts without. With background, 75 of 250 forecasts stayed at the crowd, 151 moved down and 24 moved up.
* The moves were mostly small downward shades on "will X happen by a deadline" questions (status-quo / time-decay reasoning). This hurts on test, where the Yes share (0.553) is above the mean crowd (0.515).
* The few large moves (≥5 pts) were mostly right: 12 of 16 with background and 9 of 9 without. Almost all of them shade a short-deadline Yes down toward No. That reasoning does not need the background, which is why the no-background arm does as well.

## Leakage and dates

* Recall pass: 0 of 250 outcomes recalled, and 3 "partial" memories of surrounding events (a DHS secretary change, US–Iran talks, Radev's resignation), none of them the result itself. No forecaster flagged a recognised outcome in either arm. Excluding the 3 partial rows changes nothing.
* Most forecast dates fall after mid-2026: 200 of 250 are after 2026-07-01. On that subset the conclusion holds: test with background 0.14412, no background 0.14375, crowd 0.14371, Platt 0.14067. Combined with background − no background: +0.0004 (CI −0.0024 to +0.0025). Subsets by the estimated resolution date give the same result.
* Full tables for every subset (all, no-leak, no-recall, forecast before or after the cutoff, estimated resolution after the cutoff) are in `results/score_output.txt` and `results/scores.json`. Per-question forecasts with outcomes are in `results/predictions.jsonl`.

## Caveats

* There is one forecaster family (Claude subagents, no ensembling) and one run per arm, so run-to-run noise is not measured.
* The forecasters were told to treat the crowd as a strong prior. A bolder prompt might move further, but the large moves we did see came from deadline reasoning, not from the background.
* Validation domain tags were assigned by hand from family names (`validation_family_domains.json`), before scoring.

Reproduce: `python -X utf8 experiments/zero_shot_background/score.py` (about 5 minutes, because the bootstraps run in pure Python).
