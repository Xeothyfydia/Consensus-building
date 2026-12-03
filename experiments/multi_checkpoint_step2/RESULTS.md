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

## Part B: hard-number features

Pending. The hard-number data for the checkpoint rows lives in `experiments/crowd_mistakes/checkpoints/` on branch `claude/project-thread-ai1ufp`, which could not be fetched on Dec 3 (GitHub returned "repository not found" from the cloud).
