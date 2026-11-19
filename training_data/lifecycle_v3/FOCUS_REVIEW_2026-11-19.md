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
