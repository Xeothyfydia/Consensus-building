# 2026 Eastern Pacific named storms

All eight captured positive-volume contracts in KXNAMEDSTORM-26DEC01EPACTOT met the time and quote requirements. The 20-storm contract had the midpoint closest to one half at its middle checkpoint. The contract asks for **more than** 20, so reaching 20 in the observation record does not by itself settle the question. The Eastern Pacific count includes named tropical storms as well as hurricanes. The earlier extension asks about hurricanes in the Atlantic. These are different targets, although climate drivers such as ENSO can relate basin activity.

| Checkpoint | Native quote | Visible advisories | Distinct named systems observed |
|---|---|---:|---:|
| June 21 | June 19 | 6 | 3 |
| July 26 | July 24 | 12 | 6 |
| August 31 | August 30 | 21 | 12 |
| October 6 | October 1 | 31 | 17 |
| November 11 | November 5 | 38 | 20 |

The sequence uses National Hurricane Center operational public advisories preserved by Iowa Environmental Mesonet. The five TCPEP feeds rotate across system numbers. We sort their advisories by UTC issuance and keep the initial depression when available, the first named storm or hurricane advisory observed for each EP identifier, and an observed transition to remnants for unnamed systems. Wind speeds are advisory maximum sustained winds in mph. The accumulated count increments only on a new named system. A depression that later strengthens contributes two observations and one name. EP15 and EP19 had depression and remnants reports without an observed name. EP17 first appears in the archive at advisory 2. An archive can omit bulletins. Cross-basin names and post-season reclassification can also differ from this operational tally.

The timeline shows the issuance date in the bulletin's local time. To allow reporting delay, visibility starts at noon UTC on the day after the bulletin's UTC date. It must precede the observed quote strictly and the checkpoint by at least 24 hours. The archive queries stop on November 3, before the final quote. Neither the full feed responses nor market metadata belong in prompts. Use only the checkpoint input.

## Offline replay

Run `python -B build.py` and `python -B ../audit_extensions.py` from this directory. Source hashes are over the uncompressed IEM responses in sources.txt. The .meta files retain six Kalshi metadata fields plus the listing URL. Optional `python -B screen_new.py` uses workspace helpers to recompute the eight screens from local candles. Parent separation checks include the original 17 extension parents and the full, pilot and simple verification questions.

The Central Pacific parent was withheld because systems can move between the two basins. The Arctic maximum and Arizona drought were already screened. Atlantic major hurricanes share the earlier Atlantic hurricane season. Several other series, including exoplanets and CO2, lacked usable captures or returned HTTP 429. The screen is not exhaustive. No outcome labels or model scores were used.
