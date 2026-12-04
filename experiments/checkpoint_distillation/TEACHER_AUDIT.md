# Review of the recovered Qwen3-4B forecasts

Selected the ten largest absolute changes from the crowd across all 210
checkpoints. Compared the published rationales with the checkpoint question,
unredacted contract rules and eligible facts. No event outcomes were opened.
This deliberately examines large moves, so it cannot estimate the prevalence
of these errors across the pilot.

| Checkpoint | Crowd → teacher | Assessment |
|---|---:|---|
| U.S. regular gasoline above $4, Aug 4 | 25% → 98% | Treats an Aug 2 quote as confirming the Nov 3 contract. |
| Bank of Korea July hike, Jun 1 | 59% → 0% | Treats a May hold as deciding a July meeting. |
| April payroll gain above 125,000, Apr 19 | 24.5% → 75.5% | Says recent gains consistently crossed the threshold. The supplied count was two of 12 months. |
| September payroll gain above 125,000, Apr 22 | 17.5% → 65% | Cites two of 12 months above threshold and one strong reading. The rationale does not support the size or direction of the revision. |
| Swiss population referendum, Apr 13 | 26.8% → 73.2% | The forecast equals the complement of the crowd and the cited opposition weighs against the YES proposition. |
| U.S. regular gasoline above $4, May 24 | 55.5% → 99% | Treats May quotes as confirming the same Nov 3 contract. |
| U.S.–Iran nuclear deal, Apr 17 | 55.83% → 15% | Cites stalled talks and escalation but does not weigh the ceasefire and possible follow-up talks. |
| Flávio Bolsonaro wins Brazil election, Oct 6 | 83.45% → 51% | Tight runoff polling supports uncertainty. The rationale gives little explanation for the size of the revision. |
| Fed hike by September meeting, Jul 26 | 61% → 35% | Cites a prior hold. The rationale gives little explanation for the remaining meetings or the magnitude of the shift. |
| Tesla deliveries above 485,000, Aug 20 | 63% → 42% | Cites a downward trend. The listed quarterly figures are mixed, and the most recent reading rebounded from the prior quarter. |

The 4B model sometimes ignored the distinction between evidence and settlement
even after the gasoline warning was added, and it sometimes reversed the YES
proposition or overstated limited evidence. Stronger reasoning could help,
although hidden calendar context may contribute to the timing errors. The
second teacher uses the same prompt text to keep that factor fixed.

See the published [4B forecasts](https://github.com/Xeothyfydia/Consensus-building/tree/f1fac42feda729e33572e36790ddd2f5cb30d096/experiments/checkpoint_distillation/teacher_runs/ca8939f88443c19bb7e02d782cac39cce76ddc2e07ba7a6ec0e97980d1c4bbc4).
