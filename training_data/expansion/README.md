# Politics and current-affairs expansion

The user requested recent resolved politics/current-affairs questions from additional forecasting sources, excluding sports and weather. The active shortlist contains **34 benchmark-linked candidates across 33 proposed target families**, plus **two direct-platform candidates outside the existing 922-event ForecastBench inventory**. These counts describe research candidates, not approved independent training or evaluation examples.

## Sources and scope

- Benchmark-linked: 22 Metaculus, 8 Polymarket, 3 Kalshi and 1 Manifold questions, recovered from 13 pinned original ForecastBench rounds.
- Direct discovery: queried 15 political Kalshi series; found two additional eligible final binary contracts not in the existing inventory. Selected one recent representative per family by closing date, without ranking yes/no outcomes. This is not an exhaustive platform search.
- Most recent additions focus on September–November 2026. Existing May–August candidates remain a secondary queue. No sports or weather event is in the active candidate export.
- Questions on the same election or regional election cycle share a proposed family: Ottawa and Hamilton are two events but one Ontario municipal family. German state election questions are also grouped. Shared national, institutional and macro factors mean even different families are not guaranteed statistically independent.

## Recent outcome checks

| Question | Event date (2026) | Outcome | Verification status |
| --- | --- | --- | --- |
| Will Florida Amendment 3, “Save Our Homes from Excessive Property Taxes” pass? | 11-03 | Yes | official statement read target title review pending |
| Will Iliana Yotova win the 2026 Bulgarian presidential election? | 11-01 | Yes | secondary report read provider timing conflict |
| Will the European Central Bank Hike 1-25bps at the October ECB Governing Council monetary policy meeting? [Yes: Hike 1-25bps] | 10-29 | No | official statement read |
| Will Keanin Loomis win the 2026 Hamilton, Ontario mayoral election? | 10-26 | Yes | official result table read platform retrieval pending |
| Will Ken Sim win the 2026 Vancouver mayoral election? | 10-17 | No | official result declaration read platform retrieval pending |
| Will Jaunā Vienotība (JV) win the most seats in the 2026 Latvian parliamentary election? | 10-03 | No | official result table read platform retrieval pending |
| Will the Swedish Social Democratic Party (S) win the most seats in the 2026 Swedish parliamentary election? | 09-13 | Yes | official result table read platform retrieval pending |
| AfD wins absolute majority in 2026 Saxony-Anhalt state election? | 09-06 | No | secondary result table read |

The direct additions are **France declaring a state of emergency before November 1 (No)** and **Ilie Bolojan leaving office before October 1 (No)**. These have final Kalshi binary results; independent official outcome checks and historical consensus reconstruction are pending. Their closing dates are not certified first-public-signal times.

## Label quality and timing findings

Four benchmark-linked final platform labels were retrieved directly (three Kalshi, one Manifold), all matching the saved provider labels. Eight official/secondary outcome readings are recorded separately; agreement on the binary value does not approve the timing or exact target.

The Bulgarian provider date is October 26, while the corroborating report describes a November 1 runoff and the live market closes November 2. Its provider timing is quarantined for review. Florida’s live contract title differs from the pinned title; the legislative identity must be checked despite the state bulletin supporting approval of Amendment 3. Polymarket Gamma did not return the requested condition IDs, a slug probe returned no record, and a CLOB probe returned HTTP 403. Those live settlements remain unverified; official outcome readings are separately recorded where available.

## Dataset protection and next work

Existing reserve partitions are preserved: 21 future training candidates, 11 future test reserves and 2 future validation reserves. Nine records flag proposed family groups spanning existing reserve partitions; three flag short market-close leads. Resolve family membership before assignment or generation. The two new direct-platform candidates remain unassigned, not silently added to training or test.

The staged checkpoint stubs contain dated question text and crowd/market values, not complete archived source packets. External source leads and archive requests are a research queue. No newly discovered external source has been admitted to a forecasting packet yet. Published analyst reasons, source independence and exact pre-cutoff capture contents remain to be reviewed. Outcome audit files are explicitly forbidden as forecast inputs.

More recent events permit a wider range of older model releases, but do not eliminate leakage risk. Verify immutable model versions predating the forecast checkpoint, rather than relying on release names or assumed training cutoffs. No model calls, fine-tuning or paid inference were used in this expansion.

Reproduce: `python discover_independent_events.py`; `python audit_expansion_labels.py`; `python discover_direct_politics.py`; `python prepare_expansion_research.py`. Live API results may change. All active original-round commits and retrieved-response hashes are retained.

## Research packet preparation

Prepared 99 dated checkpoint research stubs and 125 archive lookup requests. Four initial Wayback availability probes found one pre-cutoff capture metadata match; the other three found no eligible capture. No archived payload from this expansion has been approved or admitted. Availability metadata alone is not sufficient evidence.

Validation: 84 automated tests pass, including split preservation, scope exclusions, original-publication timing, outcome separation and direct-candidate admission gates. No model calls or paid API requests were made.

## Evidence assembly update

See [EVIDENCE_ASSEMBLY.md](EVIDENCE_ASSEMBLY.md): 53 capture-bound summaries, 101 review-only checkpoint packets, and narratives for all 36 events. Twenty-seven events have some reviewed evidence; twelve have both facts and analyst arguments at a pre-bound checkpoint. Nine remain without an admitted source. No model generation or training is approved. All 90 tests pass.
