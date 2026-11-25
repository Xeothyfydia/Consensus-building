# BTF-3 scalar LoRA rationale ablation

The pinned BTF-3 binary export has 1,381 rows. The raw baseline is the provider's SOTA AI forecast. The experiment uses the provider's binary outcome for Brier supervision. A rank-8 adapter and zero-initialized scalar head predict a shift between −0.5 and +0.5 log-odds with an L2 shift penalty. Each arm uses the same seed, rows, and prefix tokens. The rationale arm appends the provider analysis, with at least 256 token positions reserved. The run reports partial and full omission of rationale tokens. Validation selects each checkpoint, including a raw-baseline fallback.

The pinned split contains 1,062 training, 172 validation and 147 test questions. Shared topic clusters and high similarity in the question or resolution rules form groups before the split. This catches many related questions and is an approximation of event families. Semantic duplicates may remain. Provider outcomes and rationales have not been independently audited.

## Measured test baselines

| Forecast | Brier |
|---|---:|
| Raw SOTA | 0.113755 |
| Training-fitted global shift | 0.114047 |
| Training-fitted Platt scaling | 0.113539 |

Both LoRA arms are pending a GPU run. No LoRA gain or truncation rate has been measured. There was no CUDA device in the workspace.

Open the Colab notebook and upload `run.py`, `split_manifest.json.gz` and `training_data/btf3_sota_v1/examples.jsonl.gz`. The notebook downloads the report, including per-question squared errors and paired comparisons with event-group bootstrap intervals. The original crowd-forecast dataset and evaluation exports are separate from this experiment.
