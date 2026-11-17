# Authorized four-model paid comparison

The user said “go ahead” after the four-model price proposal. Execute all four models on the six existing NRSC checkpoint packets. This run has a **$0.50 local cap**, uses only the named models and pinned providers, and permits at most two attempts per stage. No paid tools, web-search augmentation or model substitutions are allowed. This does not authorize unrestricted use of the key's account spending limit.

Models/providers: Llama 3.1 8B (DeepInfra FP8, $0.02/$0.04 per million input/output tokens); Gemma 3 12B (DeepInfra BF16 flex, ceiling $0.05/$0.15); text-only Nemotron 3 Nano (Nebius FP8, $0.06/$0.24); dated GPT-4.1 mini April 14, 2025 snapshot (OpenAI, $0.40/$1.60). Metadata must confirm the pinned endpoint within those ceilings before any calls. All original releases precede every checkpoint. Hosted weights remain unattested; provider precision differs and is recorded.

Use the same six source packets, short system instructions, fresh per-model/per-stage conversations, and before/after-numerical-consensus design. Initial forecasts already see analyst reasoning; they are not independent of human analysis. Withhold explicit human odds and crowd probabilities initially. Then reveal exact-target C1 and the broader-event human forecasts; preserve their distinction. Use a flat output schema with a short cited reason/counterargument, and distinguish the change from M1 from the adjustment relative to C1.

The ten-point disagreement gate and five-point adjustment cap remain. Re-examine already supplied material; no new external archival search is claimed. Show raw updates separately from accepted final values. No unsupported departure should be accepted merely because it improves a known-outcome score. Naive blend=(initial AI+C1)/2. Load labels only in a separate scoring step after all forecasts finish.

The answer cap is 2,048 tokens per request. Nemotron requests non-thinking mode; unsupported settings fail visibly. The other models receive no reasoning parameter. Preserve malformed, truncated and failed responses with their reported costs. Missing forecasts are not replaced with 0.5.

Before each attempt, durably reserve a conservative upper cost from UTF-8 input bytes plus chat framing allowance, the maximum output tokens and provider price ceilings. Reconcile to reported cost when available; unknown charges retain their full reservation. Stop if the next attempt cannot fit within the local cap. This local guard and provider price caps cannot audit a provider's billing system; report actual returned usage and reserved unknown amounts separately. Pricing units for provider max_price are USD per million tokens.

This is a repeated, post-hoc experiment on one event, not a held-out accuracy study or six independent trials. Source completeness and baseline staleness limitations are unchanged. Freeze this protocol before paid calls. Runner: paid_checkpoint_test.py. Directory: runs/nrsc-paid-four-models-2026-11-17. API credentials are never written to files.

## Transient recovery amendment before scoring

After the main run, one Gemma update had two HTTP 429 failures while other cases completed. Permit exactly one additional cooldown recovery attempt for a stage whose recorded failures are exclusively HTTP 429. Preserve the failed file and write a separate recovery record. The prompt, body hash, provider, price ceilings and output cap must match the original. Keep the same global $0.50 ledger cap. This is a transparent third transient attempt, not a silent reset of the main two-attempt budget. No outcome labels were loaded to decide this recovery. No further retry is allowed if it fails.
