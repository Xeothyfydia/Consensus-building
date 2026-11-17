# NRSC consensus snapshots

Cutoffs are midnight UTC on the day after each ForecastBench round. Each question file must have a Git commit before its cutoff. Probability timestamps are the provider-recorded freeze times, typically eleven days before these cutoffs. No interpolation or forward-filling is used.

| Snapshot cutoff UTC | Crowd observation date | YES probability | Change from previous recovered point | Reviewed analyst sources available |
|---|---|---:|---:|---:|
| 2026-02-16 | Unavailable | Missing | — | 1 |
| 2026-03-02 | Unavailable | Missing | — | 1 |
| 2026-03-16 | Unavailable | Missing | — | 1 |
| 2026-03-30 | 2026-03-19 | 66.7% | — | 1 |
| 2026-04-13 | 2026-04-02 | 60.0% | -6.7 pp | 1 |
| 2026-04-27 | Unavailable | Missing | — | 2 |
| 2026-05-11 | 2026-04-30 | 72.0% | +12.0 pp | 2 |
| 2026-05-25 | 2026-05-14 | 72.8% | +0.8 pp | 2 |
| 2026-06-08 | 2026-05-28 | 72.0% | -0.8 pp | 2 |
| 2026-06-22 | 2026-06-11 | 65.0% | -7.0 pp | 2 |

Crowd = reported Metaculus community estimate, not representative expert consensus. Earlier analyst views are retained only after a verified archive capture and remain labelled last-known; a lack of newer collected views does not prove the analyst held the same opinion.

This is a sparse history, not a daily series. Missing rounds are explicitly missing. Git timestamps and provider metadata are provenance, not an independent trusted timestamp service or exhaustive native forecast history. The observations do not establish why probabilities changed.

No model forecasts were rerun and no Metaculus API requests were made. A separate post-construction scoring pass adds descriptive crowd Brier scores below; the snapshot builder never reads outcome labels. No outcome labels enter the snapshot builder. Multiple snapshots of this case remain one dependent event for statistical evaluation.

## Descriptive crowd scores

The recorded outcome is YES. Lower Brier scores are better. These are repeated
forecasts of one event, not six independent trials. No independent AI estimates
exist at these cutoffs, so naive blend remains missing rather than reusing the
May test’s estimate. Early snapshots also predate the selected NVIDIA model’s
April release and would require a different historical checkpoint for AI testing.

| Recorded observation date | Crowd probability | Brier score |
|---|---:|---:|
| 2026-03-19 | 66.7% | 0.110889 |
| 2026-04-02 | 60.0% | 0.160000 |
| 2026-04-30 | 72.0% | 0.078400 |
| 2026-05-14 | 72.8% | 0.073984 |
| 2026-05-28 | 72.0% | 0.078400 |
| 2026-06-11 | 65.0% | 0.122500 |

The highest recovered point is 72.8% on May 14; the latest is 65% on June 11. The latest observation is nineteen days before the recorded June 30 resolution date. There is no verified continuous series or final-days estimate in this collection. Later snapshots gain archive-verifiable analyst context, but no fresh quantified analyst revisions were recovered. Do not interpret unchanged last-known opinions as unchanged expert consensus.

All six recovered original question files have identical resolution-criteria text.
The late-June Wayback checks at June 22 and June 29 returned no capture; this is
not proof that no other archive exists. `late_june_archive_checks.json` preserves
the attempts. Rebuild source snapshots with `python build_consensus_snapshots.py`
and compute separate scores with `python score_consensus_snapshots.py`. The
narrative scoring table in this report is a reviewed presentation of the stored
JSON, rather than an automatically refreshed rendering.
