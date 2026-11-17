# Six-checkpoint AI and consensus comparison

All calls used the free NVIDIA model with short instructions. Sources were grouped strictly by each information cutoff. Initial forecasts saw all reviewed reasoning and facts, but numerical human estimates were withheld until comparison. This is not independence from human analysis.

| Information cutoff UTC | AI before numbers | Dated crowd | Naive blend | Raw AI proposal | Accepted final |
|---|---:|---:|---:|---:|---:|
| 2026-03-30 * | 40.00% | 66.70% | 53.35% | 71.70% | 66.70% |
| 2026-04-13 * | 25.00% | 60.00% | 42.50% | 60.00% | 60.00% |
| 2026-05-11 | 45.00% | 72.00% | 58.50% | 77.00% | 72.00% |
| 2026-05-25 | 35.00% | 72.80% | 53.90% | 77.80% | 72.80% |
| 2026-06-08 | 45.00% | 72.00% | 58.50% | 77.00% | 72.00% |
| 2026-06-22 | 45.00% | 65.00% | 55.00% | 70.00% | 65.00% |

* March 30 and April 13 precede the model’s April 28 release. These are exploratory reconstructions with extra look-ahead risk. The hosted checkpoint is not attested for any date.

The crowd observation is typically eleven days older than the cutoff. “Accepted final” includes the controller’s explicit review; it is not always the model’s proposed forecast.

## Brier scores

The recorded outcome is YES. Lower is better. Raw proposals are diagnostic and may have failed validation.

| Cutoff UTC | AI before numbers | Crowd | Naive blend | Raw proposal (diagnostic) | Accepted final |
|---|---:|---:|---:|---:|---:|
| 2026-03-30 | 0.360000 | 0.110889 | 0.217622 | 0.080089 | 0.110889 |
| 2026-04-13 | 0.562500 | 0.160000 | 0.330625 | 0.160000 | 0.160000 |
| 2026-05-11 | 0.302500 | 0.078400 | 0.172225 | 0.052900 | 0.078400 |
| 2026-05-25 | 0.422500 | 0.073984 | 0.212521 | 0.049284 | 0.073984 |
| 2026-06-08 | 0.302500 | 0.078400 | 0.172225 | 0.052900 | 0.078400 |
| 2026-06-22 | 0.302500 | 0.122500 | 0.202500 | 0.090000 | 0.122500 |

## Adjustment process

### 2026-03-30

Initial explanation: A single analyst argues the case presents a strong First Amendment claim and the Court may be inclined to weaken coordination limits, but there is no consensus and procedural uncertainty reduces confidence.

Model adjustment: 0.05; cited evidence: ['H1']; new-information flag: False.

Model reason: The sole analyst's moderate confidence and balanced reasoning suggest limited certainty, supporting a modest upward adjustment but staying within allowed delta.

Model counterargument: Analyst notes tough questions for both sides, indicating uncertainty, which tempers the likelihood of a clear expansion.

Review: Nonzero adjustment rejected: the archive pool contains only previously supplied background, and no overlooked case-specific information was established. Retain crowd anchor. Structural validation: Unretrieved or model evidence citation.

### 2026-04-13

Initial explanation: A single analyst notes a strong First Amendment case but uncertain Court inclination, with no clear momentum toward striking down the limits before the deadline.

Model adjustment: 0.0; cited evidence: []; new-information flag: False.

Model reason: Crowd probability unchanged as supporting evidence aligns with it and no opposing evidence.

Model counterargument: Evidence supports the crowd's 60% estimate; no contradictory evidence found.

Review: Zero adjustment supported: no new external document was retrieved. Retain crowd anchor. Structural validation: Keep estimates out of narrative.

### 2026-05-11

Initial explanation: Qualitative analysts note weakened doctrinal basis and an aggressive government stance indicating a likely decision before Jan 1 2027 that could expand coordinated spending, though standing/mootness and prior case uncertainty temper confidence.

Model adjustment: 0.05; cited evidence: ['A1', 'A3']; new-information flag: False.

Model reason: Government's change to argue the limits are unconstitutional indicates a higher likelihood of the Court striking them down, supporting the crowd's higher probability, so a modest upward adjustment is applied.

Model counterargument: Standing or mootness could permit deferral or dismissal, limiting the practical effect of any ruling.

Review: Nonzero adjustment rejected: the archive pool contains only previously supplied background, and no overlooked case-specific information was established. Retain crowd anchor. Structural validation: Adjustment needs new evidence and counterargument.

### 2026-05-25

Initial explanation: Qualitative analysts see strong First Amendment arguments and a shift in government position suggesting the Court may strike down limits, though standing/mootness and prior case uncertainty create uncertainty.

Model adjustment: 0.05; cited evidence: ['A1', 'A3']; new-information flag: True.

Model reason: Archived analysis indicates the government now contends the limits are unconstitutional and an analyst estimates a 60% chance of NRSC prevailing, supporting a higher probability than the initial 35% estimate.

Model counterargument: Potential standing or mootness issues and the possibility of a narrow holding could limit a broad decision.

Review: Nonzero adjustment rejected: the archive pool contains only previously supplied background, and no overlooked case-specific information was established. Retain crowd anchor. Structural validation: Keep estimates out of narrative.

### 2026-06-08

Initial explanation: Analysts note weakened doctrinal basis and government's shift, but standing/mootness and prior case uncertainty temper confidence.

Model adjustment: 0.05; cited evidence: ['A1', 'A3']; new-information flag: False.

Model reason: Evidence indicates the government now argues the limits are unconstitutional and the case is framed as a First Amendment challenge, supporting a higher probability of reversal, and the adjustment respects the maximum five‑percentage‑point change allowed.

Model counterargument: Potential standing or mootness issues and prior Colorado rulings could limit the scope of any decision.

Review: Nonzero adjustment rejected: the archive pool contains only previously supplied background, and no overlooked case-specific information was established. Retain crowd anchor. Structural validation: Keep estimates out of narrative.

### 2026-06-22

Initial explanation: Qualitative and quantitative analyst assessments suggest a moderate chance the Court will issue a merits decision before Jan 1 2027 that weakens coordinated spending limits, though standing/mootness and prior case uncertainty introduce uncertainty.

Model adjustment: 0.05; cited evidence: ['A1']; new-information flag: False.

Model reason: The archived analysis shows the government now argues the limits are unconstitutional and doctrinal foundations have eroded, supporting a higher probability, while the crowd’s 0.65 estimate and H1’s reasoning indicate a substantial chance of change, prompting a modest upward adjustment.

Model counterargument: Standing or mootness concerns and the precedential weight of Colorado I and II suggest the Court may limit its ruling, keeping the coordinated expenditure restrictions largely intact.

Review: Nonzero adjustment rejected: the archive pool contains only previously supplied background, and no overlooked case-specific information was established. Retain crowd anchor. Structural validation: Unretrieved or model evidence citation.

## Interpretation

Completed 16 successful API responses; reported inference cost $0.00. All raw outputs, failed validation records, packets and review decisions are retained in runs/nrsc-checkpoints-2026-11-17/.

The reviewed archive summaries are sparse: the early packets have one analyst source, and the four later packets have two analyst sources and three context sources. Earlier analyst statements are last-known, not fresh consensus at each cutoff. Because all context was already supplied initially, querying this pool cannot establish a new discovery. Retaining consensus in this setting largely follows the conservative decision rule and does not demonstrate forecasting skill or that analysts missed nothing.

These six checkpoints are one dependent event. The prompts and sources were developed after observing earlier same-event results. No significance, calibration or general accuracy claim follows from this run. Identical facts at several late cutoffs also make model variability hard to distinguish from genuine updating.

## Reading the raw proposals

The raw AI proposed the maximum positive adjustment at five checkpoints and zero
at one. Those five proposals happen to have lower Brier scores than the crowd
on this YES-resolving case. Moving every prediction upward would also improve
those scores here; this is not evidence of successful overlooked-data discovery.
Several proposals explicitly marked new information false while still adjusting.
The May 25 response used the gap between its own initial estimate and an analyst
view as support for exceeding the crowd anchor, without establishing that the
source was missing from the consensus. These are substantive reasoning failures.

All six comparison responses failed at least one structural policy check. Some
failures are merely strict formatting, such as correctly quoting the crowd number
in narrative despite the requested numeric-field-only convention. Those should
not be mistaken for proven estimate misattribution. The nonzero proposals also
lacked a demonstrated new case-specific basis after semantic review. The final
values therefore reflect conservative controller retention, not six clean model
judgments to leave consensus unchanged.
