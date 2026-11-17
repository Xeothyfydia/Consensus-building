# Older free OpenRouter model search — 17 November 2026

The API investigation found no additional active free historical routes among eighteen plausible older aliases. This is stronger evidence than inspecting the website alone, but is a bounded search rather than proof about every conceivable alias.

## Queries

- Public model catalog: 470 entries.
- Authenticated user model catalog: compared with the public catalog.
- Explicit catalog query `max_price=0`.
- Eighteen historical `:free` IDs queried through the per-model endpoint API.
- The corresponding eighteen ordinary IDs checked for zero-price provider endpoints.
- Three exact historical free IDs tested through chat completions with zero price caps and paid fallbacks disabled.

All eighteen historical free aliases returned metadata with **zero provider endpoints**. Their ordinary IDs had **no zero-price provider endpoints**. Some metadata still recognizes a retired model ID; HTTP 200 on metadata does not mean inference is available.

## Direct inference checks

| Exact ID | Result |
|---|---|
| `meta-llama/llama-3.1-8b-instruct:free` | HTTP 404: unavailable for free; server suggests its paid ID |
| `qwen/qwen3-4b:free` | HTTP 404: no longer available; no provider serves it |
| `google/gemma-3-4b-it:free` | HTTP 404: unavailable for free; server suggests its paid ID |

No paid version was invoked. Failed requests may count against OpenRouter request limits. No forecast or Brier score was produced in this route investigation.

## What remains available in the catalogs

The only fixed free text-model entries listed before May 1, 2026 are:

| Model | Developer release | Existing evidence of usability |
|---|---|---|
| NVIDIA Nemotron 3 Nano Omni | April 28, 2026 | Previously completed our free tests |
| Gemma 4 26B A4B | April 2, 2026 | Previously returned shared-provider HTTP 429 |
| Gemma 4 31B | April 2, 2026 | Previously returned shared-provider HTTP 429 |

The route's catalog-created timestamp is not itself a training cutoff. Developer release/cutoff documentation is preserved in MODEL_CUTOFFS.md and ALTERNATIVE_MODEL.md. Hosted alias weights remain unattested.

`openrouter/free` also has an older catalog timestamp, but it is a dynamic router rather than an old frozen model. It may select a November model, so it cannot enforce a historical training boundary. The explicit filtered catalog does not expose additional older zero-price text routes.

## Implication for the study

Knowing a retired ID does not recover its free capacity. Fixed local checkpoints of older open-weight models such as Llama 3.2 3B or Gemma 3 4B remain a practical way to control model identity without relying on an active free API route. Free weights do not imply free hosted inference. No local model download or deployment was performed by this investigation.

Older models help control leakage; they do not by themselves establish that the forecasting method improves accuracy. That requires an outcome-blind comparison across distinct events. Previously tested newer models can still be used on events whose forecast dates follow their releases, or on future unresolved questions.

Provenance: data/acquisition/older_free_route_investigation.json. Reproduce with investigate_older_free_routes.py and a securely supplied OPENROUTER_API_KEY environment variable.

Official API references:
- https://openrouter.ai/docs/api/api-reference/models/get-models
- https://openrouter.ai/docs/api/api-reference/endpoints/list-endpoints
- https://openrouter.ai/collections/free-models/
