# Test 4: expert views as extra background

**Question.** Does adding dated expert analysis to each question, and asking Claude to compare the experts' weighting of
each piece of information with its own and with the crowd's, find over- or underweighted information that beats the crowd?

**Short answer.** Not detectably. On the 150 test questions the expert arm scored Brier 0.15191 against the crowd's
0.15344 (−0.0015, 95% family-bootstrap interval −0.0079 to +0.0034). It is the best zero-shot Claude arm so far, but the
gain is inside the noise and it does not beat Platt scaling of the crowd (0.15150). Experts' own leans were worse than the
crowd's side whenever the two disagreed.

## Setup

- **Expert views.** For each of the 250 questions we searched for analysts, economists, pollsters or think-tank pieces
  published before the forecast date. Cloud search covered 56 questions. The other 194 came from a second pass that only
  accepted pages with a Wayback Machine capture dated before the forecast date. That pass ran on the user's own computer,
  because the cloud environment cannot reach the Wayback Machine.
- **Audit** (`build_expert_batches.py`, `results/experts_audit.json`). An entry was kept only if both its publication date
  and its Wayback capture date came before the row's forecast date. Entries were deduplicated by URL, with at most 4 per
  question. All entries passed the date check. We dropped 22 duplicates and 6 entries over the cap. The result is 479
  views on 218 of 250 questions. Only 3 views state a probability, so the experts' own numbers cannot be scored
  meaningfully.
- **Forecasting** (`expert_forecast_prompt.txt`). The inputs are the same 250 questions, long (~2,000-token)
  backgrounds and crowd prices as test 3, plus an `expert_views` field. The method has four steps:
  1. Form your own view from the 3 to 6 key pieces of information.
  2. Compare your weighting with the experts'.
  3. Name the information the crowd price seems to under- or overweight.
  4. Keep the crowd price unless the mis-weighting is clear.

  Each forecast records its reasoning before the probability.
- **No forward exposure** (`next_row.py`). Expert views of a later-dated question can describe events after an
  earlier question's date. For example, the July USMCA non-extension and the June US-Iran memorandum and its breakdown
  both appear in later questions' views. To prevent this, each forecaster read its 25 questions one at a time, in
  forecast-date order, through a gate. The gate reveals the next question only after the current forecast is written. So
  every text a forecaster has seen is dated no later than the question it is answering. Batches keep test 3's
  composition. Forecasts were frozen in commit e2bfb8d before any scoring. No forecaster reported recognising an
  outcome.

## Results (Brier, lower is better; differences are expert arm minus comparison, family-clustered bootstrap)

| Slice | n | Crowd | Platt | Mispricing (test 3) | Experts | Experts − crowd [95% CI] | Share better |
|---|---|---|---|---|---|---|---|
| Test, overall | 150 | 0.15344 | 0.15150 | 0.15556 | **0.15191** | −0.0015 [−0.0079, +0.0034] | 69% |
| Test, political | 94 | 0.15781 | 0.15521 | 0.15874 | 0.15720 | −0.0006 [−0.0041, +0.0028] | 64% |
| Test, nonpolitical | 56 | 0.14611 | 0.14528 | 0.15023 | 0.14302 | −0.0031 [−0.0190, +0.0081] | 63% |
| Test, family-weighted | 150 | 0.15146 | 0.15035 | 0.15573 | 0.14917 | −0.0023 [−0.0097, +0.0034] | 74% |
| Test, rows with ≥1 expert view | 128 | 0.14217 | 0.14255 | 0.14396 | 0.13951 | −0.0027 [−0.0100, +0.0029] | 78% |
| Validation, overall | 100 | 0.15784 | 0.15930 | 0.15497 | 0.15534 | −0.0025 [−0.0074, +0.0024] | 78% |
| All 250 | 250 | 0.15520 | 0.15462 | 0.15533 | 0.15328 | −0.0019 [−0.0062, +0.0018] | 82% |

- **Against Platt (test).** Experts − Platt is +0.0004 [−0.0079, +0.0075]. The two are a tie.
- **Against earlier arms.** On the 139 test rows that were clean in every arm, the expert arm scored 0.15513. The other
  arms scored: crowd 0.15586, no background 0.15557, long background 0.15562, mispricing 0.15909. The expert arm beat
  mispricing in 86% of bootstraps (95% on the family-weighted slice), but not the crowd.
- **Centred direction skill (test, all rows).** +0.033 [−0.070, +0.135]. On rows clean in every arm it is −0.001.
- **Behaviour.**
  - 187 of 250 forecasts stayed exactly at the crowd price.
  - 47 moved down and 16 moved up.
  - The mean absolute shift was 0.014.
- **By date.**
  - Before 1 Sep 2026, test: −0.0070 [−0.0204, +0.0007], better in 95% of bootstraps.
  - From 1 Sep 2026, test: +0.0028 [−0.0019, +0.0083].

  The early gain is suggestive at best. Earlier questions are also closer to the model's training data, so some
  unflagged recall cannot be ruled out.

## Which information was over- or underweighted? (`analyze_experts.py`, `results/experts_misweighting.json`)

Each forecast that moved off the crowd listed the information it thought the crowd misweighted. For each claim we checked
whether the side it pointed to was the side that happened. We compared that with the rate the crowd price implied for
that side.

| Claims | n (families) | Right | Crowd-implied | Excess [95% CI] |
|---|---|---|---|---|
| All | 70 (29) | 71% | 62% | +9.5 pts [−3.0, +23.4] |
| Test only | 37 (26) | 68% | 65% | +2.9 pts [−7.5, +15.2] |
| "Crowd underweights X" | 62 (28) | 76% | 63% | +13.3 pts [−0.8, +24.7] |
| "Crowd overweights X" | 8 (4) | 38% | 58% | −20.1 pts [−44.7, +22.8] |
| Info type: expert/analyst views | 7 (5) | 86% | 62% | +23.5 pts [−0.7, +39.8] |
| Info type: polls | 21 (6) | 71% | 60% | +11.8 pts [−24.7, +28.5] |
| Info type: time left / base rate | 12 (10) | 75% | 61% | +13.9 pts [−18.9, +48.2] |
| Info type: prices / data trends | 10 (8) | 80% | 70% | +10.5 pts [−10.4, +30.1] |

The info types come from a keyword classifier, so treat them as rough. No category is significant.

- **Underweighting claims did better than overweighting claims.** "The crowd ignores X" claims were right more often
  than the price implied, and the difference is borderline. "The crowd overweights X" claims were usually wrong, though
  there were only 8.
- **Most of the apparent edge is in validation.** Validation contributes +16.9 pts, but it has only 3 families, mostly
  Brazil's elections. The held-out test edge is +2.9 pts, which is indistinguishable from zero.
- **Experts' explicit lean is overconfident relative to the crowd.** Take each question where the experts' majority lean
  was Yes or No. Across 135 such questions, that lean picked the outcome 73% of the time, against 77% for the crowd's side
  of 50%. On the 23 questions where the experts' lean and the crowd disagreed, the crowd was right 61% of the time and the
  experts 39%. The price already absorbs what these experts say. Following them against the price makes forecasts worse.
  The prompt's instruction to treat expert views as weak, possibly priced-in evidence is what kept the arm close to the
  crowd.

## Conclusion

Expert opinion adds a little to Claude's zero-shot forecasts, and possibly more on earlier questions. The effect is not
statistically distinguishable from zero, and it does not beat a calibrated crowd. This matches tests 1 to 3: background
text, longer background, timelines and mispricing prompts all leave the crowd essentially unbeaten. The information
the forecaster flags as underweighted is right somewhat more often than the price implies. That is the most promising
signal here, but it would need many more independent families to confirm.
