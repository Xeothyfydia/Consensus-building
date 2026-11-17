# Additional evidence and attempted model test — 17 November 2026

The second targeted pass checked nine original-publication URLs and recovered five pre-cutoff payloads. Two checks found no eligible earlier capture; two returned no capture. Failed lookups do not prove archival absence.

## Newly reviewed evidence

| Event | Archived source | What it adds | Limits |
|---|---|---|---|
| USMCA | Simon Lester, April 8 article; capture April 8, 2026 | Expects prompt extension to be surprising; explains incentives to wait for US elections, costs of withdrawal, and ability to extend between reviews | Low confidence; cites CSIS, so shared scenarios are not independent evidence |
| USMCA | RBC Currency Report Card, April 13; capture May 9, 2026 | Conditional CAD/MXN scenarios, energy-inflation incentives for pragmatic negotiations, risks to currency forecasts | No probability of prompt extension; trading/sales communication, not an independent investment research report |
| NRSC v. FEC | Floyd and Svoboda, Perkins Coie, March 12; capture April 21, 2026 | Views upholding limits as unlikely; discusses doctrinal changes, narrow/broad rulings, and jurisdictional alternatives | Qualitative forecast, no numerical odds; previous cases confounded similar expectations |
| NRSC v. FEC | Daily Signal interview, December 9, 2025; capture January 18, 2026 | Hans von Spakovsky gives NRSC a **60% chance of prevailing**, citing First Amendment/association arguments and mixed questioning | Politically aligned analyst; prevailing is broader than the exact benchmark YES criterion; one opinion, not consensus |
| NRSC v. FEC | CRS legal overview, April 15; capture April 17, 2026 | Constitutional question, government's changed position, expected decision window | Separate factual context, not a directional analyst forecast |

Every review records publication/capture dates, exact source and archive URLs, raw-payload hash, author attribution, short paraphrases of published reasons, explicit assumptions, counterarguments and source dependence. Unstated revision triggers remain empty. No private reasoning is inferred. See `data/acquisition/targeted_reviews.json` and the original archive-response ledger.

## Sufficiency decision

There is now enough material for an NRSC **single-event exploratory diagnostic**, comparing independent, analyst-informed, extra-evidence control and two-prong forecasts. This is sufficient to exercise the workflow, not to validate an accuracy hypothesis. The remaining events have sparse analyst coverage or source-dependence problems. An eight-event readiness ledger records those gaps; none is certified for a full accuracy benchmark.

The diagnostic protocol was committed before inference attempts. Its simulated forecast is May 10 at 00:15 UTC, after the original question-set commit, while evidence remains restricted to captures before midnight. Only archived summaries enter the prompt. Outcomes stay separate. The fixed follow-up pool consists of the CRS overview; this cannot establish autonomous discovery of overlooked evidence. Historical model weights are not independently attested.

## Test attempt

The live catalog confirmed zero prompt and completion prices for `google/gemma-4-26b-a4b-it:free`. All **three inference attempts returned HTTP 429**. No model response or forecast was produced; there are no Brier scores to report. The runner stopped after its predefined retry budget. It did not load outcome labels, replace missing forecasts, or use a paid route.

Other currently free routes were checked. This pass did not establish another small model satisfying the historical release/cutoff requirement. The documented free Gemma 4 31B option is a larger dense model, so it was not silently substituted. The original frozen diagnostic and failed attempts are preserved in `runs/nrsc-diagnostic-2026-11-17/` for a later explicit retry.

No additional Metaculus requests were made in this pass. Existing 17 tests pass; both new scripts compile. No scheduler or automatic retry service was installed.
