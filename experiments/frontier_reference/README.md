# External AI forecasting benchmarks

Use these scores as reference points only. An empirical competitor can lose to the market. Its Brier score cannot bound achievable performance. No reference probabilities enter training or student prompts.

## BTF-3

[FutureSearch BTF-3](https://huggingface.co/datasets/futuresearch-ai/BTF-3) supplies a proprietary system forecast. The [local export](../../training_data/btf3_sota_v1) calls this probability crowd_probability for compatibility. It is an AI prediction. The pinned 1,381 questions give Brier 0.118961 overall and 0.113755 on the separate 147-question BTF test. No normalized exact question matches were found with our validation questions. A normalized text screen of 20,984 ForecastBench question entries through May 30, 2026 also found zero exact BTF matches. Different wording may hide equivalent contracts.

The [live BTF-3 leaderboard](https://evals.futuresearch.ai/#btf3) describes 2,015 binary questions, a different population from the pinned export. Binary Brier for FutureSearch SOTA was 0.112, Claude Opus 5 xhigh 0.116, Claude Opus 4.8 xhigh 0.130 and GPT-6 Astra low 0.137. The provider describes SOTA as a synthesis of multiple runs. Training cutoffs vary. [BTF-3 Open](https://evals.futuresearch.ai/btf3-open) publishes worked examples and a separate benchmark. One example overlaps the pinned export (2cf7cee6-fa34-5db2-8a7c-cd94d29b41d4). Selected examples cannot estimate a ceiling.

## ForecastBench matched market analysis

[ForecastBench](https://www.forecastbench.org/datasets/) by Karger et al., [dataset and CC BY-SA 4.0 license](https://github.com/forecastingresearch/forecastbench-datasets). The matched data are an adaptation under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Download the [processed archive](https://www.forecastbench.org/assets/data/processed-forecast-sets/processed_forecast_sets.tar.gz) and run python compare.py processed_forecast_sets.tar.gz with NumPy. The archive changes over time. The script requires the recorded SHA256. matches.json preserves the selected probabilities, round dates and validation IDs.

Only three validation checkpoints shared a calendar date with each selected model. Dates do not establish publication times. For a broader exploratory comparison use the most recent common due date 1–14 calendar days earlier, matching source and exact market ID. Exclude imputed forecasts. Use zero-shot with freeze values across three vendors with broad coverage. Round dates are nominal, with no guarantee of public availability at the checkpoint. Compare against the market on the due date. The later project crowd is descriptive only.

| Forecaster | 33 checkpoints | 29 distinct event-rounds | Equal family, 33 checkpoints |
|---|---:|---:|---:|
| Same-round market | 0.107490 | 0.115890 | 0.104313 |
| Gemini 3.1 Pro preview high | 0.125967 | 0.135624 | 0.124928 |
| GPT-5.5 | 0.127022 | 0.136553 | 0.123010 |
| Claude Opus 4.7 1024 | 0.184524 | 0.178469 | 0.279457 |
| Arithmetic mean | 0.135631 | 0.142585 | 0.151282 |

28 markets and five families. Brazil elections and US–Iran–Israel account for 29/33 checkpoints. The market wins under all three summaries. report.json gives market minus model loss with paired 95% family bootstrap intervals (10,000 draws). Five clusters make these intervals fragile. Repeated event-rounds count once in unique_rounds, retaining the last matching row in input order. Do not compare to the 499-row student score or pick a winner per resolved question.
