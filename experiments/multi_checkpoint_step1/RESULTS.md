# Step 1: calibration and price-path models on the checkpoint dataset (Dec 3 2026)

**Result: null.** No model built only from the crowd price, its movement across earlier checkpoints, platform, timeline-entry counts and time left beats the crowd reliably. Out-of-family cross-validation pushes every penalised model back to the crowd. The one partial exception, horizon-aware Platt, gains a little on nonpolitical events but its interval straddles zero.

Script: `run_step1.py` (numpy only; scikit-learn optional for the GBM). Runs on CPU in about 30 seconds. Full numbers in `results.json`; test predictions for the usable set in `test_predictions.jsonl`.

## Setup

- Data: `training_data/multi_checkpoint_v1/full/checkpoints.jsonl` on branch `claude/project-thread-2noj61` (374ea05, includes official-release timelines). Labels from `event_reviews_DO_NOT_PROMPT.json`.
- Main set: the 320 usable events (1,553 checkpoints). Repeated on all 420 events (2,037 checkpoints) since step 1 does not read the timelines.
- Every model is a ridge logistic regression with the crowd log-odds as a fixed offset, so with zero weights it equals the crowd. Features use only facts known at the checkpoint.
  - `platt`: slope and offset on crowd log-odds.
  - `horizon_platt`: plus log days to the decisive bound, and its interaction with crowd log-odds.
  - `path_no_horizon`: Platt plus change since previous and first checkpoint, mean absolute move so far, first-checkpoint flag, platform, political flag (and its interaction), log visible entries, log new entries since last checkpoint, crowd staleness.
  - `path_full`: both of the above.
  - `gbm_depth2`: a small gradient-boosted tree model on the same features (cross-check).
- Training weights: each event counts once (1 / checkpoints) and big families are down-weighted by 1 / sqrt(events in family); us-midterms-2026 is about 60% of train checkpoints.
- Model choice: leave-one-family-out CV on train + validation (270 events, 59 families in the usable set), penalty picked from 1 to 10,000. Test (50 events, 32 families) scored once.
- Intervals: family bootstrap (4,000 draws) of the event-weighted Brier difference.

## Usable set (320 events)

Brier: overall / political / nonpolitical / event-weighted / family-weighted.

| Model | CV | Test |
|---|---|---|
| crowd | .16598 / .15152 / .22907 / .16715 / .19954 | .18727 / .17591 / .22192 / .19135 / .21949 |
| platt | .16598 / .15153 / .22907 / .16715 / .19957 | .18723 / .17592 / .22176 / .19131 / .21939 |
| horizon_platt | .16561 / .15209 / .22460 / .16674 / .19725 | .18538 / .17671 / .21182 / .18904 / .21322 |
| path_no_horizon | .16614 / .15154 / .22987 / .16733 / .20010 | .18721 / .17578 / .22208 / .19125 / .21907 |
| path_full | .16610 / .15154 / .22964 / .16729 / .19994 | .18713 / .17581 / .22169 / .19116 / .21882 |
| gbm_depth2 | .17803 / .16581 / .23134 / .17918 / .20531 | .19546 / .19044 / .21079 / .19844 / .21650 |

Event-weighted difference vs crowd (negative = better), 95% family-bootstrap interval:

| Model | CV | Test |
|---|---|---|
| platt | .0000 [-.0000, +.0001] | -.0000 [-.0002, +.0001] |
| horizon_platt | -.0004 [-.0037, +.0026] | -.0023 [-.0114, +.0027] |
| path_no_horizon | +.0002 [-.0000, +.0007] | -.0001 [-.0009, +.0003] |
| path_full | +.0001 [-.0001, +.0006] | -.0002 [-.0011, +.0003] |
| gbm_depth2 | +.0120 [-.0044, +.0202] | +.0071 [-.0245, +.0264] |

CV chose the largest penalty (10,000) for platt and both path models, i.e. "use the crowd". With lighter penalties (300) the path models were clearly worse than the crowd out of family (CV +.0035, 98.7% of draws worse). The GBM overfits.

## All 420 events

CV gains are again zero within noise (best: path_full -.0003 [-.0044, +.0024]). On test, Platt beats the crowd (-.0047 [-.0093, -.0011]) and path_full looks better still (-.0074 [-.0185, +.0005]), but CV shows no such gain, so this is the same split-dependent tilt seen in the single-cutoff runs, not a skill to rely on.

## Leak check on time left (corrected Dec 3 2026)

The first version of this check compared "days left alone" with a leave-one-family-out base rate and found a small gain. That comparison was flawed: the days-left model was shrunk to a flat 50%, and a flat 50% beats a held-out base rate on its own. Compared properly against a constant-only model with the same penalty search, days left adds nothing (usable set: +.0002 worse, all events: +.0002 worse). So time to the decisive bound does not leak the outcome in a way these models can use. Step 2 (`../multi_checkpoint_step2/`) also reruns the horizon models with time to the scheduled deadline instead, with the same conclusion.

## What this means

The crowd price and its path carry no correction that transfers across families. If the checkpoint data holds an edge, it is in what the timelines say. Next: step 2 (hard numbers extracted from timeline entries, such as poll margins, race ratings and official-release prints against thresholds) added to the `path_no_horizon` model, then step 3 (frozen-embedding probe).
