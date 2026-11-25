# BTF-3 SOTA forecast adjustment dataset

This standalone research export contains 1,381 binary questions from FutureSearch BTF-3, licensed CC BY-NC 4.0. The manifest identifies the pinned revision and input and output hashes. Use is subject to the upstream license.

| BTF-3 field | Export |
|---|---|
| `sota_forecast_probability` | `crowd_probability`, divided by 100 |
| `sota_summary_rationale` | `input.analysis` |
| `background` | `input.event_details` |
| `resolution` | `label`, for loss and scoring |
| `date_cutoff_end` | `input.forecast_as_of_utc` |
| `present_date` | `input.provider_present_date_utc` |

The probability field uses the existing crowd-baseline name for compatibility. It comes from a single proprietary AI forecasting system. The analysis is that system's rationale for its own forecast. The export omits the provider's resolution explanation. Source dates, rationales, and binary outcomes are provider-supplied and have yet to be independently verified. The cutoff uses the provider's information-window end so the export does not assume the rationale was available at the more precise reference time.

`examples.jsonl.gz` is an unsplit pool with unique question IDs. Group related questions by underlying event before assigning train, validation, or test. Audit semantic overlap with any evaluation cohort used in another experiment. For scalar LoRA, insert `input.analysis` into the prompt and keep `label` outside it. The original notebook currently omits that field. Two rows have exact endpoint probabilities and will keep their baseline under the current scalar shift implementation.

Rebuild from the repository root with `python build_btf3_sota_dataset.py` using the pinned binary Parquet under `work/btf3/` and the DuckDB dependency in `requirements-btf3.txt`.

Upstream dataset and license are available at [FutureSearch BTF-3](https://huggingface.co/datasets/futuresearch-ai/BTF-3).
