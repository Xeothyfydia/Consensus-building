# Source recheck and timing sensitivity

All 236 outstanding linked rows were reviewed against their citations. The election review came first. Percentages, amounts, prices, counts and release identifiers agreed with the cited values. Seven rows remain qualified. A match records agreement with the cited source under that review's checks. It does not imply relevance, independent corroboration or a contemporaneous snapshot.

| Review | Linked rows | Matched | Partial |
|---|---:|---:|---:|
| German elections | 55 | 55 | 0 |
| Canadian elections | 54 | 52 | 2 |
| Additional polls | 34 | 29 | 5 |
| Company disclosures | 21 | 21 | 0 |
| Markets | 24 | 24 | 0 |
| Technology | 48 | 48 | 0 |
| Total | 236 | 229 | 7 |

These rows cover 208 distinct observations using the project's URL, period, series and value key. Together with the 196 earlier rows this accounts for 432 links to 376 distinct observations. Earlier checks record value matches and retain their individual caveats. Their protocols differed, so a combined match count cannot be read as uniform historical certification.

## Qualifications

* elections lines 72 and 73. Toronto's July report gives Chow 49% and Bradford 40%. The introduction includes leaning voters. The detailed sentence and table specify decided voters. Use the percentages with a population qualification. Each entered three checkpoints. No correction to the quoted values is warranted.
* polls2 line 3. The March Novus report shows 32.7% in both copies. The cited PDF was modified after the assigned availability bound. The earlier version and the revised copy both predate the first eligible April checkpoint by their metadata.
* polls2 lines 20, 22, 25 and 28. Four Victorian poll posts were edited after their assigned bounds. Only line 25 has a recorded edit later than the first eligible quote. The 27% figure is also in the URL. It is unknown what the edit changed.

## Reproduction and strict timing diagnostic

From the parent directory run python -B verification6/reconcile.py and python -B check_coverage.py with assertions enabled. The ledger matches the archived reviews to the one-based source rows, checks the exact join for each observation under the original cutoff rules and fingerprints the facts. For online reproduction use the individual review directories. Do not replace the locked data or modify it based on eventual scores.

The edit check substitutes the recorded document modification time whenever later than the original availability bound, retaining strict pre-quote visibility and a 24-hour checkpoint lag. It covers 111 linked rows with extracted edit metadata across Canadian, US, international and other polls. A total of 23 timestamps exceed the bound. Only 12 fact-to-checkpoint links across 11 distinct checkpoints would be withheld under this convention. One is an excluded first checkpoint and ten belong to prior baseline families, eight on the full route and two on the removed route. None are in the 149 primary rows. These are direct joins only, without recomputing a later checkpoint's routing. Lack of an observed edit cannot establish historical availability. This is a stress test, not a finding of leakage. The seven partial decisions and the edit diagnostic address different questions and must not be added together.
