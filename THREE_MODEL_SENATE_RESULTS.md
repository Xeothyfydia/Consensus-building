# Three free models: shared Senate-control test

Simulated forecast: October 25, 2026, 00:15 UTC. Evidence cutoff: 00:00 UTC. The benchmark records outcome **YES**, resolution date 2026-11-04. All three original model releases precede the forecast. This is a different event from NRSC; scores must not be compared across those events as a model ranking.

| Model | Initial AI | Market consensus | Naive blend | Raw updated AI | Accepted final |
|---|---:|---:|---:|---:|---:|
| Cohere North Mini Code | 50.0% | 61.0% | 55.5% | 61.0% | 61.0% |
| NVIDIA Nemotron 3.5 Lightning | 52.0% | 61.0% | 56.5% | 61.0% | 61.0% |
| Recursive Flint | 50.0% | 61.0% | 55.5% | 61.0% | 61.0% |

## Brier scores

Lower is better. Naive blend is the equal-weight mean of the initial AI forecast and the market consensus.

| Model | Initial AI | Market consensus | Naive blend | Raw updated AI | Accepted final |
|---|---:|---:|---:|---:|---:|
| Cohere North Mini Code | 0.250000 | 0.152100 | 0.198025 | 0.152100 | 0.152100 |
| NVIDIA Nemotron 3.5 Lightning | 0.230400 | 0.152100 | 0.189225 | 0.152100 | 0.152100 |
| Recursive Flint | 0.250000 | 0.152100 | 0.198025 | 0.152100 | 0.152100 |

## Model selection and timing

- Cohere North Mini Code: about 3B active, June 9 public release. No explicit training cutoff was found in its inspected developer card.
- NVIDIA Nemotron 3.5 Lightning: about 3B active, August 11 release; declared post-training cutoff May 2026.
- Recursive Flint: about 2.5B active, October 21 release; stated knowledge cutoff June 2026.

A release before the forecast bounds the original released checkpoint, not an unverified current hosted alias. No hosted weights were independently attested. All endpoints were checked to have zero input/output prices; paid fallbacks were forbidden. Health and developer-card provenance are in data/acquisition/three_free_candidates.json.

## Evidence and procedure

The packet contains DDHQ July model inputs/reasoning and an archived YouGov October poll post. Initial calls withhold DDHQ numerical forecasts and the Kalshi baseline. Thus initial AI is not independent of human analysis. The market estimate is 61% from October 9, sixteen days old. DDHQ predicts Republican control, with a different event definition and an older date; no automatic complement is taken. Poll shares are not Senate-control probabilities. Sources are sparse and DDHQ uses markets, so this is not representative independent expert consensus.

The post-consensus task asks for a small bounded adjustment and a short source-cited explanation. No unseen archived material exists in the pool. Keeping the anchor is a conservative procedural outcome, not proof that the model discovered overlooked data.

## Corrections and failures retained

The detailed pass exhausted the 3,500-token budget. The first flat pass revealed that Flint requires reasoning and that the DDHQ probability remained in a limitations note. Those passes are retained as diagnostics. The corrected primary pass removes the stray number, uses fresh calls for all models, a flat schema and an 8,192-token cap. Thinking is requested off for Cohere/Lightning and must remain on for Flint. No outcome labels were loaded before these corrections and forecasts completed.

## Explanations

### Cohere North Mini Code

Initial: Limited evidence: only a July forecast and October poll snapshots; insufficient to determine Senate control probability.

Update: Crowd forecast (C1) is 0.61; own estimate (M1) is 0.5, a 10‑point difference. Since difference >10 points, we re‑examine evidence. H1 (Decision Desk HQ) predicts Republicans maintain Senate control (0.57 for Republicans), not a direct Democratic probability. C1 is a Kalshi market price, not expert consensus. The only new archived poll (A1) provides state vote shares, not Senate control probabilities. No new evidence shifts consensus; keep C1 as best estimate.

Counterargument: M1 argues insufficient evidence, but C1 reflects market price and H1 aligns with Republican advantage, suggesting lower Democratic odds. The 10‑point gap is within acceptable re‑evaluation, but no new data to justify moving away from C1.

Validation errors: []. Review: Accept unchanged crowd forecast; no newly retrieved evidence was claimed.

### NVIDIA Nemotron 3.5 Lightning

Initial: Democrats lead the generic congressional ballot by four points (H1) and YouGov state polls show narrow Democratic advantages in key swing states (A1). The model incorporates market data (Kalshi/Polymarket) that may reflect breaking news ahead of polling. Combined evidence suggests a slight Democratic edge, but uncertainty remains high due to the July vintage of the model and lack of a full state-level model in the polling post.

Update: C1 remains 0.61; no new archived evidence shifts the crowd forecast beyond the five-point adjustment limit.

Counterargument: H1 (0.57) projects Republican control, citing July ballot and Trump approval data, but its vintage and market-embedded inputs limit weight against the October crowd baseline.

Validation errors: []. Review: Accept unchanged crowd forecast; no newly retrieved evidence was claimed.

### Recursive Flint

Initial: No direct exact-event probability was supplied; polling shares and generic ballot data are not probabilities.

Update: M1 was 0.50 with no direct exact-event probability; re-examination of C1=0.61 Kalshi, H1=0.57 GOP forecast, and A1 Democratic generic-ballot leads moved final probability to 0.61.

Counterargument: H1 is July and market-based, not October; A1 lacks methodology; polling is not an event probability.

Validation errors: []. Review: Accept unchanged crowd forecast; no newly retrieved evidence was claimed.

## Usage and limits

Corrected pass usage: {'completed_api_responses': 7, 'failure_entries': [{'error_type': 'JSONDecodeError'}], 'reported_inference_cost': 0.0}

Earlier failures and token-budget experiments are reported separately in scores.json. All source packets, requests, raw outputs and review decisions are retained under runs/. This is one convenience-selected event with a stale numerical baseline; it cannot establish general accuracy, calibration or superiority of a model family.

## Quality review of the corrected pass

All three primary updated answers passed the flat structural checks, and all
three proposed exactly the market anchor. No controller override was needed.
Cohere and Lightning explicitly labelled the update consensus-only. Flint called
it reweighting existing evidence. These explanations are public source-based
rationales, not verified internal decision processes.

Cohere misstated the eleven-point gap as ten points. Flint assigned the generic
ballot input to A1 although it appears in H1; A1 contains state-level polling.
The source separation is therefore improved structurally but not error-free.
The preliminary leaked pass must not be used to credit Cohere with an independent
57% estimate; the corrected result is 50%.

On this YES event the market anchor beats all three initial AI forecasts and all
three naive blends. The updated forecasts tie the market. Lightning has the
lowest initial-AI Brier among these three, but one event is insufficient to rank
models. All scored updated values are actual model proposals, rather than
reviewer replacements.
