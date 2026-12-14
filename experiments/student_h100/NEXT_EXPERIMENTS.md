# Ordered experiment queue · 14 December 2026

Snapshot following [784](job784/) and [785](job785/). Run one at a time and record each decision. Separate validation exploration from confirmation. Retain the original forecasts, splits, adapter and frozen follow-up. No new job was submitted with this queue.

## Completed

- E01 · [Paired effects](job785/paired.csv). All four overall intervals include zero.
- E02 · [Subgroups](job785/categories.csv). The political response gap is +0.45010 by checkpoint. The timeline-only estimate uses just two families. The student's gain from numbers flips sign without Brazilian elections.

- E03 · [27B failure review](job784/E03.md). Eight repeated errors expose a missing contract start date.

- E18 · [Political reversals](job785/E18.md). Extreme jumps fell from 37 to 3. All three student jumps occurred at a clipped upper quote.

- E28 · [Blinded Codex review](e28/README.md). Higher written quality across 499 pairs. Adjustment justification remains uncertain.

## Remaining work

IDs stay fixed when priority changes. Rank 1 runs next. After each result, record the decision and re-rank the remaining work. Add a study only when it can change a decision or resolve an ambiguity in the evidence.

| Rank | ID | Question and comparison | Resource |
|---:|---|---|---|
| 1 | E26 | [Quote endpoints](job785/E26.md). First audit original and perturbed answers at exact 0 and 1 against interior quotes. Then compare 0 vs .001 and 1 vs .999 on the same eligible prompts with both models. Separate clipping, polarity and parse errors. | VM CPU then H100 |
| 2 | E29 | Independent human agreement. Freeze a stratified sample of families, domains and holds versus moves. Two raters independently score randomized answers before seeing Codex judgments. Report ordinal agreement and paired effects, especially adjustment justification and probability consistency. | Human + CPU |
| 3 | E24 | Contract scope and polarity. Audit all validation contracts blind to outcomes for missing start dates and ambiguous option wording. Compare frozen vs verified pre-quote start times and explicit Yes labels separately and jointly across eligible families. Preserve old evidence with dates. Score paired Brier and contradictions. Treat the two motivating contracts as diagnostics. | CPU + inference |
| 4 | E27 | Poll share substitution. On all eligible election rows, audit exact candidate share matches and rationale errors under natural prices. Compare unchanged prompts with a reminder distinguishing vote share from qualification or victory probability. Separate the motivating cases and report paired losses by family. | CPU + inference |
| 5 | E19 | Prompt and target alignment. Audit the 953 changed training prompts against their original Codex targets before more SFT. Separate formatting, added evidence, removed support and contradictions. Review a stratified sample blind to outcomes, with unchanged controls. Report rates by family. | CPU + review |
| 6 | E20 | Simple crowd control. Can a market-only calibration reproduce the student gain? Fit a single logistic recalibration on training quotes and labels with strict family exclusions. Freeze it before scoring validation. Compare with raw crowd and student, including equal-event and equal-family scores and results outside Brazil. | CPU |
| 7 | E21 | Fresh versus repeated evidence. Pair successive checkpoints within each event. Compare the student’s change in adjustment relative to the crowd with the teacher’s. Separate new measurements, revisions, repeated data and timeline changes. Use job 785 removal effects to check where new data help. Report first checkpoints separately. | VM CPU + review |
| 8 | E12 | Do rationales add value? Train probability-only 2B on the same 2,061 pairs with matched controls. | H100 |
| 9 | E04 | What is reproducible under current Codex settings? Freeze a contemporaneous single-pass control on existing packets. Record exact prompts and model information. | Codex |
| 10 | E05 | V2 prompt only. Hide both prices, assess the settlement metric, contrary evidence and changes since the last checkpoint, then reveal the quote and check whether the signal is already priced. | Codex |
| 11 | E06 | V3 evidence only. Audit target-period nowcasts, first-release uncertainty and comparable data. Pilot GDPNow on eight candidate US GDP rows against the same-ID control. Extend to independent families. | CPU + Codex |
| 12 | E07 | V4 combined. Cross prompt and evidence on identical eligible rows. Compare all four arms and their interaction. | Codex |
| 13 | E25 | Does the reasoning limit cause 27B errors? Rerun matched prompts with original and extended budgets, same revision, final answer allowance and seeds. Compare all sampled rows, with forced status secondary. Include a sensitivity analysis excluding both motivating markets. | H100 |
| 14 | E22 | Numerical placebo. On eligible numeric rows keep instructions, dates, source names and layout fixed. Mask only measured values and numerical summaries. Compare full, masked and job 785 removal arms for both 2B models. Check residual clues and report forecast movement and paired loss. Never invent replacement facts. | H100 |
| 15 | E23 | Does numerical evidence moderate quote following? Complete the missing two cells by perturbing both crowd mentions with data removed, using job 785 clipping and identical inference. Compare quote response with versus without numbers, then the paired difference between models. Report common valid IDs and parse exclusions. | H100 |
| 16 | E08 | Does calculated evidence introduce bias? Compare original packets with derived features on the same IDs, separating direct sources and no-data cases. | CPU + Codex |
| 17 | E09 | Which prompt components matter? Isolate incremental changes, contrary evidence, credibility, dated expert views, crowd reasoning and category-specific numerical guidance. Include first-checkpoint controls. | Codex |
| 18 | E13 | Does family-balanced sampling improve generalisation? Hold teacher, training budget and model fixed. | H100 |
| 19 | E14 | Does explicit numerical reasoning or category-specific supervision transfer? Compare each with ordinary rationale SFT. | Codex + H100 |
| 20 | E10 | Does a 27B specialist add value? Independently check GDP selection and the 25% blend against crowd and Codex before considering selective targets. Original 27B student remains gated. | CPU first |
| 21 | E11 | Finish the interrupted 26-checkpoint political 9B follow-up. Verify recovery and compare against original same-ID 9B and crowd. | Kaggle GPUs |
| 22 | E15 | Confirm the selected teacher on independent families reserved for confirmation, separate from final testing. Require paired improvement over Codex and crowd under both weights and check family influence. | Codex + CPU |
| 23 | E16 | Only if qualified, regenerate aligned teacher rationales and train a replacement 2B. Repeat paired validation, removal and price sensitivity. | Codex + H100 |
| 24 | E17 | Freeze decisions and evaluate once on untouched test data. Report the new independent extension separately. | H100 + CPU |

## Why this order

E26 comes first because all six lowest responses shown in E18 involve exact endpoints. E19 checks what the student actually saw before attributing improvements to rationale supervision. E20 tests a cheap alternative explanation for performance. E21 identifies where updated evidence deserves attention. E12 moves ahead of teacher redesign because it directly tests the value of the training target. Match the requested output format across the two training arms where possible and document unavoidable differences.

E04–E07 form a single controlled comparison and should run consecutively. E22 addresses the missing-data marker in the prior ablation. E23 tests an interaction that the two separate job 785 experiments cannot estimate. Use E19 findings to plan any new training arms, preserving the original E12 control. E10 and E11 address secondary questions. E15–E17 stay last to protect confirmation and testing.

## Analysis rules

For E01 use 462 common evidence rows with the original fallback policy and intersect valid quote pairs before comparing. Resample whole families jointly for both models with 10,000 draws. Report both weights and paired intervals. Marginal intervals alone cannot test the difference. Preserve the outcome-blind stage of each new forecast and use only information available before both quote and checkpoint. Treat the GDPNow pilot and five derived Yemen rows as diagnostics. Predeclare confirmation endpoints and multiplicity handling before seeing fresh outcomes.

Already completed or screened separately: original Claude evidence comparisons, 550-row Qwen run 2, explicit-Yes pilots, 27B generation, Codex student SFT, paired validation, adjustment caps and blends, family omissions, price perturbations, data removal, market momentum, category and central-bank rule screens, and the external frontier comparison. The original 27B-to-2B job skipped training after failing the validation gate. A new prompt or specialist trial does not retroactively change that decision.
