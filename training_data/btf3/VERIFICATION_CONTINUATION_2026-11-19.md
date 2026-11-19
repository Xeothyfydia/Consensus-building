# Verification continuation — 19 November 2026

**40 of 100 outcome labels now have source-supported curator adjudications, up from 31.** Historical evidence increased to 78 factual notes across 62 events and 52 attributed argument records. The corpus remains **not ready for training**: 60 labels and substantial event/checkpoint coverage still require work. Review is AI-assisted; independent human certification is not claimed.

| Measure | Before this continuation (`31b8e2b`) | Current |
|---|---:|---:|
| Source-supported labels | 31 | 40 |
| Pre-cutoff archived captures retrieved | 299 | 317 |
| Reviewed factual notes | 38 | 78 |
| Events with reviewed facts | 34 | 62 |
| Attributed argument records | 39 | 52 |
| Events with expert arguments | 20 | 24 |
| Events with public/stakeholder arguments | 11 | 18 |
| Nonquarantined research checkpoints | 273 | 273 |
| Approved training records | 0 | 0 |

## Nine additional label checks

- **Germany infrastructure law — No:** the official federal-government chronology records Bundesrat passage July 10, after the July 1 deadline. Bundestag passage June 26 alone does not satisfy the Gazette-publication rule.
- **Italian citizenship challenge — No:** official order 147/2026 identifies the joined Mantua/Campobasso referrals and was deposited July 23. June order 102/2026 concerns interventions, not a declaration of unconstitutionality.
- **EU Defence Readiness Omnibus plenary approval — No:** all three relevant procedure histories place first-reading approval September 16. Earlier negotiating mandates and committee votes do not qualify.
- **Lecornu remaining prime minister — Yes:** the official biography gives continuous tenure spanning the endpoint.
- **Junts decree vote — Yes:** official session 183, vote 12, dated May 28, records six abstentions and one non-voter. The structured roll call is decoded and checked; the transcript corroborates decree validation. Its already-enforced pre-checkpoint timing exclusion remains in place.
- **Peru runoff proclamation by July 1 — No:** JNE’s July 3 official announcement says the general act was signed that day. Informal winner declarations do not substitute for the act.
- **PDP candidate on Ekiti’s final ballot — Yes:** election-day Nigerian reporting identifies Oluyede on the ballot. The official linked amended-list PDF was unavailable, so the criteria’s explicit secondary-reporting fallback is used. March listing is preserved as background, not treated as proof of the final election-day list.
- **Ethiopia voting June 1 — Yes:** AP corroborates polling and NEBE reporting; EBC identifies six regional states where voting occurred. Addis Ababa is not counted as a regional state. National polling-station totals alone are not used to infer the six-state condition.
- **Missouri referendum sufficiency by July 1 — No:** the court’s full procedural account describes delayed certification until August 4 and a September sufficiency order. The inspected judgment is a FindLaw reproduction; the scanned certificate was not treated as readable text.

All nine agree with the provider. Source URLs, exact downloaded-byte hashes, criteria fingerprints and supporting locators are in `round2_label_adjudications_DO_NOT_PROMPT.json`. Court histories and other post-checkpoint records are adjudication material only, never forecast evidence.

The remaining 60 are not presumed correct. For example, an inaccessible Slovak parliamentary history returned a bot-verification page; the text was excluded rather than used as a bill record. The official UN year-index response lacked populated resolution rows, so it does not establish the absence of a qualifying Gaza resolution. An isolated OFAC announcement cannot establish the absence of other designations throughout the window. The previously flagged Bahamas conflict and target ambiguities remain unresolved and excluded.

## Evidence exclusions and replenishment

This pass excluded **21 inappropriate archived versions across 16 events**. Examples include a **2016** Peru runoff analysis, US visa rules attached to an Australian question, US birthright-citizenship material attached to India’s CAA case, the US National Security Council confused with the UN Security Council, the Sudan mediation Quad confused with the Indo-Pacific Quad, and digital/sustainability omnibus material attached to the EU defence package. A UN article about Hormuz was also excluded from Gaza evidence.

These were unreviewed leads, not previously approved factual or opinion records. **No previously reviewed source was lost.** Nevertheless, every affected event received at least one newly reviewed, relevant pre-cutoff source version. The event-specific replacement ledger has **zero open new-source replacement gaps** for these 16 events. This does not certify that each event has sufficient narrative coverage.

Examples of actual replacements:

- **Peru:** archived 2026 JNE and OAS statements plus Reuters reporting about contested ballots, logistical failures and the election administrator’s resignation replace the 2016 analysis. ONPE counting and JNE legal proclamation are distinguished. First-round timelines are not mislabeled as runoff deadlines.
- **Ethiopia:** archived ENA preparation reports and the January Africa Center security analysis replace US-election/Uganda material. The later live-page update was not imported into the January archived version.
- **India CAA:** dated hearing-schedule reporting replaces US citizenship-law sources; a schedule is not mistaken for a completed hearing or judgment.
- **Australia:** the archived TimeBase migration-law update and reviewed Australian legal commentary replace the US visa explainer. Legal powers are distinguished from an actual visa decision.
- **Colombia:** an April 15 archived DIAN statement explains that it will study the judgment and adopt measures; this is not mislabeled an issued refund process.
- **Ghana:** reporting on the specific proposed 2026 amendment includes its sponsor’s rationale and emergency exceptions. GNA and Graphic share the sponsor engagement as an underlying source; they are not treated as independent forecasts.
- **Gaza:** an archived April specialist preview and UN meeting account replace the wrong-institution/wrong-conflict material. Briefings and implementation reports are not new resolution adoptions.
- **Italy:** dated RTHK reporting distinguishes the German withdrawal order from conditional Italy threats, complementing the existing strategic analysis and opposing stakeholder views.
- **EU defence:** the Council’s archived negotiating-position release replaces articles about different omnibus packages.

## Checkpoint coverage is explicitly incomplete

`evidence_coverage_by_event.json` now tracks coverage separately at every checkpoint. Its minimum screen requires two factual source versions, two source families, an expert argument, and a public/stakeholder argument. It is a screening rule, not a certificate of truth, independence, balanced perspectives, target-specific forecasting skill, or training adequacy.

Only **four checkpoints across two events** currently pass that minimum screen: all three Watson checkpoints and Italy’s original reference checkpoint. No event has completed narrative-adequacy sign-off. Every forecast packet explicitly retains the incomplete-coverage blocker. An event-level replacement cannot fill an earlier checkpoint when the replacement’s archived capture is too late.

The 52 argument records include conditional expert assessments, legal advocacy, technical observation and policy preferences. They are **not 52 independent human forecasts**. Published reasons and limits remain attributed, source dependence is capped, and probabilities are never invented from prose or advocacy weights.

The most important remaining gaps are 60 unadjudicated labels, 38 events without reviewed factual notes, 76 without reviewed expert arguments, and 82 without public/stakeholder arguments. Target availability and first-decisive-signal audits, clock assumptions and paired teacher forecasts/revisions remain incomplete. The 13 excluded original reference checkpoints also mean that 100 inventoried events cannot be described as 100 usable training events. Only 32 of the 87 nonquarantined original checkpoints currently have source-supported labels; this still does not certify their historical evidence or timing.

Qualitative consensus synthesis does not require published numeric human probabilities, but synthesized probabilities must be labeled as AI synthesis. Evaluation against an observed numeric human baseline still needs comparable dated observations; the Bank of Israel observation remains a near-target market proxy.

## Validation and spending

All **117 tests passed**, including strict archive cutoffs, raw-byte/criteria bindings, structured Junts vote counts, exclusion propagation, event-specific replacement tracking, and source-dependence caps. There are no payload-hash failures or late/invalid archived captures in the current audit. Passing technical capture checks alone does not make an unreviewed source relevant or accurate.

No Qwen inference or training was run. The authorized **$5 Qwen budget remains unspent**. Approved training exports remain empty.

Current machine-readable summaries: `OUTCOME_REVIEW_STATUS.json`, `READINESS_AUDIT.json`, `EVIDENCE_COVERAGE_STATUS.json`, and `CHECKPOINT_AUDIT_STATUS.json`. `training_data/ACTIVE_CORPUS.json` points to this report and the research-only candidate export.
