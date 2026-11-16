# First pilot: execution works; accuracy hypothesis remains untested

Run date: 16 November 2026. Four prospective ForecastBench event questions; two existing small-active-parameter free models; no training. This is a human-assisted feasibility experiment, not an official ForecastBench submission.

## What ran

- AI 1: Cohere North Mini Code summarizes collected human views and the archived community probability.
- AI 2: both Cohere North Mini Code and NVIDIA Nemotron Nano, separately, forecast with and without the human report and targeted research.
- Four model arms per question: independent, consensus only, extra-research control, and two prong. Archived crowd and simple averaging are additional baselines.
- 32 final forecast outputs plus four consensus reports and four search plans. 40 successful request records, 45 completed API responses including invalid-output retries. All recorded inference costs were $0. Connectivity probes also reported $0 on successful responses.
- Eight model-generated searches were executed manually, with a current-date qualifier. Source notes, exact model inputs, output probabilities, timestamps, catalog metadata and failure codes are saved.
- Six unit tests pass. The artifact audit confirms free-only requests, zero reported cost, no credential string in project files, all forecast arms present, and isolation of human reports from the independent/control arms.

## Forecasts

The table averages the two models' probabilities for readability. It does not average or report accuracy scores. P(YES), not confidence in the methodology. Full per-model outputs are in `runs/pilot-2026-11-16/FORECASTS.md`.

| Event | Archived crowd | Independent | Consensus only | Extra-research control | Two prong |
|---|---:|---:|---:|---:|---:|
| Will the Euro appreciate against the Dollar during 2026? | 19.0% | 7.5% | 10.0% | 6.0% | 9.0% |
| Will Lt Gen Abdel Fattah al-Burhan and Lt Gen Mohamed Hamdan Dagalo "Hemedti" be publicly confirmed to have met in person at any point during 2026? | 11.0% | 2.5% | 2.5% | 2.5% | 2.5% |
| Will the SEC adopt a final rule permitting optional semiannual reporting before January 1, 2027? | 25.0% | 10.0% | 12.5% | 6.5% | 7.5% |
| Will Professor Layton and the New World of Steam be released in 2026? | 78.0% | 90.0% | 90.0% | 90.0% | 90.0% |

Archived crowd probabilities are from 29 October 2026; these are not a contemporaneous expert poll. A model using newer news has an information advantage over that baseline.

## What we can and cannot conclude

We demonstrated that the pipeline can produce distinct, auditable forecasts with existing free models. Targeted research changed 3 of the 8 model-question forecasts relative to consensus-only, and 2 relative to the independent forecasts. Changes are not evidence of improvement. There are no verified outcome labels in this run, so there is no Brier score, accuracy gain, calibration result or significance claim.

The broader expert-consensus hypothesis is not fully instantiated: FX has two institutional point forecasts, SEC has sparse law-firm analysis, Sudan has contextual analysis and an interested envoy, and the game question has no independent expert probability. The numeric human prior is an archived crowd forecast. The game question is useful as a workflow check, not as evidence about expert blind spots.

## Observed failures and limitations

1. NVIDIA assigns exactly 0% to the unresolved Sudan meeting in all four arms. Lack of a confirmed meeting so far is not proof that one cannot happen later. Preserve these outputs as calibration failures; do not clamp or replace them after observing results.
2. FX and SEC search plans ask for future realized observations, such as a December decision or year-end closing price. Retrieval notes explicitly mark those observations unavailable and admit only contemporaneous evidence. The research planner needs better temporal instructions before scaling.
3. Five responses required another attempt to obtain valid JSON/probabilities. Some accepted NVIDIA outputs also return limitations as a string instead of the requested list. These schema warnings are recorded separately; probabilities are preserved.
4. The collected follow-up sources mostly corroborate known information. They do not establish a genuinely overlooked predictor. The official game delay notice records an earlier 2025-to-2026 postponement, not a new delay into 2027.
5. Source packets are short manual paraphrases, with page/open versus search-extract access recorded. Coverage is limited. Some reports are from interested parties or duplicate institutions. No exhaustive consensus search was performed.
6. The extra-research control gets the same new evidence without the human report, but its evidence was selected by a consensus-informed search plan. This does not control every search-selection, compute-budget or prompt-length effect. One sample per condition cannot separate prompt effects from generation variation.
7. Four convenience-selected events are too few for validation. Model knowledge cutoffs are not supplied by the catalog; prospective unresolved events reduce outcome contamination but do not prove a historical cutoff.

## Next evaluation

Preserve this run unchanged. As each event resolves, verify the authoritative outcome and enter it in `data/outcomes.json`, then run `python pilot.py report`. The evaluator uses raw paired Brier scores, averaging model differences within question. It rejects nonbinary labels and resolution timestamps predating forecast completion. It does not infer outcomes from market prices or deadlines.

For a validity study, create a new preregistered run on a substantially larger random sample of unresolved ForecastBench events, obtain fresh independent expert sources, improve temporal planning and schema enforcement, add independent equal-budget retrieval, and repeat model/role assignments. Decide sample size from the variance and smallest meaningful improvement; 100 distinct events is a starting target, not a power guarantee.

## Reproduction and provenance

- See `PROTOCOL.md` for the design fixed before forecasting and `README.md` for commands.
- Official sources: https://www.forecastbench.org/datasets/ and https://www.forecastbench.org/docs/.
- Forecasts were generated after the official 8 November round deadline, so this is not an eligible submission for that round.
- The repository was confirmed private before publication. The API key is absent from all project files.
- Forecast completion (UTC): 2026-11-16T09:39:20.365034+00:00
- Upstream dataset commit: 30c9706dd9d73509660f8983178ebec94afbc8c0
