# Source decisions for the first LoRA dataset

The uploaded suggestions are discovery leads, not verified data. This edition uses original public records and verifies downloaded bytes.

| Dataset/source | Inspected contents | Decision |
|---|---|---|
| ForecastBench, Forecasting Research Institute | 13 historical 2026 question files and 13 pinned resolution files; platform IDs/URLs, question, background, source settlement criteria, dated crowd probability, `resolved` flag and `resolved_to` | Primary source. Exact source+ID join; only explicitly resolved 0/1 outcomes. Dataset CC BY-SA 4.0, confirmed from pinned README and LICENSE. |
| FutureSearch BTF-3, revision `dab8b6c08757dbfcd72a94e85908bd726e8f1a40` | All 1,471 binary question records; question, background, resolution criteria, forecast reference date, outcome, resolution explanation, SOTA model forecast | Supplemental research source. It supplies labels/details but no crowd-probability column. Its SOTA forecast is an AI forecast and cannot be relabelled crowd consensus. No forced semantic match to a market. CC BY-NC 4.0; kept separate from this export. |
| Kalshi public historical API | Historical metadata/settlement records for 54 selected series; historical candlestick endpoint tested successfully | Available for future direct-source enrichment. Raw discovery responses remain ignored; this release's crowd values are specifically ForecastBench-reported, not falsely described as native-API verified. |
| Metaculus public API | Anonymous request returned HTTP 403 | No bypass and no quota-consuming authenticated calls used. ForecastBench's pinned numerical community predictions supply the Metaculus rows. |
| Polymarket public search / price-history API | Public search worked; CLOB history probe returned HTTP 403 | Search provides discovery only; no settlement quote used as a historical probability. This export uses dated ForecastBench records. |
| Manifold public search | API accessible; small discovery queries | Not required for export: dated public-dataset probabilities are already available. |
| Halawi raw forecasting / OpenForesight / WorldReasoner / other names in the attachment | Not downloaded or schema-verified in this turn | Not used as evidence or labels. The existing verified source already supplies more than 100 qualifying questions. |

A question does not need to appear in every dataset. Historical probabilities and event details must describe the same source question; shared topics alone are insufficient. Do not mix a party's general-election odds with a candidate's primary-election outcome.

This is a provider-labelled retrospective training corpus. It reduces collection work by trusting public-dataset metadata and labels. It does not certify independent resolution accuracy, exhaustive narrative context, model provenance, or representative benchmark performance.

## Individually verified subset

The active subset in `verification/` adds separately reviewed background and outcome sources. Crowd probabilities still come from the original historical ForecastBench records.

Background additions include the `unitedstates/congress-legislators` repository pinned to April/August 2026 commits, raw Wikipedia governor revision `1348124294` dated April 10, 2026, prior-year official California election documents, and source-specific historical captures. Names, parties and dates are taken from frozen content, not live template rendering. Source attribution, timestamps, hashes and content pointers are retained per review.

Native Kalshi finalized outcomes and Polymarket explicit UMA-resolved outcomes are used to verify contract labels. These current resolution responses are never forecast background. Primary-document checks are distinguished from native-platform contract settlement in the subset status report; neither market prices alone nor dataset labels alone count as the new verification.

The frozen candidate criteria remain available. Verified inputs explicitly record limited calendar corrections and reviewed rule-version equivalences. Family wording repairs keep related platforms/targets in a common split. See `verification/REVIEW_NOTES_2026-11-20.md` for scope and limitations.
