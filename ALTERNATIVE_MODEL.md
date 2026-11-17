# Alternative historical model — NVIDIA Nemotron 3 Nano Omni

Checked 17 November 2026. This corrects the earlier search conclusion that no alternative free small model had been established: this model was already available in the catalog but its historical developer documentation had not been checked sufficiently.

## Recommendation

Use `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` as the next exploratory candidate. It is an MoE with about 3B active parameters per token, not a 3B-total model. Its name uses 30B-A3B; the current model card lists 31B total parameters including multimodal components. The full weights still need much more memory than a small dense 3B model for local inference.

The NVIDIA model card states:

- **Training-data collection period:** 2019–2025.
- **Public release:** 28 April 2026 on NVIDIA Build, Hugging Face and NGC.
- An **8 May 2026 revision** already contains those statements, preceding our simulated forecast on 10 May 2026 and the NRSC decision window.

Sources:

- Historical developer card: https://huggingface.co/nvidia/Nemotron-3-Nano-Omni-30B-A3B-Reasoning-BF16/blob/24e67ea000b7c2837fc8f9488aa2008524fac8ba/README.md
- Developer launch, 28 April 2026: https://huggingface.co/blog/nvidia/nemotron-3-nano-omni-multimodal-intelligence
- OpenRouter route: https://openrouter.ai/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free

## Why it fits and what remains uncertain

The checked OpenRouter route lists zero prompt and completion prices and NVIDIA as its provider. It therefore uses a different provider from the Google AI Studio route that rejected Gemma requests. Its endpoint name includes `20260428`, consistent with the original release; that name is not an independent attestation of the weights being served.

The training-data period is year-level documentation, not an exact knowledge-cutoff day or training-completion timestamp. It does not establish a guarantee about everything learned from synthetic teachers. The original released checkpoint necessarily existed before the May forecast, which makes it a stronger candidate for this study than a newly released model with an earlier pretraining cutoff alone.

For the strictest retrospective study, pin the public checkpoint revision and weight-file hashes locally, inspect any later weight changes, and keep network tools disabled. OpenRouter does not expose an immutable revision selection matching the Hugging Face commit in this check. The hosted run remains exploratory unless that serving identity is independently established. Do not borrow the text-only Nemotron 3 Nano model's November 2025 post-training cutoff: Omni is a distinct checkpoint.

The single bounded endpoint health check returned **HTTP 200**, content `OK`, and reported **$0 cost**. Its provenance is recorded in `data/acquisition/nemotron_alternative_check.json`. This is not a forecasting result. No benchmark protocol, existing predictions or scores were changed by this search. Future substitution requires an explicit protocol amendment and a fresh run directory so the failed Gemma attempts remain preserved.
