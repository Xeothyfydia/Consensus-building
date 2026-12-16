# Company operating and financial releases

The 21 observations in `facts.jsonl` cover seven existing event keys. Filter by the exact event key, require publication strictly before the quote and checkpoint, and allow at least 24 hours before the checkpoint. SEC submission dates come from each issuer's `https://data.sec.gov/submissions/CIK##########.json` recent filings table. The time bound is 05:00 UTC the following day, allowing for Eastern Standard Time even during daylight saving. Each URL points to the corresponding filing or earnings exhibit. Each quoted table or sentence fragment was checked after normalizing HTML entities and whitespace.

| Company | Eligible observations at successive checkpoints | Interpretation |
|---|---|---|
| Bloom Energy | 1, 1, 2, 2, 2 | Quarterly common shareholder earnings. This alone cannot establish index eligibility. |
| Rocket Lab | 1, 1, 2, 2, 2 | Company-wide R&D. Both quarterly reports cite Neutron development among the drivers of year-over-year increases. Spending does not measure launch readiness. |
| Spotify | 2, 3, 3, 3, 3 | Ad-supported users are a component of the total audience. Avoid summing them with premium subscribers. |
| NVIDIA | 1, 1, 2, 2, 3 | Quarterly GAAP earnings follow NVIDIA fiscal periods. Q4 comes from the earnings release attached to Form 8-K. |
| CoreWeave | 3, 3, 3, 3, 3 | Construction in progress from the property and equipment note measures unfinished asset costs. It cannot identify the number of sites. |
| Reddit | 2, 2, 2, 2, 2 | Prior global daily active unique averages complement the baseline Q2 disclosure. |
| Uber | 6, 6, 6, 6, 6 | The annual filing explicitly identifies its monthly active consumer figure as the fourth-quarter figure. Quarterly trip comparisons omit the annual total. |

Only the first four series change during their checkpoint windows. The remaining series supply historical context. The review excluded unrelated debt offerings, buybacks and personnel changes. It did not attempt to infer current engagement from those events.
