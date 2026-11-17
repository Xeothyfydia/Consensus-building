# Training data build — 17 November 2026

Budget instruction: **free models only**. No paid inference or fine-tuning job was used for this build.

| Output | Completed |
|---|---:|
| ForecastBench question inventory | 922 events |
| Current-event research cohort | 24 events |
| Original benchmark question rounds recovered | 13 |
| Timestamped checkpoint packets | 305 |
| New archive acquisition checks, two historical windows | 214 |
| Reviewed archived source paraphrases, including prior work | 38 |
| Events with at least one reviewed source | 18 |
| Events with at least two factual sources | 6 |
| Checkpoints eligible for provisional teacher generation | 32 |
| Distinct events in generated records | 2 |
| AI estimates with brief cited rationales | 32 |
| Published-analyst summaries with cited reasons | 32 |
| Rationale repair prompts needed | 0 |
| Explicit provider usage cost entries | 65 |
| Total reported inference cost | $0.00 |
| Training-ready records | **0** |

The generated examples cover USMCA extension and the NRSC campaign-finance case. They do not establish performance across 32 independent events. All initial estimates were generated without analyst predictions, the numerical crowd anchor or outcome labels. Numerical consensus values come from the original dated benchmark crowd/market observations; the model summarizes published analyst reasons separately. No exact-target expert-consensus probability was invented.

All outputs passed format and source-ID checks. A spot check found an unsupported generalization about the age of the evidence. Citation presence therefore cannot be treated as semantic accuracy. Event timing also remains unaudited against the first time each outcome became publicly known. Every row remains excluded from training until those checks and coverage review pass. No approved training export was produced.

Two unapproved raw archive versions were overwritten during the second acquisition pass. Both are explicitly excluded in `payload_integrity_issues.json`; no affected source entered a model packet. Archive payload filenames now include their content hash, and extraction rejects mismatched payloads. A regression test verifies that repeated retrievals of one URL retain both versions.

The repository now has 57 passing tests across the completed suite and added regression test. `remaining_review_tasks.json` identifies per-event source and audit gaps. Coverage is incomplete; these artifacts should not be described as an exhaustive or training-ready dataset.
