# Historical market calibration

## What to use at forecast time

Start with the checkpoint's quoted probability of Yes. A favorite's lead alone gives no empirical reason here to increase its probability. Evaluate dated information against the exact contract before adjusting. The current training screen supports leaving a blanket favorite adjustment disabled.

## How CodexProphet implemented this

The ProphetHacks account describes two distinct resources. Category skill files guided evidence gathering and flagged domain-specific traps. For Learnings.md, the team analyzed thousands of resolved Kalshi markets, checking underconfidence and overconfidence by category and time before close. They backtested small directional changes from the quoted probability using Brier score and distilled statistically meaningful historical patterns into a file the agent consulted during forecasting. Their reported +0.0369 edge applies to the whole system over the evaluation period. The article does not isolate the contribution of the file. [ProphetHacks, “Calibration from history,” Figure 3](https://www.prophetarena.co/research/prophethacks)

## First training screen

From the frozen training-quality export, exclude the ten checkpoint IDs listed for strict family holdout. The remaining 2,061 checkpoints cover 426 events in 184 families. Join the binary Yes resolution by event key. For each quoted probability above 0.5 add 0.02, below 0.5 subtract 0.02, leave ties unchanged, and clip to [0,1]. Gain is crowd Brier minus adjusted Brier. Equal-family weighting first averages checkpoint gains within each family.

| Training slice | Checkpoints | Families | Checkpoint gain | Equal-family gain |
|---|---:|---:|---:|---:|
| All | 2,061 | 184 | −0.00128 | −0.00242 |
| Political | 1,242 | 50 | −0.00064 | −0.00143 |
| Nonpolitical | 819 | 134 | −0.00225 | −0.00279 |

This descriptive screen provides no positive evidence for routinely sharpening the crowd. It does not establish an edge for the opposite adjustment.

## How a conditional rule earns a place

Record the domain, time to scheduled close as known at the quote, direction, adjustment size, event and family support, and paired Brier gain. Evaluate a candidate on later quotes using only outcomes already public before those quotes and holding entire event families apart. Compare against the unchanged crowd under checkpoint and equal-family weighting with family-bootstrap intervals. Freeze the resulting file before comparing otherwise identical teacher prompts with and without it. The horizon-specific and forward tests are pending.

## Calibration by market characteristics

At each checkpoint, identify what resolves the contract and how confident the market is. Use the project's eight subject categories and three bands for the more likely side's quoted probability (50% to under 70%, 70% to under 90%, and 90% through 100%). A single election and its repeated quotes retain their family membership for uncertainty estimates. All 2,061 eligible checkpoints mapped to a category.

The table shows the change in Brier when moving two percentage points toward 50%, stopping at 50%. Positive gain favors that adjustment. Each interval resamples whole families 10,000 times and applies to the equal-family gain.

| Category | Checkpoints | Families | Checkpoint gain | Equal-family gain | 95% interval |
|---|---:|---:|---:|---:|---:|
| Central banks | 347 | 52 | −.00204 | −.00221 | −.00511 to +.00102 |
| Companies and technology | 225 | 45 | +.00336 | +.00364 | −.00010 to +.00750 |
| Culture and awards | 85 | 9 | +.00033 | +.00106 | −.00420 to +.00697 |
| Elections | 975 | 26 | +.00021 | +.00014 | −.00473 to +.00509 |
| Geopolitics | 181 | 7 | −.00367 | −.00064 | −.00694 to +.01015 |
| Government and politics | 71 | 14 | +.00256 | +.00060 | −.00366 to +.00575 |
| Macroeconomic data | 126 | 21 | +.00828 | +.00880 | +.00234 to +.01549 |
| Markets and commodities | 51 | 10 | +.00437 | +.00497 | −.00095 to +.01080 |

**Candidate for a forward test.** On macroeconomic data releases, compare the crowd with a forecast two points closer to 50%. A quoted 80% becomes 78%, and 20% becomes 22%. Elections supplied nearly half the checkpoints but showed little average benefit from this adjustment. Central bank decisions had a different pattern from macroeconomic releases, so keep the two categories distinct.

This exploratory screen compares multiple slices and both adjustment directions. Its intervals are pointwise, and a band represented by one family cannot estimate between-family uncertainty. Use the crowd as the calibration default pending a time-ordered replication on separate families. The category-only candidate is simpler to test than selecting the best-performing confidence band afterward. [Results for each category, confidence band and direction](experiments/category_calibration/screen.csv) · [Reproduction script](experiments/category_calibration/screen.py)

## Macroeconomic validation decision

Keep the two-point softening rule out of the 27B prompt. Across all 79 validation checkpoints in seven separate macro families, it raised checkpoint Brier from 0.14941 to 0.15349 and equal-family Brier from 0.15863 to 0.16117.

For the chronological comparison, require both the checkpoint and its crowd quote to follow the latest discovery-set macro checkpoint (October 31, 2026, 00:00 UTC). Only Japan GDP on November 6 qualified. The quote was 26% Yes, the rule gave 28%, and the outcome was No. Brier rose from 0.06760 to 0.07840. The November 2 UK GDP checkpoint carried an October 30 quote. One qualifying family cannot support a family-level uncertainty estimate. This ordering uses checkpoint dates; it does not establish that all discovery outcomes were already public at the later quote. [Reproduction script](experiments/category_calibration/later_macro.py)

## Separate-family validation of the remaining seven categories

Retain the quoted probability as the default when category membership is the only reason to move it. We applied the direction with the higher category-wide equal-family training gain from the original screen, keeping the adjustment at two points. For geopolitics both training directions had negative equal-family gain, so sharpening was exploratory. We compared both forecasts on identical quotes, excluding discovery families and events. The resulting 420 validation checkpoints span 26 families. This tests transfer across families within the existing validation period.

Central banks showed a positive average under both weightings. Sharpening gained 0.00030 per checkpoint and 0.00408 per family across 30 quotes. Two of three families improved. Omitting any single family left a positive equal-family gain, but the family-bootstrap 95% interval spanned −0.00348 to +0.01112. Keep it as a candidate for additional independent central-bank decisions. Election softening gained 0.00258 per checkpoint and lost 0.00246 per family. The other five categories lost under both weightings. None supports adding a category-based probability shift to the teacher prompt. [All category results and sensitivity checks](experiments/category_calibration/validation.csv) · [Scoring script](experiments/category_calibration/validate_categories.py)

## External replication on Federal Reserve meetings

We screened Kalshi's historical FED series across all months of 2024 and 2025. The 149 settled upper-bound threshold markets supplied 47 checkpoint quotes across 16 distinct meetings outside the category discovery and validation families. At 7, 14 and 28 days before market close, use a completed daily candle within the preceding 24 hours with positive trading volume and a closing bid–ask spread of at most ten points. Select one threshold per meeting and horizon by midpoint closest to 50%, breaking ties by ticker. Use the Yes midpoint for both forecasts and Kalshi's final settlement for scoring.

| Weighting | Crowd Brier | Two points away from 50% | Gain | 95% meeting-bootstrap interval |
|---|---:|---:|---:|---:|
| Checkpoint | .05481 | .05360 | +.00121 | −.00386 to +.00459 |
| Meeting | .05369 | .05250 | +.00120 | −.00376 to +.00453 |

Sharpening helped at 15 of 16 meetings. Its September 2024 loss of .03113 Brier per checkpoint was large relative to the typical gain. The positive average replicates on this historical sample, but both intervals include zero. These meetings share one institution and policy cycle. Keep the rule as a research candidate pending evidence across additional banks and policy cycles. [Archived quotes and settlements](experiments/category_calibration/fed_archive.csv) · [Collection](experiments/category_calibration/fed_archive.py) · [Paired scoring](experiments/category_calibration/score_fed_archive.py)

## Non-Fed central-bank replication

We applied the frozen Fed quote-selection and two-point sharpening rules to Bank of England and European Central Bank threshold markets from 2023–2025, outside the training and validation meeting families. Of 53 settled above-threshold contracts screened, nine checkpoint quotes from seven meetings passed. Sparse trading limits the sample. The pooled checkpoint Brier fell from .136203 to .135042 (gain +.001161, 95% meeting-bootstrap interval −.008192 to +.007733). With equal meeting weights it fell from .172750 to .172016 (gain +.000734, interval −.010475 to +.008889).

| Subset | Quotes / meetings | Checkpoint gain | Meeting gain |
|---|---:|---:|---:|
| ECB | 7 / 5 | +.004918 | +.005822 |
| Bank of England | 2 / 2 | −.011987 | −.011987 |
| 2023 tightening (ECB) | 3 / 2 | +.007342 | +.009606 |
| 2024 transition and easing (both banks) | 4 / 4 | −.004144 | −.004144 |
| September 2025 pause (ECB) | 2 / 1 | +.002500 | +.002500 |

The gain changes sign across banks and periods. The year groups describe historical phases; bank composition differs across phases. Keep the crowd baseline when central-bank category alone would trigger the adjustment. [Quotes and settlements](experiments/category_calibration/nonfed_archive.csv) · [Collector](experiments/category_calibration/nonfed_archive.py) · [Scoring](experiments/category_calibration/score_nonfed.py)

## ECB and BoE within policy cycles

Five additional meetings qualified beyond the seven in the preceding replication: November 2024 and December 2025 BoE, December 2025 ECB, and the May and September 2023 BoE decisions on Manifold. The expanded pre-2026 Kalshi sample uses 1-, 3-, 7-, 14- and 28-day horizons, adding the first two to address sparse trading. The two December 2025 decision series include directional contracts. Select among eligible contracts by proximity to 50% before settlement. Manifold supplies separate play-money hike probabilities from trades in the prior 24 hours, with no bid–ask spread test.

Classify each quote from the most recent effective policy-rate change strictly before its date. A hike denotes tightening, a cut denotes easing, and more than 183 days since the change denotes a pause. A meeting can straddle the pause boundary across horizons. This rule describes recent policy history rather than predicting the next decision. [BoE rate history](https://www.bankofengland.co.uk/boeapps/database/Bank-Rate.asp) · [ECB key rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html)

Easing gains were positive for both institutions, with two BoE and three ECB meetings. Tightening gains were positive for the ECB on Kalshi and negative for the BoE on Manifold. The tightening comparison confounds institution and venue. Restricting Kalshi to the original horizons left just one BoE easing meeting. These small samples support retaining the crowd baseline pending broader replication. [Scores, including original-horizon sensitivity](experiments/category_calibration/cycle_scores.csv) · [Kalshi observations](experiments/category_calibration/bank_cycles.csv)
