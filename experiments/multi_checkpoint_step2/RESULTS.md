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

- Using the hard-number forecast directly beats the crowd on train and on test separately, with both intervals excluding zero.
- A learned weight does not work with this little data: cross-validation within the 8 train families shrank it to almost zero, while fitting on all rows pushed it far past 1. The fixed rule "hard-number forecast where present, else crowd" is better than any fitted blend.
- The gain is concentrated: on test, Spotify MAU, the Epstein discharge petition, Uber trips and Q3 GDP carry it; CPI and Reddit are flat or slightly worse. 17 events is small.
- On test the crowd was unusually wrong for these rows (Brier .40), so the test gain size will not carry over.

## Part C: round 2, hard numbers for 310 more numeric checkpoints (fresh test)

`hard_numbers_round2/`: every checkpoint of the 69 numeric nonpolitical events not covered in round 1 (central-bank decisions, US CPI/PCE/payrolls/unemployment, Fed, company KPIs, prices, METR/LMArena/measles); event-type questions (launches, deals, IPOs) excluded. 310 rows: 267 train, 38 test, 5 validation.

- Gathered on the user's PC with the round-1 rules: 3,231 data points, all published before their row's cutoff (audit in `audit_and_batch.py`; 27 revised Bank of Canada core-inflation values were dropped by the gatherer).
- 12 blinded forecasters (`prompt_template_cp.txt` + `item3_text.txt`, gate `next_row.py`), one row at a time in date order, no web access; forecasts frozen in git (7dc1ec6) before scoring. The scoring script (`score_round2.py`) was committed before any forecast was read. 181 of 310 rows moved off the crowd; 2 rows flagged as recognised (March payrolls), and dropping them changes nothing.

Event-weighted Brier, hard-number forecast minus crowd, 95% family bootstrap, share of draws where hard numbers win:

| Rows | n / events / families | Crowd | Hard numbers | Difference | Halfway difference |
|---|---|---|---|---|---|
| round 2 train (pre-registered primary) | 267 / 59 / 43 | .2186 | .2061 | **-.0125 [-.0235, -.0016], 99%** | -.0072 [-.0132, -.0013] |
| round 2 test | 38 / 9 / 9 | .1952 | .1837 | -.0115 [-.0998, +.0580], 57% | -.0150 [-.0546, +.0100] |
| round 1 + 2, all | 394 / 86 / 66 | .2253 | .2076 | -.0177 [-.0316, -.0056], 100% | -.0108 [-.0182, -.0047] |
| round 1 + 2, test | 67 / 15 / 15 | .2782 | .2372 | -.0410 [-.1019, +.0152], 92% | -.0275 [-.0578, -.0023] |

By group (round 2, all splits): companies -.065 (97%), Fed -.012 (one family), central banks -.010 (81%), US macro -.010 (85%), markets +.008 (20%), other +.006 (40%). Prices and AI/health counts are where it does not help; reported numbers with a known trend (company KPIs, macro prints, rate decisions) are where it does.

Whole checkpoint set, rule "hard-number forecast where present, else crowd" (event-weighted; nonpolitical in brackets):

| Set | Crowd | Rule | Difference |
|---|---|---|---|
| usable train (261 rows with hard numbers) | .16079 (.22907) | .15681 (.21579) | -.0040 [-.0156, -.0010] |
| usable test (45 rows) | .19135 (.22192) | .18479 (.20503) | -.0066 [-.0250, +.0061] |
| all train (322 rows) | .15125 (.21782) | .14812 (.20697) | -.0031 [-.0131, -.0007] |
| all test (67 rows) | .20726 (.21772) | .19883 (.19180) | -.0084 [-.0240, +.0027] |

For comparison, Platt on usable test is .19131 (no gain); the rule is the best usable-test score in this thread.

## Part D: round 3, fresh holdout of new events (pre-registered)

`hard_numbers_round3/`: the user chose to confirm on events nobody had used. 156 checkpoints of 32 new train events added by the timelines thread (commits 8cf54e8 and 990dc79): 28 central-bank decisions (Fed, ECB, BoE, Brazil, Russia, Korea, Mexico, RBA, BoC, Colombia; 14 of them have no timeline entries) and 4 numeric Wikipedia-based events (Tesla Q1/Q2 deliveries, LMArena leader March/June). Same gathering rules (1,701 points, all before cutoff), same blinded forecasters (6 batches), forecasts frozen (a22092a) before scoring; scorer committed beforehand (68143bf, extended in fb23e01 before any forecast existed).

| Rows | n / events | Crowd | Hard numbers | Difference (95% family bootstrap, share better) | Halfway difference |
|---|---|---|---|---|---|
| all (primary) | 156 / 32 | .1941 | .1873 | -.0068 [-.0148, +.0014], 95% | -.0048 [-.0099, -.0001] |
| central banks | 136 / 28 | .1534 | .1454 | -.0081 [-.0172, +.0015], 95% | -.0056 [-.0113, -.0003] |
| with timeline | 89 / 18 | .1623 | .1521 | -.0102 [-.0192, -.0025], 99% | -.0068 [-.0136, -.0019] |
| without timeline | 67 / 14 | .2350 | .2325 | -.0025 [-.0171, +.0135], 63% | |
| Tesla + LMArena | 20 / 4 | .4788 | .4807 | +.0019 [-.0070, +.0161], 32% | |

The primary interval just touches zero; the halfway rule's interval excludes it. The direction and size match round 2 (-.0125 on 59 events). Pooling all fresh rows from rounds 2 and 3 (466 rows, 101 events, 80 families; not pre-registered) gives -.0107 [-.0211, -.0011], 98%.

## What this means

Time left and the price path give nothing that transfers. Hard numbers do: round 2 confirms it on 267 fresh train rows (59 events), and round 3 on 32 brand-new events points the same way (-.0068, 95% of resamples; halfway rule significant). Test is too small (9 new events) to confirm on its own, but points the same way. The gain is about 0.01 Brier on numeric rows and comes from scheduled releases and company reports, not from prices. Text models (embedding probe, LoRA) are still not justified by anything seen so far.

## Part E: where hard numbers helped most and least

`where_it_helps/README.md` breaks the 550 rows down after scoring (descriptive only). Most help: company-reported
figures (-.065, 23 of 28 moves right) and crowds between 30% and 70% (-.027). Modest: macro prints and central
banks (about -.01). None: market prices (+.001) and government counts (+.016). Harm: crowds above 90% (+.018, 3 of
15 moves right).
