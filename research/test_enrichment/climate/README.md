# NOAA October 2026 global temperature record

A single binary parent from the Kalshi climate screen, selected as the latest qualifying KXHMONTH observation month with a complete pre-month-end sequence. Its question and rules are normalized from market.json and the [venue terms](https://assets.kalshi.com/contract_terms/HMONTH.pdf). Kalshi metadata lists a November close. The contractual last trading day is October 31. The original screen uses metadata close for placement, then removes the November checkpoint. This preserves the 42-day metadata-window criterion but actual open-to-month-end time is only 34 days. Exclude if the criterion is instead defined by contractual trading time.

The October global temperature record has a different underlying series and resolution from the existing hurricane count, Arizona drought classification and Arctic minimum. Related monthly temperature bands and other record months were withheld as one family. build.py checks the baseline splits and all 17 previous parents. Distinct underlying measures can still share weather drivers. No settlement data enters the packet.

## Reproduction

Run `python -B build.py` here with Python 3.11+, NumPy and libnetcdf. It downloads roughly 130 MB. The pinned market screen output and daily closes are local. The candle URL and canonical JSON SHA-256 are in events.jsonl. The source screen used the repository checkpoint fractions at 10%, 30%, 50%, 70%, 90% of the window ending one day before the bound. The four usable closes are at most one day old and have YES spreads of 0.09, 0.01, 0.02 and 0.01. Checkpoints have 5, 7, 9 and 12 visible entries.

Credit NOAA Coral Reef Watch, operational daily 5 km SST anomaly v3.1. listing.html contains only the relevant rows from the [NOAA archive](https://www.star.nesdis.noaa.gov/pub/sod/mecb/crw/data/5km/v3.1_op/nc/v1.0/daily/ssta/2026/). Each row uses noon UTC on the day following the later of archive last-modified date and netCDF date_issued. The October 16 file was issued October 19 after the quote and enters only the final checkpoint.

Calculations use cosine latitude weights, valid cells only, and the native scale factor. The Niño 3.4 box spans 5°S–5°N and 170°W–120°W. These sampled daily marine anomalies provide partial context. They omit land temperatures and do not establish the NOAA monthly global record or its historical threshold. Global changes between samples are small. The larger movement occurs in the equatorial Pacific. The two aggregates share a data source.
