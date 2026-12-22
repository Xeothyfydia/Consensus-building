# SpaceX launch count in 2025

**Historical sensitivity only.** Keep this question separate from tests of unseen companies or operating series. It has a distinct 2025 annual target. The simple verification train and test splits already include October and August 2026 SpaceX launch counts respectively. Other questions concern a Starship flight and an IPO. The five checkpoints also predate much of the existing training data, creating risk of historical exposure. The parent and annual 2025 question were absent from the three verification splits, full and pilot checkpoints, original extension pool and current research inventory.

## Measurements

Every observation is a cumulative count of Falcon 9 launches since January 1, as reported by Space.com. The contract asks about all SpaceX launches. Falcon 9 counts cover only part of that activity. Market inclusion rules for other flights need separate verification. Never add the cumulative readings together.

| Checkpoint | Quote | Bid / ask | Newly reported counts | Last report |
|---|---|---|---|---|
| Jul 14 | Jul 13 | .86 / .87 | 26, 51, 55, 60, 64, 73 | Jun 13 |
| Aug 18 | Aug 17 | .80 / .86 | 88, 94, 99 | Aug 14 |
| Sep 23 | Sep 22 | .74 / .79 | 107, 109, 117 | Sep 18 |
| Oct 29 | Oct 28 | .86 / .91 | 123, 130, 133 | Oct 22 |
| Dec 4 | Dec 3 | .94 / .97 | 141, 144, 150 | Nov 22 |

All dates are UTC in 2025. The 18 observations are a selected sample from the publisher’s monthly archives, with gaps, especially before the first checkpoint. The source is a single publication. Cumulative numbers are taken as reported. An April 13 article with conflicting counts was omitted. The builder checks that each cited article gives the selected annual count and verifies the date from publication and modification metadata. Availability starts at midnight UTC after the later timestamp. Each update adds three articles after the previous checkpoint. Each still qualifies with an additional 24-hour delay. Page captures obtained later can contain current navigation or recommendations. Only the checkpoint input fields are intended as prompts.

## Replay and scope

Run `python -B build.py` from this directory, then `python -B ../audit_extensions.py`. The source manifest links publication dates and counts to article URLs. Hashes cover uncompressed HTML. Run `python -B screen_new.py` with workspace helpers to repeat placement offline from the cached daily candles and filtered parent metadata. The historical query used the first page with a limit of 1,000. The parent snapshot retains identifying fields, rules and times for finalized contracts with positive volume and duration of at least 42 days. The 80 threshold failed the original placement screen. Among the other six the 160 threshold had the middle midpoint nearest 0.5, at 0.765.

The exploratory search also considered quarterly Tesla production and Coinbase volume. Comparable weekly vehicle data and the exchange volume endpoint proved inaccessible. This targeted search does not establish exhaustion of corporate markets.
