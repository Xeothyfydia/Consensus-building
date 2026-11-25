# Teacher-supervised LoRA pilot

Prepared 315 training packets and 73 validation packets, plus all 40 frozen epoch-2 follow-up packets. One current training question belongs to the follow-up's Colombian presidential election family and was omitted from both training and global-shift fitting for this experiment. The original exports were preserved. The provenance manifest pins their hashes and the source revision. Each packet used only approved background claims and pre-cutoff source proofs. The preparation run checked the underlying payloads, hashes, dates, and supporting extracts. No other packet was rejected.

Codex authored eight pilot replies from the prepared training packets. All eight passed schema, citation-ID, and direction checks. Six recommend no change, one recommends a +0.10 log-odds shift, and one recommends −0.10. The remaining 307 packets have no teacher label and are outside reply supervision. These eight examples are a workflow pilot. The source check validates the input evidence and is not an independent review of teacher judgments. The Codex session had prior project context, so its retrospective annotations do not establish outcome blindness.

## Measured baseline on the same 40 questions

| Forecast | Brier |
|---|---:|
| Raw crowd | 0.131915 |
| Global shift fitted on 315 training outcomes (+0.227 log-odds) | 0.136136 |
| Existing epoch-2 scalar LoRA | 0.127404 |

The scalar values were recomputed from the supplied `epoch2_followup_predictions.jsonl` after joining all 40 rows and checking outcomes, crowd inputs, and event families. The experimental global shift is fit only on the sanitized current training cohort, so its value differs from the original artifact's baseline.

## Execution status

Local preparation, label checks, and baseline alignment ran. This workspace has no CUDA device and no authenticated Colab session. The generative model has not been fine-tuned or scored. There is no measured teacher-LoRA Brier score, rationale score, fallback rate, or estimate of improvement. No paid model calls were made. Retrospective comparisons remain preliminary because a teacher may remember outcomes. No prospective run was available.

Run from the repository root with `python experiments/teacher_lora/prepare.py /tmp/teacher-packets`. Open `notebooks/train_teacher_crowd_lora.ipynb` on a free Colab GPU and upload the six JSONL files it generates, the pilot labels and runtime module in this directory, and the user's original 40-row scalar prediction file. The notebook writes paired Brier differences, event-family bootstrap intervals, validation history, and a blinded rationale review file. The explanation control is the untuned Qwen2.5-0.5B-Instruct checkpoint because the scalar model has no explanation output.
