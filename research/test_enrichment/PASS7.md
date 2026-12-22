# Seventh blind candidate review

The [question review](review7/README.md) covers the original 14 proposed additions. Seven are provisionally distinct, five warrant separate analysis, and two remain on hold. The new pool has 17 candidate questions, 74 checkpoints, 57 updates and 237 timeline entries. These are research candidates outside the locked test. The count of questions overstates independence.

| New question | Checkpoints | Visible facts over time | Use |
|---|---:|---|---|
| Florida AAA regular gasoline above $4.50 by year end | 5 | 5, 6, 8, 10, 11 | One state fuel candidate |
| New York AAA regular gasoline above $4.60 by year end | 5 | 6, 8, 10, 12, 14 | Geographic sensitivity only |
| Russia February unemployment above 2.1% | 4 | 6, 9, 11, 13 | One additional country, group with other labour questions in sensitivity analysis |

The 11 new updates each add at least one dated item even under an additional 24-hour availability delay. Florida and New York share US fuel shocks and show direct regional observations. Weekly samples cannot rule out earlier daily threshold crossings. Verify prior crossings before admission. The Russian series includes seasonally adjusted statistics and indirect indicators, with a 92-hour-old last quote. Verify the contract's adjustment basis. The state contracts closed before year end. Retrospective selection can depend on closing dates. Keep all metadata and future prices out of inputs.

[Transition audit](transition7.csv) measures added entries, previously unseen file hashes, entries with recorded availability bounds later than the prior checkpoint, a digit screen and timing sensitivity. A bound does not establish exact publication time. Digits can be dates or context. Neither proves a new comparable measurement. Of 57 updates, 56 have a later availability bound, 55 also contain digits in such entries and 53 retain an update under the extra delay. The March 29 federal employment update adds only older material. Multiple weekly mortgage readings share a source file. Japan's final update is qualitative.

Run python -B audit7.py with Python 3.11+ and Poppler to replay the new sources, check quotes and repeat the 14-question review. Run python -B transition7.py to regenerate the timing ledger and python -B blind.py to verify the frozen inputs with the source history available. See [energy](energy7/README.md) and [labour](labor7/README.md) for source limitations. No new predictions or scores.
