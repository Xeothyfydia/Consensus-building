# Does extra information help Claude find crowd mistakes?

Five kinds of extra information were gathered one at a time. Each was tested with the same blinded setup used for the earlier background and expert tests:

- Ten forecasters each handled 25 of the 250 questions (150 test, 100 validation).
- Each question was shown on its own, in forecast-date order, together with the background, the mispricing prompt and the new item.
- Forecasts were frozen in git before any scoring.
- Every item uses only information available before the crowd price was observed. Base rates and rule precedents use only train-split questions resolved before that time. Train families are disjoint from test and validation families.

Brier scores below are lower-is-better. Differences are item minus crowd, with a family-clustered bootstrap 95% interval and the share of resamples where the item arm beat the crowd. For reference, test crowd is 0.15344 and Platt is 0.15150.

## Summary

| Item | Rows with data | Test Brier (all 150) | Test, rows with data | Validation, rows with data | Verdict |
|---|---|---|---|---|---|
| 1. Market behaviour (price path, volume, spread) | 219 | 0.15501 (+0.0016, 20%) | +0.0019 [−0.0025, +0.0067] | −0.0008 [−0.0032, +0.0023] | No effect |
| 2. Linked markets (siblings, other venues) | 234 | 0.15431 (+0.0009, 33%) | +0.0010 [−0.0035, +0.0056] | −0.0025 [−0.0077, +0.0029] | No effect |
| 3. Hard numbers for numeric questions | 66 | **0.14682 (−0.0066, 94%)** | **−0.0341 [−0.0620, −0.0091], 100%** | +0.0133 [−0.0025, +0.0334], 6% | Big test gain, not confirmed on validation |
| 4. Track records and base rates | 249 | 0.15536 (+0.0019, 7%) | +0.0019 [−0.0005, +0.0048] | −0.0027 [−0.0068, +0.0023] | No effect |
| 5. Resolution-rule edge cases and precedents | 170 | 0.15547 (+0.0020, 4%) | +0.0034 [+0.0002, +0.0075] | −0.0000 [−0.0001, +0.0000] | Slightly harmful |

## Item by item

**1. Market behaviour.** For each question the forecaster saw the price history, volume and spread up to the cutoff. It moved 79 of 250 forecasts, mostly downward. Direction skill on test was −0.017 [−0.140, +0.080]. The price path does not tell the model where the crowd is wrong.

**2. Linked markets.** This item covered sibling outcomes in the same event and matching markets on Kalshi, Polymarket and Manifold, all priced at the cutoff. The forecaster moved 94 rows, with no net gain. Two mechanical checks were run:

- Rescaling prices within mutually exclusive groups so they sum to 1 gave −0.0024 on 68 test rows ([−0.0065, +0.0021], 86% better). This is a weak hint worth testing without the model in the loop.
- Averaging with the same-event Polymarket price made Brier worse.

**3. Hard numbers.** The user's PC gathered the latest published value of the underlying series for 66 numeric questions, with dates checked against the cutoff. Examples are stablecoin supply from DefiLlama, Panama Canal transits from IMF PortWatch, and prices and economic releases. All 565 data points were published before the cutoff.

- **Test (38 rows):** Brier fell from 0.161 to 0.127. Every bootstrap resample favoured the item, and direction skill was +0.148 [+0.019, +0.274]. The gain does not rest on one or two rows. With the three largest gains removed, the item still averages −0.015 per row. The biggest gain came from a stablecoin question: the crowd had 60% on USDT+USDC passing $300bn by 30 June, while the data showed $262bn and flat, so the model went to 1%.
- **Validation (28 rows):** Validation went the other way, at +0.013 and 6% better. Its numeric crowds were already very sharp (crowd Brier 0.060), so there was little room to gain. Most of the loss came from a few rows where the model moved down and the event happened anyway.
- **Pooled (66 rows):** −0.014 [−0.033, +0.003], 94% better.

This is the only item with a real signal, but it is not yet a confirmed effect.

**4. Base rates.** The forecaster saw how often similar past questions resolved Yes and the crowd's past calibration at similar prices, all from earlier train questions. It mostly nudged forecasts down: 71 down and 17 up. Test was slightly worse, validation slightly better, and the two cancel out.

**5. Rules.** The forecaster saw platform rule text that was missing from the criteria, plus similar past questions with their settled values. Only 3 rows had genuinely new rule paragraphs, and the forecaster left 237 of 250 forecasts unchanged. The few moves it made hurt slightly.

## What this suggests

- The price, linked-market, base-rate and rule information is already reflected in the crowd price, so giving it to the model adds nothing.
- Fresh hard data on numeric questions is the one place where the model found crowd mistakes. This fits the idea that some markets are thin and stale while the underlying number is public.
- A fair next test is a new, larger set of numeric questions scored only on that slice, since 66 rows is too few to separate a real effect from luck.

## Combining the items

Two ways of combining were tried.

**After the fact.** The five frozen forecast sets were combined for every mix of 2 to 5 items, by averaging or adding each item's shift away from the crowd (`posthoc_combos.py`, `results/posthoc_combos.txt`).

- No mix beat the best single item on both splits.
- The mix that did best on validation was linked markets + base rates (−0.0045). On test it was worse than the crowd (+0.0033).
- Every mix that included hard numbers kept part of its test gain and part of its validation loss.

**Blinded forecasters given several items at once.** This used the same setup as the single items, plus one added instruction: weigh the fields together, and say which to trust when they conflict. Two mixes were run:

- All five items.
- Linked markets + hard numbers + base rates. This mix was chosen by combining the best validation pair (linked markets + base rates) with the best single item on test (hard numbers), so the choice was partly informed by test results.

Brier scores, against the crowd (lower is better):

| Arm | Test (150) | Validation (100) | All 250 |
|---|---|---|---|
| Crowd | 0.15344 | 0.15784 | 0.15520 |
| Platt | 0.15150 | 0.15930 | 0.15462 |
| Best single item: hard numbers | 0.14682 (−0.0066, 94%) | 0.16264 (+0.0048, 3%) | 0.15315 (−0.0021, 77%) |
| All five together | 0.15062 (−0.0028, 77%) | 0.15567 (−0.0022, 78%) | 0.15264 (−0.0026, 85%) |
| **Linked + hard numbers + base rates** | **0.14764 (−0.0058, 95%)** | **0.15618 (−0.0017, 77%)** | **0.15106 (−0.0041 [−0.0095, +0.0002], 97%)** |

Linked + hard numbers + base rates is the first arm that beats the crowd on both test and validation. Head to head with the single items on all 250 rows:

- It beats linked markets alone by −0.0037 (98% of resamples better).
- It beats base rates alone by −0.0042 (98%).
- It beats hard numbers alone by −0.0021 (80%). On test it ties with hard numbers alone (+0.0008). On validation it is clearly better (−0.0065, 100%), because the other two fields stopped the large wrong moves on numeric questions.
- It also beats all five together (−0.0016, 94%). Adding market behaviour and rules made the forecasters move more often, with no gain.

Two other measures:

- Direction skill over all 250 is +0.068 [+0.004, +0.128].
- Reasons rated "moderate" were right 10 points more often than the crowd implied (77% vs 67%). Reasons rated "strong" were right 13 of 13 times.

Caveats:

- The pooled interval against the crowd still just touches zero.
- On validation, the earlier long-background arm (0.15354) is still better.
- Most of the test gain comes before September (−0.013); from September on there is none (+0.0002).

Treat this as the best candidate so far. It is not a confirmed improvement.

## Checking the best mix on the checkpoint set

To check whether linked + hard numbers + base rates is really the best mix, the same blinded setup was run on a new set of rows taken from the multi-checkpoint dataset (`checkpoints/`).

- 349 rows from 282 events: one random checkpoint per event, plus every checkpoint (about 5 each) of the 17 events with a numeric target.
- 225 rows come from 181 train-split events never used in any test. The other 124 rows are 250-question events at different dates (at least 7 days away from the original date).
- Each row shows the question, rules, a dated timeline up to the checkpoint, and the crowd price at that moment.
- Items were rebuilt for each checkpoint's own cutoff: linked-market prices at the cutoff (341 rows), base rates from train questions resolved before the cutoff, excluding the row's own event and family (331 rows), and hard numbers gathered on the user's PC for the 84 numeric rows (759 data points, all published before the cutoff date).
- Four arms: linked, base rates, hard numbers (numeric rows only) and all three together. Forecasts were frozen in git before scoring.
- Intervals are bootstrapped over events (checkpoints of one event are not independent). Family-clustered intervals are in `checkpoints/results/cp_score.txt` and agree.

Brier, lower is better (`checkpoints/score_cp.py`, `checkpoints/score_cp_extra.py`):

| Arm | All 349 | 225 new-event rows | 84 numeric rows | 265 other rows |
|---|---|---|---|---|
| Crowd | 0.17304 | 0.14441 | 0.26839 | 0.14282 |
| Linked | 0.17263 (−0.0004, 64%) | 0.14312 (−0.0013, 78%) | 0.26669 (−0.0017, 70%) | 0.14282 (+0.0000) |
| Base rates | 0.17380 (+0.0008, 19%) | 0.14602 (+0.0016, 2%) | 0.27120 (+0.0028, 9%) | 0.14292 (+0.0001) |
| Hard numbers | — | — | **0.22854 (−0.0398 [−0.073, −0.013], 100%)** | — |
| Linked + hard numbers + base rates | **0.16665 (−0.0064 [−0.0124, −0.0010], 99%)** | 0.14068 (−0.0037, 98%) | 0.24016 (−0.0282, 100%) | 0.14335 (+0.0005, 34%) |
| Hard numbers where there are any, crowd elsewhere | **0.16345 (−0.0096 [−0.0185, −0.0023], 100%)** | 0.14104 (−0.0034, 100%) | 0.22854 | 0.14282 |

What this shows:

- The mix beats the crowd again, on rows it has never seen. It also clearly beats linked alone (−0.0060, 99%) and base rates alone (−0.0071, 100%).
- All of its gain is on the numeric rows. On the 265 other rows it ties the crowd (+0.0005). Linked markets and base rates did nothing on any slice, as in the first test.
- On the numeric rows, hard numbers alone beat the mix (−0.0116 [−0.026, +0.001], 96%). Here the extra fields watered down the hard-number moves instead of stopping wrong ones, the opposite of what validation suggested.
- The simplest rule, hard numbers where there are any and the crowd elsewhere, beats the mix by −0.0032 (95%). On the 225 new-event rows the two tie (+0.0004).
- The hard-number gain is not one or two events. The three largest gains come from Spotify MAU, the Epstein discharge petition and Uber trips. Without those events, hard numbers still beat the crowd by −0.0135 (99%), and the mix by −0.0011 (58%, a tie).

Verdict: the mix is confirmed as better than the crowd and better than linked or base rates alone. It is not confirmed as better than hard numbers alone. Hard data on numeric questions is the active ingredient; linked markets and base rates add nothing on their own and do not reliably help when mixed in.

Caveats:

- Only 17 numeric events (84 rows), 6 of them from the 250-question test families. Event-clustered intervals exclude zero, but this is still a small base.
- 125 of the 181 new events are US midterm races, which carry most of the non-numeric rows.
- Hard numbers were gathered by a model with web access, with dates checked against each cutoff. A data point dated before the cutoff can still be described with some hindsight in its note.
