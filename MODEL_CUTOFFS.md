# OpenRouter models with documented cutoffs

Checked 17 November 2026 against the live OpenRouter model catalog and developer
model cards. No inference requests were made and no paid models were invoked.

| OpenRouter model ID | Developer-documented cutoff | Size | Current route |
|---|---|---|---|
| `google/gemma-4-26b-a4b-it:free` | January 2025, pretraining | 25.2B total / 3.8B active | Free |
| `google/gemma-4-31b-it:free` | January 2025, pretraining | 30.7B dense | Free |
| `meta-llama/llama-3.1-8b-instruct` | December 2023, pretraining | 8B | Paid |
| `meta-llama/llama-3.2-3b-instruct` | December 2023 | 3B | Paid |
| `meta-llama/llama-3.2-1b-instruct` | December 2023 | 1B family variant | Paid |
| `google/gemma-3-4b-it` | August 2024 | 4B | Paid |
| `google/gemma-3-12b-it` | August 2024 | 12B | Paid |

## Sources

- [Google Gemma 4 model card, Training Dataset](https://ai.google.dev/gemma/docs/core/model_card_4): January 2025 pretraining cutoff; parameter sizes.
- [Gemma 4 launch](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/): 2 April 2026 release.
- [OpenRouter Gemma 4 26B free](https://openrouter.ai/google/gemma-4-26b-a4b-it:free): free route, listed 3 April 2026.
- [OpenRouter Gemma 4 31B free](https://openrouter.ai/google/gemma-4-31b-it:free): free route, listed 2 April 2026.
- [Meta Llama 3.1 model card](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct): December 2023 pretraining cutoff, static model, released 23 July 2024.
- [Meta Llama 3.2 model card](https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct): December 2023 cutoff in the 1B/3B model table.
- [Google Gemma 3 model card](https://ai.google.dev/gemma/docs/core/model_card_3): August 2024 training-data cutoff.
- [Live OpenRouter catalog](https://openrouter.ai/api/v1/models): availability and prices. Selected metadata snapshot is saved in `data/model-cutoffs-2026-11-17.json`.

The catalog has null knowledge_cutoff fields for both Gemma 4 free routes. This is
missing metadata, not evidence that the developer has no documented cutoff.
Conversely, a populated catalog date is not a guarantee about all post-training.
Use month precision from developer documentation; do not turn it into a guaranteed
exact final day of training.

## Recommendation for the retrospective pilot

Use `google/gemma-4-26b-a4b-it:free` as the first free small-active-parameter
candidate. It has a documented pretraining cutoff and a pre-existing public
release. Choose historical ForecastBench forecast dates after its April 2026
release/listing (May 2026 onward provides a convenient buffer), with outcomes
resolved before the present test date. January 2025 alone is not a sufficient
boundary because later instruction tuning may introduce newer facts.

The 31B free variant is a larger alternative from the same family, not an
independent model-family replication. Free-route availability is not a successful
inference check: the earlier pilot encountered a rate limit on the 26B route.
Do not silently fall back to a paid alias if it is unavailable.

For older event windows, Llama 3.1 8B is an inexpensive paid alternative, not
authorized for inference under the current free-only constraint. Its developer
documents a static release in July 2024. Paid routes are listed for comparison
only; none was called.

Before running, pin the exact served model/provider version as far as the API
permits, verify the provider has not substituted a later fine-tune, disable web
plugins and tools, and supply only an archived pre-forecast evidence corpus.
Release-before-event is stronger evidence than a pretraining cutoff, but does not
by itself verify what a hosted endpoint currently serves. Model self-reported
cutoff dates are not evidence.

This research does not alter the completed prospective pilot or its model IDs.

## Follow-up: alternative established on 17 November 2026

The later targeted audit found a suitable additional exploratory candidate:
`nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`. NVIDIA reports training-data
collection during 2019–2025 and release on 28 April 2026. Both statements appear
in a model-card revision from before our May 10 forecast. This is not an exact
all-stages cutoff or an attestation of OpenRouter's current served weights.
See [ALTERNATIVE_MODEL.md](ALTERNATIVE_MODEL.md) for historical revision links,
free-route metadata, endpoint health-check provenance and the corrected earlier
search conclusion. Do not confuse Omni with the separate text-only Nano model.
