# Where hard numbers helped most and least (Dec 3 2026)

All 550 hard-number rows from rounds 1 to 3 (118 events, 93 families), blinded Claude forecasts with hard numbers
vs the crowd. Event-weighted Brier difference (negative = hard numbers better), 95% family bootstrap and share of
resamples where hard numbers win. Script: `breakdown.py`, numbers in `breakdown.json`. **These slices were chosen
after the scores were known, so they describe where the gain came from; they are not new evidence.**

Overall: crowd .2168, hard numbers .2021, **-.0148 [-.0251, -.0055], 100%**. Of 283 moves of 2+ points, 188 (66%)
went the right way. 76 events improved, 33 got worse, 9 unchanged.

## By topic

| Topic | Rows / events | Crowd | Hard numbers | Difference | Moves right |
|---|---|---|---|---|---|
| Company reported figures (deliveries, users, trips, data centers) | 55 / 11 | .3328 | .2681 | **-.0648** [-.1370, -.0125], 100% | 23 of 28 |
| Political counts (discharge petition, House seats, Ukraine) | 20 / 4 | .2039 | .1545 | -.0494 [-.1696, +.0064], 96% | 7 of 9 |
| AI benchmarks (LMArena leader, METR horizon) | 19 / 4 | .3317 | .3121 | -.0195 [-.0615, +.0135], 86% | 7 of 11 |
| Fed rate decisions | 63 / 13 | .1792 | .1678 | -.0114 (one family, no interval) | 25 of 35 |
| US macro releases (CPI, PCE, payrolls, unemployment, GDP) | 119 / 28 | .2752 | .2651 | -.0100 [-.0278, +.0080], 87% | 35 of 55 |
| Other central banks (ECB, BoE, BoC, Brazil, Mexico, Russia, Korea, ...) | 213 / 45 | .1521 | .1436 | -.0086 [-.0192, +.0028], 93% | 74 of 111 |
| Market prices (oil, gasoline, gold, silver, Nvidia, Solana) | 46 / 10 | .2163 | .2176 | +.0013 [-.0119, +.0171], 45% | 14 of 27 |
| Government statistics (measles, ICE removals, FAIR Plan) | 15 / 3 | .2463 | .2622 | +.0159 [-.0650, +.1126], 36% | 3 of 7 |

## By crowd price

| Crowd | Rows | Difference | Moves right |
|---|---|---|---|
| under 10% | 46 | -.0043 [-.0110, +.0006], 95% | 9 of 11 |
| 10-30% | 78 | -.0167 [-.0388, +.0035], 95% | 23 of 39 |
| 30-70% | 216 | **-.0267** [-.0384, -.0145], 100% | 104 of 144 |
| 70-90% | 139 | -.0157 [-.0333, -.0015], 98% | 49 of 74 |
| over 90% | 71 | **+.0181** [+.0007, +.0548], 0% | 3 of 15 |

By checkpoint position: first -.0087 (86%), middle -.0184 (100%), last -.0130 (100%).

## Best and worst events

Best: CoreWeave >55 data centers in Q3 (crowd 72% on average, hard numbers 46%, No), Spotify >790M users in Q3
(71% vs 52%, No; the company had guided to 788M), Epstein discharge petition reaching 218 (39% vs 56%, Yes; 216
signatures already, the missing ones absences), April core PCE >0.2% (70% vs 60%, No), July unemployment >4.1%
(83% vs 77%, No). These five events carry 54% of the net gain.

Worst: Bank of Canada +25bp hike on Oct 28 2026 (crowd 38% vs 18%, Yes; includes one row at crowd 97.5% moved to
17%), September CPI >0.4% (50% vs 40%, Yes), measles cases >=5,000 (45% vs 39%, Yes), May CPI >0.4%, WTI >$79.99
on Nov 3.

## What this means

- **Helped most:** company-reported figures with guidance or a clear quarterly trend, where the crowd had not lined
  up the latest report or guidance against the exact threshold; and mid-priced questions (crowd 30-70%).
- **Helped modestly:** scheduled macro prints and central-bank decisions (about -.01; consistent but each interval
  touches zero on its own).
- **Did not help:** market prices (the crowd already tracks the price; a recent close adds nothing) and noisy
  government counts (measles, removals).
- **Hurt:** overriding near-certain crowds (over 90%): only 3 of 15 moves there were right, and one Bank of Canada
  row (97.5% to 17%) alone costs a lot. Leaving crowds above 90% or below 10% untouched would have given -.0162
  [-.0262, -.0074] instead of -.0148, but that rule was found after looking, so it needs a fresh test before use.
