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

## State facts for the non-numeric rows

Hard numbers only exist for numeric questions. To try to help the other 265 checkpoint rows, a model with web access on the user's PC gathered dated "state facts" for each row: polls, race ratings, FEC cash figures, candidate filings and withdrawals, official schedules, and diplomatic or battlefield facts. Every fact carries a publication date, and only facts published before the row's cutoff were kept (notes were always dropped). This gave 2,314 facts: 1,064 for the 123 US midterm rows and 1,250 for the 142 other rows. The same blinded setup was used (one row at a time, in date order, forecasts frozen in git before scoring). The midterm rows were run first as a pilot, then the other 142.

Brier, lower is better (`checkpoints/score_cp_state_facts.py`; full output in `checkpoints/results/cp_state_facts_all.txt` and `cp_state_facts_rest.txt`). Brackets are 95% event-clustered intervals; the percentage is the share of resamples where state facts win.

| Slice | Rows | State facts | Crowd | Difference |
|---|---|---|---|---|
| US midterms | 123 | 0.14014 | 0.13045 | +0.0097 [+0.0046, +0.0148], 0% |
| Other rows | 142 | 0.14968 | 0.15353 | −0.0039 [−0.0091, +0.0014], 93% |
| Other rows, political | 124 | 0.14786 | 0.15315 | −0.0053 [−0.0105, −0.0002], 98% (family-clustered 98%) |
| Other rows, nonpolitical | 18 | 0.16221 | 0.15616 | +0.0060, 33% |
| All 265 | 265 | 0.14525 | 0.14282 | +0.0024, 10% |

Over all 349 rows:

| Rule | Brier | vs crowd | vs hard numbers else crowd |
|---|---|---|---|
| Crowd | 0.17304 | | |
| Hard numbers where present, else crowd | 0.16345 | −0.0096, 100% | |
| State facts on all 265 rows, hard numbers on numeric rows, else crowd | 0.16530 | −0.0077, 97% | +0.0018, 10% |
| State facts on the 142 non-midterm rows only, hard numbers, else crowd | 0.16188 | −0.0112, 100% | −0.0016 [−0.0037, +0.0006], 93% |

What this shows:

- On the midterms, state facts clearly hurt. Ratings, partisan lean and cash pushed forecasters toward Republicans in a year that broke Democratic. 33 Republican-ward moves cost +0.034 each; only 40 of 77 moves pointed toward the outcome.
- On the other 142 rows, state facts beat the crowd modestly (93%), and on the 124 political rows among them the interval just excludes zero. 55 of 75 moves pointed toward the outcome. The gain is spread across Brazil (32 rows, −0.0066), Canada (15, −0.0105) and US monetary policy (9, −0.0116); Russia–Ukraine and Iran–Israel are flat.
- Adding the non-midterm state facts to the hard-numbers rule gives the best Brier on the checkpoint set so far (0.16188), but its edge over hard numbers alone is not significant (93%).

Caveats:

- The gain on the 124 political rows is fragile. Dropping the single best row cuts it from −0.0053 to −0.0040; dropping the best 10 removes it (+0.0003). The largest single gain is one row (k238, "no one leaves the Trump Cabinet before 2027").
- By split, the gain is −0.0083 on 54 validation-event rows, −0.0049 on 34 train rows and only −0.0012 on 36 test rows.
- Leaving the midterms out is a choice made after seeing the pilot. The 142-row arm was run and frozen separately, but "use state facts except on midterms" has not been tested on fresh rows.
- Several slices were checked, so the one interval that excludes zero should be read with that in mind.
- Facts were gathered by a model with web access. FEC's API hit a rate limit, so most cash figures come from Wikipedia tables citing FEC. Rating dates are often table "as of" dates, and some poll release dates are upper bounds.

Verdict: state facts do not help on midterm races and should not be used there. Outside the midterms they show a small, fragile gain on political questions that is worth retesting on fresh rows before relying on it.

### Retest on fresh rows

To check whether the non-midterm gain holds, 145 fresh rows were picked and the pass rule was written down before any facts were gathered (`checkpoints/select_fresh_checkpoints.py`). For each of the 142 non-midterm, non-numeric events, one other checkpoint was drawn at random (seed 11): at least 5 timeline entries, at least 14 days from the checkpoint used before, and for validation and test events at least 7 days from the original 250-question cutoff. That gave 135 rows; 10 more came from non-midterm, non-numeric events never used before. Facts were gathered the same way (1,092 facts) and forecasters ran blind, one row at a time in date order, with forecasts frozen in git (`checkpoints/forecasts/state_facts_fresh.jsonl`) before scoring.

Pass rule, fixed in advance: state facts beat the crowd on all 145 rows with the event-clustered 95% interval below zero. Secondary: the same on the political rows.

Brier, lower is better (`checkpoints/score_cp_fresh.py`; full output in `checkpoints/results/cp_state_facts_fresh.txt`):

| Slice | Rows | State facts | Crowd | Difference |
|---|---|---|---|---|
| **All fresh rows (primary)** | 145 | 0.14374 | 0.14870 | −0.0050 [−0.0108, +0.0003], 97% (family-clustered 97%) |
| Political (secondary) | 123 | 0.13917 | 0.14222 | −0.0030 [−0.0080, +0.0018], 89% |
| Nonpolitical | 22 | 0.16928 | 0.18497 | −0.0157 [−0.0431, +0.0027], 94% |
| Train-split events | 51 | 0.11780 | 0.12693 | −0.0091 [−0.0169, −0.0025], 100% |
| Validation-split events | 49 | 0.17028 | 0.17425 | −0.0040, 84% |
| Test-split events | 45 | 0.14425 | 0.14557 | −0.0013, 54% |
| New date, same event | 135 | 0.14957 | 0.15227 | −0.0027 [−0.0074, +0.0019], 88% |
| New event | 10 | 0.06509 | 0.10057 | −0.0355, 100% |
| Rows moved by 0.05 or more | 30 | 0.09481 | 0.11667 | −0.0219 [−0.0460, −0.0002], 98% |

Forecasters kept the crowd price on 74 rows, moved up on 35 and down on 36 (mean move 0.026). 51 of the 71 moves pointed toward the outcome. By family: Iran–Israel −0.0115 (18 rows), US monetary policy −0.0039 (9), Russia–Ukraine −0.0036 (19), Canada −0.0026 (15), Brazil +0.0023 (26), Germany +0.0021 (5).

Robustness: dropping the single best row cuts the gain to −0.0032, dropping the best 5 to −0.0006, and dropping the best 10 turns it positive (+0.0013).

Pooled with the first 142 rows (287 rows, 152 events; descriptive only, since most events appear in both sets): −0.0044 [−0.0087, −0.0003], 98%; political 247 rows −0.0042, 98%.

Caveats:

- Some poll dates are the date of the Wikipedia revision that first listed the poll, not the poll's release date. A few reused facts cite a Wikipedia revision dated after the cutoff although the fact itself is dated before it (f011, f020, f054, f110).
- f076 includes the first-round count published on election night, before the cutoff.
- Facts for f007, f035 and f132 depend on how the question is read. Nine rows have only a few thin facts.

Verdict: the pre-registered test narrowly missed. State facts again came out slightly better than the crowd (97% of resamples), so the direction held, but the interval touches zero. The political gain seen in the first run did not hold up on fresh rows (89%, interval well across zero), and the gain sits in a handful of rows and is close to zero on test-split events. State facts outside the midterms are at best a small help and are not strong enough to rely on or to feed the teacher model.

## Cheap model-free rules

Two rules that need no new gathering were tested on top of the existing forecasts and prices (`checkpoints/score_cheap_rules.py`, `checkpoints/results/cp_cheap_rules.txt`).

**Trust only big moves.** A state-facts move smaller than a threshold T is reset to the crowd price. T was picked on the first 142 rows and checked on the 145 fresh rows, and the other way round. Both times the best threshold was T = 0, so keeping every move is best. Small moves are not where state facts lose.

**Make linked markets add up.** For a target in a mutually exclusive group (same-event siblings on Kalshi or Polymarket), the crowd price is divided by the sum of the group's prices at the crowd time.

- On the 349 checkpoint rows, the version chosen in advance (only groups summing to 0.80–1.25) did nothing: −0.0003, 68%. Dividing by any sum gave −0.0019 [−0.0037, −0.0002], 99%, driven by 8 rows with sums of 1.3 to 2.6.
- That second version was then pre-registered and retested on every other multi-checkpoint row: 1,482 rows, 357 events, sibling prices fetched and forecasts frozen (`checkpoints/forecasts/rescale_all.jsonl`) before labels were read (`checkpoints/score_rescale_all.py`, `checkpoints/results/cp_rescale_all.txt`).
- Result: +0.00045 [−0.0016, +0.0027], better in 34% of resamples. On the 15 rows with sums above 1.3 it hurt (+0.033). The shrink-only version was also flat (+0.0003).

Verdict: neither rule helps. The earlier rescaling hint was noise from a few rows. Linked-market prices are already consistent enough that forcing them to add up adds nothing.

**Where state facts help (descriptive, 287 rows pooled, not a test).** The gain sits on uncertain prices: crowd 0.3–0.7 gave −0.0096 (96%) and 0.7–0.9 gave −0.0074 (88%). Near-certain prices gained nothing, and below 0.1 state facts slightly hurt (+0.0017, pushing long shots up). The last checkpoint before resolution gained nothing (+0.0017); the first four gained −0.002 to −0.011. If facts are gathered selectively, mid-priced rows before the final checkpoint are where they pay off. This would need a fresh test before being used as a rule.

## Targeted state facts on a third fresh set

The descriptive finding above (state facts gain on mid-priced rows before the final checkpoint) was turned into a pre-registered test on new rows (`checkpoints/select_third_checkpoints.py`). Every unused checkpoint of a non-midterm, non-numeric event was eligible if it had 5+ timeline entries, a crowd price between 0.10 and 0.90, was not the event's last checkpoint, and was at least 14 days from any checkpoint of that event used before (7 days from the original 250-question cutoff for validation and test events). At most 2 rows per event were drawn (seed 11): 117 rows, 74 events. Facts were gathered on the user's PC (917 facts; none failed the leak filter, and a second scan removed two notes that mentioned later events). Forecasters ran blind, one row at a time, and forecasts were frozen in git (`checkpoints/forecasts/state_facts_third.jsonl`) before scoring (`checkpoints/score_cp_third.py`, output in `checkpoints/results/cp_state_facts_third.txt`).

Pass rule, fixed in advance: state facts beat the crowd on all 117 rows with the event-clustered 95% interval below zero.

| Slice | Rows | State facts | Crowd | Difference |
|---|---|---|---|---|
| **All rows (primary)** | 117 | 0.17892 | 0.18727 | **−0.0083 [−0.0162, −0.0002], 98%** (family-clustered [−0.0193, +0.0016], 94%) |
| Political (secondary) | 94 | 0.16141 | 0.17232 | −0.0109 [−0.0189, −0.0027], 99% (family-clustered 97%) |
| Nonpolitical | 23 | 0.25050 | 0.24835 | +0.0022, 43% |
| Train-split events | 45 | 0.21231 | 0.21239 | −0.0001, 51% |
| Validation-split events | 34 | 0.18703 | 0.19808 | −0.0110, 92% |
| Test-split events | 38 | 0.13214 | 0.14785 | −0.0157 [−0.0275, −0.0031], 99% |
| Crowd 0.3–0.9 | 86 | 0.19661 | 0.20646 | −0.0099, 97% |
| Rows moved off the crowd | 55 | 0.16934 | 0.18709 | −0.0177, 98% |

Forecasters kept the crowd on 62 rows, moved up on 27 and down on 28 (mean move 0.031); 40 of 55 moves pointed toward the outcome. By family: Canada −0.0358 (19 rows), Iran–Israel −0.0214 (11), Russia–Ukraine −0.0022 (14), Brazil +0.0021 (19), US monetary policy +0.0085 (13). Dropping the best 1, 3, 5 and 10 rows leaves −0.0073, −0.0055, −0.0040 and −0.0008.

Pooled with the two earlier non-midterm sets (404 rows, 152 events; descriptive, events repeat): −0.0056 [−0.0100, −0.0012], 99%; political 341 rows −0.0060 [−0.0103, −0.0017], 100%.

Verdict: the pre-registered test passed, narrowly. Targeted at mid-priced rows before the final checkpoint, state facts beat the crowd, and on political rows the gain is larger and its interval clearly excludes zero; the test-split events gained most. Caveats: the family-clustered interval still touches zero (94%), the gain comes mostly from Canada and Iran–Israel, nonpolitical rows gained nothing, and the targeting rule was chosen from the earlier sets (though it was fixed before this set was gathered). Across all three sets the direction has held every time.

## State facts on new sibling markets (fourth fresh set)

Before restarting any teacher training, the user asked for one more fresh check, on questions the project had never used: other candidates, parties, seat ranges and deadlines in the same races ("sibling markets"). The test was fixed in advance (`checkpoints/select_sibling_checkpoints.py`, `checkpoints/score_cp_sibling.py`, commit 9bb77e5) before any fact was gathered or any label read. Rows: every resolved Polymarket market with at least $10k volume in a gamma event that holds a non-midterm political dataset event, not itself a dataset event, not numeric; one checkpoint per market on a random day with a daily price between 0.10 and 0.90, at least 1 day after opening and 7 days before close; at most 4 markets per parent event and 20 per family (seed 11). That gave 122 rows in 56 parent events. The input reuses the parent's latest earlier timeline where one exists (68 rows). Facts were gathered on the user's PC (874 facts, none failed the date filter). A second scan found 21 sources citing Wikipedia revisions dated after the cutoff (the facts themselves were older); those dates were stripped from the source text (`--strip-late-source-dates`). Forecasters ran blind, one row at a time; forecasts were frozen in git (`checkpoints/forecasts/state_facts_sib.jsonl`, commit 782a67a) before scoring. Output: `checkpoints/results/cp_state_facts_sib.txt`.

Pass rule, fixed in advance: state facts beat the crowd on all 122 rows with the 95% interval clustered by parent event below zero.

| Slice | Rows | State facts | Crowd | Difference |
|---|---|---|---|---|
| **All rows (primary)** | 122 | 0.06942 | 0.08093 | **−0.0115 [−0.0219, −0.0017], 99%** (family-clustered [−0.0221, −0.0002], 98%) |
| Rows with a timeline | 68 | 0.10007 | 0.09922 | +0.0008, 46% |
| Rows without a timeline | 54 | 0.03083 | 0.05790 | −0.0271 [−0.0413, −0.0151], 100% |
| Train-split families | 46 | 0.09763 | 0.09904 | −0.0014, 56% |
| Validation-split families | 49 | 0.04189 | 0.06414 | −0.0222 [−0.0415, −0.0075], 100% |
| Test-split families | 27 | 0.07132 | 0.08055 | −0.0092 [−0.0183, −0.0024], 100% |
| Crowd 0.3–0.9 | 30 | 0.14696 | 0.17851 | −0.0315 [−0.0660, −0.0026], 98% |
| Crowd 0.1–0.3 | 92 | 0.04413 | 0.04911 | −0.0050, 88% |
| Rows moved off the crowd | 68 | 0.05576 | 0.07641 | −0.0206 [−0.0373, −0.0033], 99% |

Forecasters kept the crowd on 54 rows, moved down on 60 and up on 8 (mean move 0.060). 56 of the 60 down moves pointed toward the outcome; only 2 of the 8 up moves did. Every family with 5+ rows gained: Brazil −0.0383, Germany −0.0275, Iran–Israel −0.0116, Korea −0.0071, Russia–Ukraine −0.0070, Canada −0.0060. Dropping the best 1, 3, 5 and 10 rows leaves −0.0099, −0.0069, −0.0048 and −0.0016.

Descriptive checks written after scoring (`checkpoints/score_sibling_extra.py`, `checkpoints/results/cp_state_facts_sib_extra.txt`): only 14% of these rows resolved Yes against a mean crowd of 0.24, so a plain shrink toward No could look good. It does not explain the result: crowd × 0.9, × 0.8 and × 0.7 gain −0.0019, −0.0021 and −0.0005 (none significant), and state facts beat crowd × 0.8 by −0.0094 [−0.0182, −0.0015]. Three rows (2025 events) were flagged by the forecaster as recognised; without them the result is −0.0100 [−0.0199, −0.0005].

Pooled with the three earlier non-midterm sets (526 rows; descriptive, events repeat): −0.0069 [−0.0110, −0.0028], 100%; political 463 rows −0.0075 [−0.0116, −0.0033], 100%.

Verdict: the pre-registered test passed, with both the event- and family-clustered intervals below zero, and every family gained. The gain comes mainly from facts that a long-shot candidate or option was not actually in the running (not declared, withdrawn, not tested in polls, behind by a wide margin), which the crowd still priced at 10–30%. Caveats: it is mostly downward moves (upward moves were poor, 2 of 8), it is concentrated in rows without a timeline, and it thins out after dropping the best 5–10 rows.
