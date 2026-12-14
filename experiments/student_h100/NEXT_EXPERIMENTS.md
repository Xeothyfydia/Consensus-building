# Ordered experiment queue · 14 December 2026

Snapshot following [784](job784/) and [785](job785/). Run one at a time and record each decision. Separate validation exploration from confirmation. Retain the original forecasts, splits, adapter and frozen follow-up. No new job was submitted with this queue.

| Order | Open question or remaining work | Resource |
|---:|---|---|
| 1 | Did fine-tuning change the benefit of hard numbers or sensitivity to price? Compare paired student minus base effects on common IDs from 784/785. | VM CPU |
| 2 | Where do the effects occur? Split by politics, GDP, evidence type and family. Repeat without Brazil elections and one family at a time. | VM CPU |
| 3 | Why did 27B lose? Audit the 20 largest excess losses for Yes/No inversions, unsupported claims, double counting and rationale disagreement. Compare forced vs natural endings, quote bands and time remaining. | VM CPU + review |
| 4 | What is reproducible under current Codex settings? Freeze a contemporaneous single-pass control on existing packets. Record exact prompts and model information. | Codex |
| 5 | V2 prompt only. Hide both prices, assess the settlement metric, contrary evidence and changes since the last checkpoint, then reveal the quote and check whether the signal is already priced. | Codex |
| 6 | V3 evidence only. Audit target-period nowcasts, first-release uncertainty and comparable data. Pilot GDPNow on eight candidate US GDP rows against the same-ID control. Extend to independent families. | CPU + Codex |
| 7 | V4 combined. Cross prompt and evidence on identical eligible rows. Compare all four arms and their interaction. | Codex |
| 8 | Does calculated evidence introduce bias? Compare original packets with derived features on the same IDs, separating direct sources and no-data cases. | CPU + Codex |
| 9 | Which prompt components matter? Isolate incremental changes, contrary evidence, credibility, dated expert views, crowd reasoning and category-specific numerical guidance. Include first-checkpoint controls. | Codex |
| 10 | Does a 27B specialist add value? Independently check GDP selection and the 25% blend against crowd and Codex before considering selective targets. Original 27B student remains gated. | CPU first |
| 11 | Finish the interrupted 26-checkpoint political 9B follow-up. Verify recovery and compare against original same-ID 9B and crowd. | Kaggle GPUs |
| 12 | Do rationales add value? Train probability-only 2B on the same 2,061 pairs with matched controls. | H100 |
| 13 | Does family-balanced sampling improve generalisation? Hold teacher, training budget and model fixed. | H100 |
| 14 | Does explicit numerical reasoning or category-specific supervision transfer? Compare each with ordinary rationale SFT. | Codex + H100 |
| 15 | Confirm the selected teacher on independent families reserved for confirmation, separate from final testing. Require paired improvement over Codex and crowd under both weights and check family influence. | Codex + CPU |
| 16 | Only if qualified, regenerate aligned teacher rationales and train a replacement 2B. Repeat paired validation, removal and price sensitivity. | Codex + H100 |
| 17 | Freeze decisions and evaluate once on untouched test data. Report the new independent extension separately. | H100 + CPU |

For #1 use 462 common evidence rows with the original fallback policy and intersect valid quote pairs before comparing. Resample whole families jointly for both models with 10,000 draws. Report both weights and paired intervals. Marginal intervals alone cannot test the difference. Preserve the outcome-blind stage of each new forecast and use only information available before both quote and checkpoint. Treat the GDPNow pilot and five derived Yemen rows as diagnostics. Predeclare confirmation endpoints and multiplicity handling before seeing fresh outcomes.

Already completed or screened separately: original Claude evidence comparisons, 550-row Qwen run 2, explicit-Yes pilots, 27B generation, Codex student SFT, paired validation, adjustment caps and blends, family omissions, price perturbations, data removal, market momentum, category and central-bank rule screens, and the external frontier comparison. The original 27B-to-2B job skipped training after failing the validation gate. A new prompt or specialist trial does not retroactively change that decision.
