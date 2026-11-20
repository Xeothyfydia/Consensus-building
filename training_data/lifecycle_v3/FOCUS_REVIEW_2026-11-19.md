# Focused evidence and label completion — 19 November 2026

The current work queue is now **two events**, with the other **137 research events shelved**. Shelving preserves their questions, evidence and outcome audits; it does not promote or delete them. The 100-event expansion goal is deferred. Selection used clear rules, source-supported labels and existing archived coverage before any new predictions or scoring.

The [focused batch folder](focus_batch/README.md) contains the current questions, checkpoint packets, approved evidence-only model inputs, and readable [event details and analysis](focus_batch/EVENT_DETAILS_DO_NOT_PROMPT.md). `ACTIVE_CORPUS.json` points to this folder. The larger lifecycle directory remains the preserved research inventory.

| Event | Outcome label | Evidence coverage | Current result |
|---|---|---|---|
| Watson v. Republican National Committee: federal prohibition on late-received mail ballots | **No**, supported by the official Supreme Court opinion | AI-assisted substantive review approved for the recovered forecasting period, with earlier litigation background | **Five evidence-ready checkpoints:** June 5, 12, 19, 26 and 28 |
| UK resident-doctor settlement requiring leadership agreement and an accepting membership ballot | **Yes**, corroborated by government, BMA and parliamentary records | Earlier offer and strike context verified; June offer, cancellation and ballot coverage incomplete | **Blocked**, including late checkpoints that would otherwise rely on stale strike information |

## What was completed

For Watson, the archived SCOTUSblog analysis supplies an oral-argument impression, its reasons and contrary judicial questions. WTTW supplies a legal expert's impact assessment and opposing voting-access and party perspectives. A separately reviewed April CRS briefing, archived June 6, adds both litigants' statutory theories and procedural background. It is withheld from the June 5 checkpoint and admitted to the later selected checkpoints. These are three documentary sources, not a numerical human consensus.

The current official docket provides an **audit-only cross-check**: its March 23 oral-argument entry is followed by the June 29 judgment, with no intervening recorded formal entries in the recovered forecasting period. The audit binds the actual bytes and checks the interval. It supports retaining the dated arguments during that interval, while explicitly not claiming absence of every news item, public comment or private deliberation. Neither this retrospective absence finding nor the outcome enters model inputs. The first-day benchmark checkpoint remains excluded for timezone uncertainty.

For the doctor settlement, both parties' acceptance announcements and the parliamentary statement support the binary label. The forecast exclusion date is now conservatively June 29 at 00:00 UTC, replacing a deadline-based window that allowed post-announcement checkpoints. The earlier government offer is now available as a dated factual note, distinct from the June offer. A strike threat is not a settlement forecast; calling off a strike does not itself satisfy the accepting-ballot condition.

## Specific remaining work

The doctor-settlement packets need archived, pre-checkpoint evidence for the June 12–13 revised offer and strike cancellation, the subsequent membership ballot, and independent analyst reasoning. The June 11 capture's strike plans would be stale if treated as current after those changes. Current pages and search results identified the gaps, but are not admitted as historical forecasting evidence.

New archive requests returned HTTP 503 payload errors and then HTTP 429 rate limits. Collection stopped. A separate UK Government Web Archive probe redirected to a November capture, which was too late and was rejected for forecasting use. The collector now defaults to the focused IDs, stops on 429, respects a minimum one-hour cooldown and longer `Retry-After` headers, and can explicitly retry transient failures after cooldown without deleting past attempts. No further broad collection is scheduled.

**This is evidence readiness, not completed model training.** No new model calls were made. The five approved evidence packets still require the separately blinded initial estimate, attributed baseline synthesis, correction targets and their reviews before they can become training examples. Neither event supplies an approved direct numerical crowd control. A two-event convenience sample cannot establish forecast accuracy or generalize to the deferred inventory.

## Validation

All 42 active inventory outcome audits pass, including the expanded three-source settlement proof. All 247 admitted event/source identity checks pass. The focused checks cover shelving, source dates, removal of post-resolution checkpoints, hash-bound evidence exports, separation of outcomes and retrospective audits from model inputs, and invalidation on changed docket evidence. The full repository suite ran 157 tests: 156 passed and one optional test was skipped. `git diff --check` passed.

## Completion update — 20 November 2026

Both focused events now have five approved checkpoint records, for ten total. Their outcome labels remain No (0) for the Supreme Court mail-ballot question and Yes (1) for the resident-doctor settlement. The focused status is `training_ready: true`; the 100-event benchmark release remains false, with 137 research events still shelved.

The recovered government capture is dated June 19, 16:01:03 UTC. It documents the revised offer, cancellation of strikes and ballot opening June 18/closing June 26. The latter establishes an earlier conservative forecast cutoff: June 26 midnight, not the June 29 public acceptance announcement. Post-ballot June 27/28 targets were retired. The poorly captured June 13 transition remains excluded. Current late facts use the government notice plus separately archived earlier policy-process context; older strike plans and March-offer advocacy remain in audit history, not late current-evidence inputs. Independent Nuffield workforce analysis is explicitly background, not a forecast about the revised June offer.

The reviewed model run used the authorized Qwen3.5-9B route with a durable $5 ceiling. Article URL slugs and curator comments were removed from the blinded initial arm after review exposed unwanted clues. Provisional responses from older inputs and prompts are retained but not promoted. There were 63 API attempts across generation and repairs, costing $0.02137205; the ledger conservatively includes $0.01738193 in earlier tracked charges/reservations, for $0.03875398 total.

Final raw Qwen proposals and exact request/response traces are preserved. Editorial decisions correct source-attribution and temporal reasoning problems, and explicitly label the resulting explanations as AI-curator evidence notes rather than original/private model reasoning. Initial and baseline probabilities are unchanged. One unsupported residual adjustment was rejected in favour of the baseline. All ten curated residual-correction targets retain the baseline, while seven change the independent initial estimate after source analysis is introduced. No positive residual-adjustment examples were manufactured.

Use `target_outcome` for proper-loss probability supervision. Synthetic probability outputs are diagnostics/features; edited text is an optional citation/guard demonstration. One event family has five train records and the other has five development records; there is no test family. This is a format and training-pipeline pilot, not enough to establish predictive improvement or train a useful forecasting model. No approved observed human/crowd probability control is available. The routed model identity/knowledge bound is conditional on the provider serving the named public checkpoint; weight bytes are not independently attested.

All 42 active outcome audits pass, including the focused settlement's three result confirmations and separate pre-resolution ballot-schedule proof. All 252 admitted event/source identity checks pass. The full repository suite ran 177 tests: 176 passed and one optional test was skipped. The export and source/target approvals reproduce without new model calls; changes invalidate their content-bound reviews.
