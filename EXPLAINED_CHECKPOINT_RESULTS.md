# Evidence-cited update explanation rerun

All calls used the free NVIDIA model with short instructions. Sources were grouped strictly by each information cutoff. Initial forecasts saw all reviewed reasoning and facts, but numerical human estimates were withheld until comparison. This is not independence from human analysis.

| Information cutoff UTC | AI before numbers | Dated crowd | Naive blend | Raw AI proposal | Accepted final |
|---|---:|---:|---:|---:|---:|
| 2026-03-30 * | 40.00% | 66.70% | 53.35% | 66.70% | 66.70% |
| 2026-04-13 * | 25.00% | 60.00% | 42.50% | 60.00% | 60.00% |
| 2026-05-11 | 45.00% | 72.00% | 58.50% | 67.00% | 72.00% |
| 2026-05-25 | 35.00% | 72.80% | 53.90% | 72.80% | 72.80% |
| 2026-06-08 | 45.00% | 72.00% | 58.50% | 72.00% | 72.00% |
| 2026-06-22 | 45.00% | 65.00% | 55.00% | 60.00% | 65.00% |

* March 30 and April 13 precede the model’s April 28 release. These are exploratory reconstructions with extra look-ahead risk. The hosted checkpoint is not attested for any date.

The crowd observation is typically eleven days older than the cutoff. “Accepted final” includes the controller’s explicit review; it is not always the model’s proposed forecast.

## Brier scores

The recorded outcome is YES. Lower is better. Raw proposals are diagnostic and may have failed validation.

| Cutoff UTC | AI before numbers | Crowd | Naive blend | Raw proposal (diagnostic) | Accepted final |
|---|---:|---:|---:|---:|---:|
| 2026-03-30 | 0.360000 | 0.110889 | 0.217622 | 0.110889 | 0.110889 |
| 2026-04-13 | 0.562500 | 0.160000 | 0.330625 | 0.160000 | 0.160000 |
| 2026-05-11 | 0.302500 | 0.078400 | 0.172225 | 0.108900 | 0.078400 |
| 2026-05-25 | 0.422500 | 0.073984 | 0.212521 | 0.073984 | 0.073984 |
| 2026-06-08 | 0.302500 | 0.078400 | 0.172225 | 0.078400 | 0.078400 |
| 2026-06-22 | 0.302500 | 0.122500 | 0.202500 | 0.160000 | 0.122500 |

## Adjustment process

### 2026-03-30

Initial explanation: A single analyst argues the case presents a strong First Amendment claim and the Court may be inclined to weaken coordination limits, but there is no consensus and procedural uncertainty reduces confidence.

Model adjustment: 0.0; cited evidence: []; new-information flag: False.

Model reason: C1 aligns with the H1 analysis and no new evidence emerged, so the estimate remains unchanged.

Model counterargument: No new archived evidence changes the outlook; C1 already reflects the human analyst's 60% estimate and the factual context was supplied prior to consensus.

Review: Zero adjustment supported: no new external document was retrieved. Retain crowd anchor. Structural validation: Estimate ownership or final arithmetic mismatch; Keep estimates out of narrative.

### 2026-04-13

Initial explanation: A single analyst notes a strong First Amendment case but uncertain Court inclination, with no clear momentum toward striking down the limits before the deadline.

Model adjustment: 0.0; cited evidence: ['H1']; new-information flag: False.

Model reason: M1 (0.25) differs from C1 (0.60) but there is no new archived evidence to adjust C1, so the estimate stays at 0.60.

Model counterargument: No new evidence; crowd consensus remains 60% based on existing analyst assessment.

Review: Zero adjustment supported: no new external document was retrieved. Retain crowd anchor. Structural validation: Estimate ownership or final arithmetic mismatch; Unretrieved or model evidence citation.

### 2026-05-11

Initial explanation: Qualitative analysts note weakened doctrinal basis and an aggressive government stance indicating a likely decision before Jan 1 2027 that could expand coordinated spending, though standing/mootness and prior case uncertainty temper confidence.

Model adjustment: -0.05; cited evidence: []; new-information flag: False.

Model reason: The crowd's 72% estimate appears overly optimistic; a quantified analyst gives a 60% chance and qualitative analyses note procedural hurdles, suggesting a lower probability.

Model counterargument: Standing/mootness concerns and prior case confusions reduce the crowd's high confidence.

Review: Nonzero adjustment rejected: the archive pool contains only previously supplied background, and no overlooked case-specific information was established. Retain crowd anchor. Structural validation: Explanation schema mismatch; Keep estimates out of narrative.

### 2026-05-25

Initial explanation: Qualitative analysts see strong First Amendment arguments and a shift in government position suggesting the Court may strike down limits, though standing/mootness and prior case uncertainty create uncertainty.

Model adjustment: 0.0; cited evidence: ['A1', 'A3']; new-information flag: False.

Model reason: The crowd's high probability reflects strong qualitative analyst consensus that the Court is likely to strike down the limits, with no new evidence indicating a lower likelihood.

Model counterargument: Potential standing or mootness issues could delay or dismiss the case, and a narrow ruling might only modestly affect coordination limits.

Review: Zero adjustment supported: no new external document was retrieved. Retain crowd anchor. Structural validation: Estimate ownership or final arithmetic mismatch.

### 2026-06-08

Initial explanation: Analysts note weakened doctrinal basis and government's shift, but standing/mootness and prior case uncertainty temper confidence.

Model adjustment: 0.0; cited evidence: ['A1', 'A2', 'A3']; new-information flag: False.

Model reason: C1 reflects community consensus; no new evidence justifies altering M1, so estimate stays at 0.72.

Model counterargument: Standing or mootness could defer or dismiss the case, and a narrow holding would limit practical impact.

Review: Zero adjustment supported: no new external document was retrieved. Retain crowd anchor. Structural validation: Estimate ownership or final arithmetic mismatch; Unretrieved or model evidence citation.

### 2026-06-22

Initial explanation: Qualitative and quantitative analyst assessments suggest a moderate chance the Court will issue a merits decision before Jan 1 2027 that weakens coordinated spending limits, though standing/mootness and prior case uncertainty introduce uncertainty.

Model adjustment: -0.05; cited evidence: []; new-information flag: True.

Model reason: The crowd’s 65% estimate was based on earlier qualitative signals; the quantified analyst’s 60% estimate that NRSC will win provides stronger evidence that a clear cut‑back is less probable, prompting a downward adjustment.

Model counterargument: H2’s 60% estimate that NRSC will prevail suggests the Court is more likely to uphold existing limits than to strike them down.

Review: Nonzero adjustment rejected: the archive pool contains only previously supplied background, and no overlooked case-specific information was established. Retain crowd anchor. Structural validation: Explanation schema mismatch; Keep estimates out of narrative.

## Interpretation

Six initial forecast records were reused. Seven new API responses were received, including one retry after invalid JSON, producing six final JSON answers. New reported inference cost: $0.00. All raw outputs, failed validation records, packets and review decisions are retained in runs/nrsc-explained-checkpoints-2026-11-17/.

The reviewed archive summaries are sparse: the early packets have one analyst source, and the four later packets have two analyst sources and three context sources. Earlier analyst statements are last-known, not fresh consensus at each cutoff. Because all context was already supplied initially, querying this pool cannot establish a new discovery. Retaining consensus in this setting largely follows the conservative decision rule and does not demonstrate forecasting skill or that analysts missed nothing.

These six checkpoints are one dependent event. The prompts and sources were developed after observing earlier same-event results. No significance, calibration or general accuracy claim follows from this run. Identical facts at several late cutoffs also make model variability hard to distinguish from genuine updating.

## What the new explanations reveal

The initial forecasts, packets and query results were held fixed. Only the post-consensus prompt changed. The model was asked for short sourced update explanations, not private internal deliberation. Source IDs are local to each checkpoint.

| Cutoff | Model-reported update type | Actual shift from original | Cited sources and review |
|---|---|---:|---|
| 2026-03-30 | no_update | +26.7 pp | H1 (Hans von Spakovsky): First Amendment argument and tough questions for both sides. Labels the shift no_update, but the implied probability rises from the original estimate to the crowd. It also asserts without evidence that C1 already incorporated the analyst. |
| 2026-04-13 | no_update | +35.0 pp | H1 (Hans von Spakovsky): the broader-event forecast that NRSC will prevail. Calls adoption of the crowd no_update. The specific numerical human forecast was newly revealed, although the source reasons were previously supplied. The model does not keep that distinction clear. |
| 2026-05-11 | reweighted_existing_evidence | +22.0 pp | H2 (Hans von Spakovsky): broader-event odds; H1 (Perkins Coie): standing and mootness concerns. Reweights existing sources to reduce the crowd by five points, while still increasing from its own initial estimate. It does not establish new case-specific evidence and compares a broader-event probability to the exact target. |
| 2026-05-25 | no_update | +37.8 pp | H1 (Perkins Coie): limits unlikely to be upheld; H2 (von Spakovsky): NRSC prevailing; A1 (CRS): changed government position; A3 (SCOTUSblog): legal issue. Calls adoption of consensus no_update. Equates NRSC prevailing with striking the limits and treats the issue statement as support for a merits outcome; neither equivalence is established. |
| 2026-06-08 | no_update | +27.0 pp | H1 (Perkins Coie): weakened doctrinal basis; H2 (von Spakovsky): First Amendment argument. Calls the probability unchanged while moving from its own estimate to consensus. These are previously supplied reasons, not newly discovered archive facts. |
| 2026-06-22 | new_evidence | +15.0 pp | H2 (Hans von Spakovsky): broader-event forecast that NRSC will prevail. Incorrectly treats NRSC prevailing as implying the opposite of limits being cut back, claiming the complement probability. Newly displayed odds from an old article are not a fresh June forecast or a newly discovered legal fact. |

Four answers label adoption of the crowd estimate as no_update, although the original AI estimate changes. Only the adjustment relative to C1 is zero. The model failed to distinguish these two reference points despite the explicit prompt. The June answer additionally reverses the meaning of NRSC prevailing. Citations made these failures easier to inspect, but did not make the reasoning valid.

All six responses failed structural checks. Several numbers were correctly valued but serialized as strings, and some explanation fields were placed at the wrong JSON level. These are format defects, not automatically probability-arithmetic mistakes. Nonzero changes remain unaccepted under the original evidence rules; accepted final values retain crowd consensus. No raw model answer was repaired or silently accepted.

The raw proposed forecasts equal consensus at four checkpoints and fall five points below it at two; they tie or score worse than consensus on this YES event. This contrasts with the previous prompt’s mostly positive adjustments, but repeated post-hoc observations on one event do not establish an accuracy improvement or a reliable causal account of model internals.
