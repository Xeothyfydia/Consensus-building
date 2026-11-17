# Cheap historical paid-model candidates

Checked 17 November 2026 through public OpenRouter metadata and developer documentation. **No paid inference requests were sent.** API-key budget limits are not authorization to spend.

All four original model releases predate every NRSC checkpoint, including March 30, 2026. A documented knowledge/data cutoff is not necessarily the exact date when optimization or instruction tuning finished; the pre-forecast public release provides an additional bound for the original released checkpoint. Current hosted aliases still need identity checks.

| Model | Developer-reported cutoff | Original release | Input / output USD per million tokens | Estimated 100 events, two calls each |
|---|---|---|---:|---:|
| Llama 3.1 8B Instruct | December 2023 pretraining | July 23, 2024 | $0.02 / $0.04 | $0.056 |
| Gemma 3 12B IT | August 2024 training-data knowledge cutoff | March 12, 2025 | $0.05 / $0.15 | $0.160 |
| Nemotron 3 Nano, text-only | June 25, 2025 pretraining; November 28, 2025 post-training | December 15, 2025 | $0.06 / $0.24 | $0.216 |
| GPT-4.1 mini, April 14 snapshot | June 1, 2024 knowledge cutoff | April 14, 2025 | $0.40 / $1.60 | $1.440 |

Estimates assume **10,000 input tokens and 2,000 billable output tokens per call**, with two calls per event. Output includes any billed reasoning. This excludes extra analyst-synthesis/search-plan calls, retries, routing/provider differences, credit-purchase fees and taxes. Actual cost scales with tokens and calls. Input/context reuse may lower costs, but no cache discount is assumed.

At these assumptions, rerunning six checkpoints with two calls per model across all four models is approximately **$0.11232** before extras. These are cost projections, not a promise of availability or an authorization to run them.

## Selection

Llama 3.1 8B is the cheapest baseline. Gemma 3 12B offers another open-weight family cheaply. Text-only Nemotron 3 Nano has unusually explicit pretraining and post-training data dates and is different from the Nano Omni and 3.5 Lightning variants already tested. GPT-4.1 mini is the higher-priced general-purpose comparator; it is a reasonable candidate for checking instruction-following and attribution, but superiority in forecasting has not been established here.

A useful first comparison would be Gemma 3 12B, text-only Nemotron 3 Nano and GPT-4.1 mini, with Llama as an additional cheap baseline. Freeze prompts and use a fresh set of distinct events; rerunning NRSC can assess execution but is already post-hoc.

## Endpoint checks and pinning

The ordinary Llama, Gemma and text-only Nano IDs return provider endpoints. Llama's lowest observed quote is DeepInfra at the catalog price. Gemma's endpoint metadata includes a lower $0.04/$0.12 DeepInfra quote as well as the catalog's $0.05/$0.15 pricing; the table conservatively uses the catalog quote. Prices and routing can change, so pin a provider/quantization where appropriate and apply price caps before paid calls.

The explicit ID `openai/gpt-4.1-mini-2025-04-14` returns dated provider endpoints, including OpenAI and Azure at the table price. This was a read-only metadata check, not proof that a paid call will succeed. Prefer the dated ID over a floating family name and verify the returned model/provider. An immutable open-weight revision provides stronger identity evidence than an unverified hosted alias.

The old GPT-4.1 nano alias also appears in the catalog, but its official deprecation documentation creates an availability caveat. It is not included in the recommended four. No silent replacement by a newer model should be allowed.

## Primary documentation

- Llama: https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct
- Gemma cutoff: https://ai.google.dev/gemma/docs/core/model_card_3
- Gemma release: https://blog.google/innovation-and-ai/technology/developers-tools/gemma-3/
- NVIDIA dates: https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16
- GPT-4.1 mini cutoff/snapshot: https://developers.openai.com/api/docs/models/gpt-4.1-mini

Live pricing, endpoint metadata, retrieval hashes and cost assumptions are saved in `data/acquisition/cheap_paid_models_2026-11-17.json`. Reproduce the read-only queries with `research_cheap_paid_models.py`.
