# Test 3: asking the model what the crowd under- or overweights

**Answer: it made forecasts slightly worse.** On test, the mispricing prompt scored worse than the crowd, than the plain long-background prompt and than Platt.

## Setup

* The inputs are the same 250 questions with the same ~2,000-token backgrounds as test 1 (FOLLOWUPS.md).
* New prompt (`mispricing_prompt.txt`): start from the crowd and assume it has seen the same public information. List the 3 to 6 key pieces of information. For each one, give its direction and whether the crowd price treats it as underweighted, about right or overweighted, with a reason. Keep the crowd exactly unless something is clearly mis-weighted, and size any shift by confidence and importance.
* Re-batched (`build_mispricing_batches.py`) into 10 batches of 25, so a batch never holds two rows from the same topic group with different forecast dates. Every row in this arm is clean. Comparisons with earlier arms use only the rows that were clean in those arms.
* Frozen in commit `4d9fae7` before scoring. Scoring is in `score_mispricing.py`, output in `results/mispricing_output.txt`.

## Results

Test, rows clean in every arm (139 questions, 121 families):

| | crowd | Platt | no bg | long bg (plain prompt) | **mispricing** |
|---|---|---|---|---|---|
| overall | 0.15586 | **0.15285** | 0.15557 | 0.15562 | 0.15909 |
| political (83/65) | 0.16243 | **0.15796** | 0.16154 | 0.16106 | 0.16506 |
| nonpolitical (56/56) | 0.14611 | **0.14528** | 0.14670 | 0.14756 | 0.15023 |
| family-weighted | 0.15153 | **0.15015** | 0.15104 | 0.15241 | 0.15558 |

* Mispricing minus crowd: +0.0032 (95% family CI −0.0013 to +0.0081); it was better in only 8% of resamples.
* Mispricing minus plain long-background prompt: **+0.0035 (+0.0003 to +0.0069)**, so it is worse, and the interval excludes zero.
* Mispricing minus Platt: +0.0062 (−0.0009 to +0.0135).
* On all 150 test rows: mispricing 0.15556, crowd 0.15344. On validation (100 rows, all clean in this arm): mispricing 0.15497, crowd 0.15784. The gain on validation does not carry over to test.
* Centred direction skill on test: −0.053 (−0.146 to +0.037). The plain prompts managed +0.056 with the long background and +0.086 with none.

## What the prompt did

* It kept the crowd exactly on 152 of 250 questions. It moved down on 72 and up on only 26.
* Of the pieces it judged mis-weighted, 15.6% were "underweighted" and only 1.8% "overweighted". In practice it mostly argued that the crowd underrates obstacles to Yes: short deadlines, legal hurdles, needed jumps in data.
* Large moves (≥5 pts, 31 questions) helped on balance: 20 of 31 improved, a net Brier gain of −0.18 summed. The damage came from the 45 mid-size moves (2 to 5 pts): only 24 helped, and they added +0.24 summed.
* The worst misses were all confident downward shades on questions that resolved Yes, for example Maryland Question 3 (crowd 0.405, model 0.30) and the USPS ballot-rule injunction (0.61 to 0.50). In this test period Yes resolved more often than the crowd implied (Yes share 0.553 vs mean crowd 0.515), so a systematic lean toward No is penalised.

## A shift multiplier fitted on validation does not help either

Forecast log-odds = crowd log-odds + k × model lean, with k fitted on validation and applied unchanged to test:

* Mispricing: k = 2.0, test 0.15985 (worse than unscaled 0.15556 and crowd 0.15344).
* Long background: k = 5.0, fitted on only 39 clean validation rows, test 0.18401 (much worse). It overfits validation.

## Takeaway

Asking the model to find mis-weighted information does not uncover hidden edge. It turns the model's status-quo and deadline prior into larger, more confident moves toward No, and that prior does not transfer between periods. Across all tests so far, the only consistent improvement over the raw crowd is Platt recalibration.
