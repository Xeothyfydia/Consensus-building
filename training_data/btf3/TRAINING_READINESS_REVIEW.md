# Training readiness review — 18 November 2026

**Decision: do not start probability-model training on this export.** All 100 selected BTF-3 questions were audited for record-level gaps. The collection now has 289 retrieved captures across all 100 events, but capture coverage is not verified evidence coverage. The approved training export remains empty. No inference or training was run; the Qwen experiment remains at $0 of the authorized $5.

## Findings, in order of importance

| Priority | Gap | Evidence and action |
|---|---|---|
| P0 | Outcomes already public at a supposed forecast checkpoint | Archived evidence establishes this for LIRR, Hamm v. Smith, and the Sabarimala reservation question. Five original/derived checkpoints are excluded by conservative public-knowledge bounds. Pitchford v. Cain has a fourth, provisional original-checkpoint quarantine: the judicial text dates the decision May 28, but no eligible archive capture was returned. |
| P0 | Source integrity is not the same as factual accuracy | All 289 payload hashes and capture times were checked. Seven pages have inadequate readable content. A bank PDF has a 2022 headline/copyright but a 2026 URL/table. A linked election report concerns 2021, not the target 2026 proceeding. Nine source versions are excluded. Six compressed pages were decoded correctly after fixing Brotli/Zstandard handling. |
| P0 | Ground-truth adjudication is incomplete | BTF-3 explanations are machine-generated and partly spot-checked. Three separate source corroborations agree with provider labels; they are explicitly not a completed adjudication of the 100-event corpus. Preserve final court dispositions, precise deadlines, qualifying actions and negative-event search coverage separately from forecast inputs. |
| P1 | Most evidence and competing arguments remain unreviewed | There are 32 reviewed opinion records from 31 source versions. Only 18 events have reviewed expert arguments, eight have public/stakeholder arguments, and six have at least two reviewed opinion groups. There are ten source-bound factual notes across nine events. More captures cannot substitute for reading and checking exact-target claims. |
| P1 | Numerical human consensus is missing for every selected event | The supplied BTF forecasts are AI outputs. Opinion-quality weights are not probabilities. A forecast about eventual enactment is not a forecast of a Senate floor vote by July 1. The current numerical consensus-anchored experiment is blocked. A qualitative analyst-information experiment would be a different protocol and must not claim comparison against a human probability consensus. |
| P1 | Earlier checkpoint and target availability need review | 300 research packets now apply cutoffs 14 and seven days before the original reference and at the reference itself. Every included note/opinion comes from a strictly earlier capture. Later provider overviews are withheld. Earlier question wording and premises may themselves reveal later information: these are candidate reconstructions, not 300 validated forecasting examples. |
| P1 | Teacher targets have not been generated | No paired initial/revised Qwen forecasts exist for these packets. Generate concise source-cited explanations only after evidence gates pass, and count all calls/retries against $5. A model-generated probability is a teacher output, not a human estimate or ground truth. |
| P2 | Independence, split and licensing limitations | 100 targets form 82 broader clusters. Cross-dataset semantic deduplication is pending. Freeze development/evaluation families before fitting weights or selecting examples. Keep CC-BY-NC-4.0 attribution and avoid distributing linked publishers’ full article bodies. |

## Concrete temporal findings

- **LIRR:** the [May 19 transit report](https://www.amny.com/news/lirr-strike-fallout-mta-defends-deal-service-resumes/) is preserved in a May 21 capture. It reports the first trains since May 16 returning on May 19. The May 29 reference and its seven-day-earlier checkpoint come after a qualifying full-day interruption was already known. The May 15 reconstruction does not receive this later information.
- **Hamm:** the [official May 21 disposition](https://www.supremecourt.gov/opinions/25pdf/24-872_ec8f.pdf) was captured that afternoon. Dismissal as improvidently granted explicitly resolves No under this question’s criteria. The May 29 reference and May 22 reconstruction cannot be treated as unresolved forecasts.
- **Sabarimala:** the [May 14 report](https://www.newindianexpress.com/india/2026/May/14/supreme-court-reserves-judgement-on-review-pleas-on-sabarimala-reference-case) was captured May 15, before the May 16 reference. The target is reservation of judgment, not release of the final verdict. Add a designated legal outlet or court record for final outcome adjudication.
- **Pitchford:** [the judicial text](https://www.law.cornell.edu/supremecourt/text/24-7351) says May 28; the checkpoint is May 29. It is quarantined provisionally. The live text is an audit lead, not admitted historical evidence.

Capture bounds establish that a record was publicly available no later than the capture. They do not establish the exact first disclosure time. Do not silently redate original provider checkpoints to make an already-decided question look predictive.

## Evidence sufficiency standard

For an event to enter the intended training set, verify the exact target and deadline; establish that the checkpoint preceded decisive public knowledge; review dated primary facts and material claims; include relevant expert reasoning and genuinely distinct counterarguments where available; document unavailable public views rather than inventing them; adjudicate the outcome against the criteria; and bind every admitted source version to its hash and cutoff. These requirements are about verifiable content, not an arbitrary article quota.

For the numerical consensus-anchored track, additionally verify explicit dated human probabilities for the same target. If none were published, that event cannot measure improvement over a numerical human consensus. Do not convert an expert’s policy preference, a survey’s vote share, or an AI-generated summary into such a forecast.

`READINESS_AUDIT.json` and `readiness_by_event.jsonl` retain the outstanding event-level gates. `source_integrity_audit.json`, `source_exclusions.json`, `temporal_quarantine.json`, and `fact_review_audit.json` make exclusions reviewable. `checkpoint_packets_REVIEW_ONLY.jsonl` contains only reviewed notes/opinions, question criteria and metadata, with all generation/training flags false. Outcome corroborations are in a separate DO_NOT_PROMPT file.

## Next acquisition priorities

1. Replace or re-anchor quarantined records only when an earlier exact-target question and adequate pre-checkpoint evidence can be demonstrated. Re-anchor decisions must not be optimized against the labels.
2. Prioritize primary case dockets and official legislative histories for the remaining first-decisive-signal audits. Conditional rulings, procedural remands, introductions, committee votes, enactment and gazette publication must remain distinct.
3. Review exact-target specialist commentary for the 82 events without it, then add differing perspectives. Avoid treating government homepages, unrelated think-tank posts, repeated wire reports, or old cases as confirmations.
4. Locate archived exact-target human probabilities, or explicitly redesign the qualitative-source experiment. This gap is not resolved merely by adding more news articles.

No promise of exhaustive coverage or perfect truth is made. The readiness decision is based on the documented evidence and limitations, not on reaching a nominal count of 100.

## Earlier cohorts

The audit also re-ran the legacy 24-event/305-checkpoint audit: zero detected source/definition cutoff violations, but 70 checkpoints lack factual sources, 147 lack analyst sources, and 248 lack public perspectives. Its 32 provisional teacher records have no post-consensus revision field and must not be mistaken for complete paired training examples. The v2 timing registry separately quarantines 76 checkpoints; 229 remain screened research candidates, with zero approved training records. The 36-event platform expansion reports 62 reviewed sources over 30 events, but all training/generation gates remain closed. `training_data/ACTIVE_CORPUS.json` links the three research branches; their 160 IDs are not a deduplicated independent sample.

The original event selection excluded label/SOTA fields. Subsequent auditing has exposed the curator to some outcomes. This is a training/research selection, not a blinded held-out test; the exposure and source-attribution limits are recorded in `review_provenance.json`.
