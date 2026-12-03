# Step 2: time-left leak fix and hard-number features (Dec 3 2026)

## Part A: time left measured to the scheduled deadline

`deadlines.py` gives each event a scheduled deadline: the latest of the decisive bound (`forecast_stop_exclusive_utc`), the latest explicit date in the question, and Polymarket's scheduled `endDate` (`platform_dates.json`, fetched from the Polymarket, Kalshi and Manifold APIs on Dec 3 2026). Resolution-criteria dates are not used because most are fallback clauses ("if not held by ..."), and Kalshi `close_time` moves to the early-close date. 30 of 420 events have a deadline more than 14 days after the bound (19 Yes, 11 No); for the rest the bound already is the scheduled date.

`horizon_fix.py` reruns step 1 with this time left. Event-weighted Brier difference vs the crowd, 95% family-bootstrap interval:

| Set | Model | CV | Test |
|---|---|---|---|
| usable (320) | horizon_platt, bound | -.0004 [-.0037, +.0026] | -.0023 [-.0114, +.0027] |
| usable (320) | horizon_platt, scheduled | -.0009 [-.0046, +.0014] | -.0035 [-.0140, +.0022] |
| all (420) | horizon_platt, scheduled | -.0006 [-.0047, +.0015] | -.0062 [-.0126, -.0014] |

On all events the test gain over Platt is only -.0014 [-.0062, +.0020]. The gain is in nonpolitical events (usable test .2100 vs crowd .2219). The fitted correction shrinks the crowd toward 50% more when the deadline is far away and less when it is near, i.e. far from resolution the crowd is a little overconfident. Direction is consistent across CV and test but no interval on the usable set excludes zero.

**Leak check, corrected.** Step 1 reported that days left alone beats the base rate. That comparison was flawed (a model shrunk to a flat 50% beats a held-out base rate by itself). Against a constant-only model with the same penalty search, days left adds nothing: +.0002 (bound) and +.0001 (scheduled) on the usable set. Days left is not a usable leak for these models.

**Caution for text models.** In the 30 events that ended well before their deadline, Yes is 63% (vs 51% overall). A model that reads both the checkpoint date and the question's deadline could pick up on checkpoints being placed early. Worth keeping in mind before any LoRA run on this dataset.

## Part B: how much to trust the hard-number forecasts

Hard numbers exist for 84 numeric checkpoint rows (17 events, 14 families; 55 train rows, 29 test rows). They come from the crowd-mistakes thread (branch `claude/project-thread-ai1ufp`, `experiments/crowd_mistakes/checkpoints/`): numbers published before each checkpoint, gathered on the user's PC, then turned into a blinded probability by a forecaster. Inputs are copied into `hard_numbers_inputs/`. `hard_number_blend.py` compares three fixed rules with a learned weight: logit p = logit crowd + b + w x (logit hard-number forecast - logit crowd), ridge-penalised toward the crowd.

Event-weighted Brier, difference vs crowd with 95% family-bootstrap interval:

| Rows | Crowd | Hard numbers (w = 1) | Halfway (w = 0.5) | Learned w |
|---|---|---|---|---|
| train, 55 rows / 11 events | .1974 | .1836, -.0138 [-.0281, -.0036] | | |
| test, 29 rows / 6 events | .4029 | .3175, -.0854 [-.1575, -.0189] | .3566, -.0463 [-.0846, -.0105] | .4018 (w = 0.02 from train), -.0011 [-.0092, +.0070] |
| all 84, leave one family out | .2699 | .2308, -.0391 [-.0746, -.0122] | .2488, -.0211 [-.0404, -.0066] | .2257 (w unstable, 3.45 on all rows), -.0442 [-.1137, +.0158] |

- Using the hard-number forecast directly beats the crowd on train and on test separately, with both intervals excluding zero. This is the first item in the project to do so on checkpoint rows from both splits.
- A learned weight does not work with this little data: cross-validation within the 8 train families shrank it to almost zero, while fitting on all rows pushed it far past 1. The fixed rule "hard-number forecast where present, else crowd" is better than any fitted blend.
- The gain is concentrated: on test, Spotify MAU, the Epstein discharge petition, Uber trips and Q3 GDP carry it; CPI and Reddit are flat or slightly worse. 17 events is small.
- On test the crowd was unusually wrong for these rows (Brier .40), so the test gain size will not carry over.

## What this means

Time left and the price path give nothing that transfers. Hard numbers do, but they cover only 84 of 1,553 checkpoints. The cheapest way to more skill is more coverage: gather hard numbers for the remaining numeric checkpoints (most nonpolitical events), then rescore with the fixed rule. Text models (embedding probe, LoRA) are still not justified by anything seen so far.
