# Rocket Lab launch count

One blind candidate, five checkpoints and four updates. All seven captured contracts passed the market screen. The midpoint closest to 0.5 at the middle checkpoint was 0.495 for the strict above-seven threshold. Quotes retain the daily YES midpoint. The final ask touches 1.00. Use only checkpoint input for forecasting. Later prices, close times and checkpoint counts can leak information.

| 2026 checkpoint | Quote day UTC | Reports visible | Latest cumulative Electron launches |
|---|---|---:|---:|
| July 13 | July 12 | 5 | 91 |
| August 10 | August 9 | 6 | 92 |
| September 7 | September 5 | 7 | 93 |
| October 5 | October 4 | 11 | 97 |
| November 1 | October 31 | 12 | 98 |

The company reports a cumulative flight count. The market covers company launches after June 29 at 4 p.m. ET across vehicles. Electron is a proxy. The increase since the last June report reaches seven in the final packet. This does not establish more than seven launches. Flight 98's report dated October 23 mentions October 21 in the body. Only its report date and flight count are used. The [mission list](https://rocketlabcorp.com/missions/launches/) provided a retrospective check for prior crossings and is excluded from prompts.

## Replay

Run `python -B build.py` then `python -B ../audit_extensions.py` from this directory. Optional `python -B screen_new.py` repeats the workspace quote screen from markets.txt and cached candles. The listings were projected to six fields using `python -B find.py KXRKLBCOUNT` on the two Kalshi market routes, restricted to positive volume, 42 days open and 2026 closes before December 4. The captured listings need not include all contracts. Metadata selection depends on observed closure.

The numbered gzip files are issuer pages keyed in sources.txt. Hashes refer to decompressed HTML. The [issuer sitemap](https://rocketlabcorp.com/sitemap.xml/sitemap/SilverStripe-CMS-Model-SiteTree/2) supplies UTC modification dates because embedded HTML timestamps are malformed. Availability is 08:00 UTC the day after the later of modification and report day. March 6 corrects a dateline typo using the launch paragraph and sitemap. May 22 uses the launch date with the later June 3 edit for availability. The September 3 report is withheld until October because of its September 4 edit. Every update has a new measurement even with an extra day of delay.

## Exclusions and dependence

The same issuer appears in full and simple test for Neutron's first launch. Keep both questions in a single issuer group for sensitivity analysis. No other issuer question appeared in full, pilot or simple verification splits. Commercial launch markets can share industry shocks. This is a distinct target with limited independence. Earlier totals are sampled. Undated reports, plans, order announcements and non-launch updates were excluded. Waymo had city-specific rollout questions without a verified comparable series. Earlier AI benchmark, ranking and California robotaxi candidates had 2025 checkpoints. No labels or scores were used.
