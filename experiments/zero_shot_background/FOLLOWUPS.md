# Follow-ups: longer background and the multi-checkpoint pilot

Both tests were run the same way as the first round (see RESULTS.md): blind Claude subagents, reasoning first, crowd as a strong prior, no web access, and no labels until the forecasts were frozen in commit `8b32a14`. Scoring is in `score_followups.py`, full output in `results/followups_output.txt`, and per-row forecasts in `results/followups_predictions.jsonl`.

**Answer: neither adds anything measurable over the crowd.** The roughly 25-times-longer background and the dated Wikipedia timeline both left Brier where it was. On the 139 clean test questions, Platt is still the best forecast.

## Design flaw found and corrected: cross-row exposure

The batches mixed several questions from the same story with different forecast dates (Brazil election, US–Iran–Israel, weekly AAA fuel prices, Canada). A forecaster reading a later-dated row could therefore learn what happened after an earlier row's date. One forecaster said it noticed exactly this. A row is now flagged **exposed** when its batch contains a later-dated row from the same topic group. That flags 72 of 250 single-cutoff rows (61 of them in validation, 11 in test) and 7 of 146 pilot checkpoints. The same flag applies to the frozen first-round arms. **The clean (unexposed) rows are the headline numbers below.** The test-set conclusion of the first round holds on its clean rows: with background 0.15588, without 0.15557, crowd 0.15586.

## Test 1: about 2,000-token background (was about 80)

`build_long_background.py` takes each question's own verified pre-forecast background sources from the stored archive payloads (Wikipedia revisions, HTML and PDF, all captured before the forecast date). It keeps the sentences around the reviewer's support quotes, then the sentences most related to the question, up to 2,048 estimated tokens. The median background grew from 82 to 1,989 tokens.

Test, clean rows (139 questions, 121 families):

| | crowd | Platt | no bg | short bg | **long bg** |
|---|---|---|---|---|---|
| overall | 0.15586 | **0.15285** | 0.15557 | 0.15588 | 0.15562 |
| political (83/65) | 0.16243 | **0.15796** | 0.16154 | 0.15999 | 0.16106 |
| nonpolitical (56/56) | 0.14611 | **0.14528** | 0.14670 | 0.14979 | 0.14756 |
| family-weighted | 0.15153 | **0.15015** | 0.15104 | 0.15178 | 0.15241 |

Long minus crowd: −0.0002 (95% family CI −0.0055 to +0.0048). Long minus no background: +0.0001 (−0.0048 to +0.0045). Long minus Platt: +0.0028 (−0.0049 to +0.0100).

| clean subset | long − crowd | long − short | long − none |
|---|---|---|---|
| validation (39 q, 23 fam) | −0.0038 (−0.0092, −0.0006) | −0.0027 (−0.0042, −0.0005) | −0.0024 (−0.0056, +0.0008) |
| combined (178 q, 144 fam) | −0.0010 (−0.0053, +0.0031) | −0.0008 (−0.0060, +0.0045) | −0.0005 (−0.0043, +0.0032) |
| combined, forecast after 1 Jul 2026 (145) | −0.0014 (−0.0061, +0.0029) | −0.0016 (−0.0078, +0.0047) | −0.0015 (−0.0058, +0.0024) |

The 39 clean validation rows show a small gain, but it does not appear on test, and on the combined set every interval straddles zero.

**Direction.** The long background gave the best centred direction skill on combined clean rows: +0.066 (CI +0.010 to +0.118), against +0.034 without background and +0.037 with the short one. The shifts are tiny, though (mean |shift| 1.8 pts), so this does not show up in Brier. It is a weak hint, not a result. On test alone the long-background interval includes zero (+0.056, −0.012 to +0.124), while no background reaches +0.086 (+0.020 to +0.150).

Leakage: 3 long-background rows were flagged as recognised. One of them (z199, fuel prices) recognised the outcome from another row's background in the same batch, which is the exposure problem above. That row is in the exposed set.

## Test 2: multi-checkpoint pilot (146 checkpoints, 30 train events, 28 families)

The arms were the pilot prompt as built (question, rules, dated Wikipedia timeline entries public at least 24 h earlier, crowd price at the checkpoint) and the same prompt without the timeline. Batches were grouped by checkpoint position, so no forecaster saw two checkpoints of the same event. Platt was fitted on the 250 train events outside the pilot families. The leakage recall pass remembered 0 of 30 outcomes.

Clean checkpoints (139):

| | crowd | Platt | no timeline | **timeline** |
|---|---|---|---|---|
| overall | 0.23623 | **0.22291** | 0.23164 | 0.23235 |
| political (91/18) | 0.20737 | 0.20110 | **0.19932** | 0.20098 |
| nonpolitical (48/10) | 0.29096 | **0.26425** | 0.29292 | 0.29180 |
| family-weighted | 0.23550 | **0.22249** | 0.23044 | 0.23134 |
| event-weighted | 0.23310 | **0.22059** | 0.22821 | 0.22914 |

Timeline minus no timeline: **+0.0007** (−0.0015 to +0.0031); the timeline was better in only 28% of resamples. Timeline minus crowd: −0.0039 (−0.0098 to +0.0018). Timeline minus Platt: +0.0094 (−0.0066 to +0.0257). The 83 checkpoints with at least 5 timeline entries give the same answer: timeline minus no timeline −0.0004 (−0.0025 to +0.0015). Splitting by checkpoint position shows no pattern either (`results/followups_output.txt`).

Centred direction skill is large in **both** arms: +0.163 with the timeline (+0.051 to +0.278) and +0.155 without (+0.060 to +0.254). The signal therefore comes from reasoning about the question, the deadline and the price, not from the timeline. Platt gains 0.013 over the raw crowd here, because these pilot crowd prices are poorly calibrated, especially the nonpolitical central-bank and market events.

## What this means

* More background of the same kind (public, pre-forecast, about the same moment the crowd price was taken) does not help, at 80 tokens or at 2,000. Nor do Wikipedia timelines that run up to each checkpoint.
* The consistent signals across all runs are crowd miscalibration, which Platt captures, and a weak direction skill that comes from reasoning about the question itself (deadlines, status quo). The model applies that skill with very small shifts. A cheap next check: fit a single shift multiplier (and/or Platt on top of the model's forecast) on validation, then test it.
* Caveats: one forecaster family, one run per arm, and run-to-run noise is not measured. The pilot is small (28 families) and uses train-split events. Test 1's relevance selection is a simple keyword heuristic.
