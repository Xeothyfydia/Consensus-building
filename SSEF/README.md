# Guide to the SSEF experiments

[Overview](../README.md) · [Downloadable results](tables) · [Source revisions](CATALOG.md) · [Checksums](SHA256SUMS)

## 1. Find the data

A checkpoint is one dated forecast of an event. The same event can appear at several checkpoints. Related events form a family. The [checkpoint index](data/checkpoints.csv) joins the study by checkpoint ID and records which analysis uses each row.

| Split | Checkpoints | Events | Families | What to use |
|---|---:|---:|---:|---|
| Eligible training | 2,061 | 426 | 184 | [Original teacher export](../training_data/multi_checkpoint_teacher/train.jsonl) filtered to the eligible IDs in the [revised export](../experiments/student_h100/fresh_teacher/revised/train.jsonl) |
| Validation inventory | 499 | 101 | 33 | [Validation records](../training_data/multi_checkpoint_teacher/validation.jsonl) |
| Matched validation | 324 | 91 | 30 | [Evidence changes and predictions](../experiments/student_h100/e09v/cases.csv) |
| Enriched test inventory | 443 | 93 | 66 | [Inventory and evidence review](../research/test_enrichment) |
| Primary test | 149 | 40 | 34 | [Frozen prompts and routing](../experiments/student_h100/weekend) |

The matched rows are subsets. Do not add them to the inventories. Test routing excluded 93 first checkpoints and separated 201 later checkpoints from 32 families represented in an earlier evaluation. The remaining 149 form the primary comparison. Family screening cannot rule out exposure through model pretraining.

Use the [market inventory](tables/market-inventory.csv), [training and validation inputs](../experiments/teacher_cpu_preflight/inputs.jsonl.gz) and [test evidence protocol](../research/test_enrichment/PROTOCOL.md) to trace inputs. Read JSONL one record per line. Each model call starts with a fresh prompt. History experiments supply previous information explicitly. Keep [training outcomes](../experiments/student_h100/feedback/train_labels_DO_NOT_PROMPT.json), [validation outcomes](../experiments/student_h100/validation_labels_DO_NOT_PROMPT.json) and [test outcomes](../experiments/student_h100/e17b/outcomes.json) out of forecasting prompts. Scored tables already contain outcomes.

## 2. Understand the comparisons

- **KD** trains a student to reproduce teacher rationales and probabilities. **OAKD** adds supervision on whether the teacher’s adjustment helped or hurt relative to the crowd during training. [Feedback procedure](../experiments/student_h100/feedback/README.md)
- **Full** presents the eligible evidence block. **E09R** compares it with the previous checkpoint of the event. The student receives the entire block if it is nonempty and changed, including changes other than new measurements. Otherwise it receives a missing-data marker and still forecasts. **E09P** instead returns the crowd on that route.
- **Cap** limits a proposed shift from crowd probability p to ±0.2p(1−p). This reaches 5 percentage points at p = 0.5 and leaves smaller shifts intact. Some [earlier explorations](analysis) replaced the magnitude entirely. Use the ceiling rule above to reproduce the reported cap.
- **Family Brier** averages squared errors (forecast probability minus binary outcome, squared) within each family and then weights families equally. Checkpoint Brier weights each row equally. Unparseable forecasts fall back to the crowd in the main replay. Positive gain means lower error than the stated comparator.

## 3. Trace a result

| Question | Methods and predictions | Results |
|---|---|---|
| How did the teachers forecast? | [Paired validation](../experiments/student_h100/codex_fresh), [training target audit](../experiments/student_h100/fresh_teacher/revised) | [Teacher comparison](tables/Codex-split-comparison.xlsx) |
| What did the models see and say? | [Example prompt packet](teachers/e17f/00a/in) and [responses](teachers/e17f/00a/out), [crowd hidden](teachers/e17g) | [E17F](tables/E17F.xlsx), [E17G](tables/E17G.xlsx) |
| How was gating developed? | [E09I](../experiments/student_h100/E09I.md), [removal ablation](../experiments/student_h100/e09m), [E09R](../experiments/student_h100/e09r), [price history](../experiments/student_h100/price-history) | [E09 series](tables/E09-results.xlsx), [history](tables/A40-history.xlsx) |
| Did the selected method generalise? | [H100 paired validation](../experiments/student_h100/e09r_pair), [locked E17 and earlier runs](../experiments/student_h100/final-results-v1) | [Primary and overlap scores](data/locked.json), [family breakdown](tables/E17-families.xlsx) |
| How did prompts, evidence and model size matter? | [E17B](../experiments/student_h100/e17b), [E17C and E18](../experiments/student_h100/final-results-v2), [E17D/E](../experiments/student_h100/e17de), [framing](../experiments/student_h100/framing) | [Student workbook](tables/Student-results.xlsx), [cap audit](tables/E09R-cap-audit.xlsx) |
| Did the effects transfer to other students? | [Conservative 4B runs and feedback](../experiments/student_h100/weekend-results-v1), [neutral and smaller models](../experiments/student_h100/completed-dec21), [S2](../experiments/student_h100/oakd-results) | [Scores](tables/Scores.csv), [paired contrasts](tables/Contrasts.csv), [family losses](tables/Families.csv), [0.8B follow-up](tables/Qwen08-KD-OAKD.xlsx) |

Teacher follow-ups E17F/G are exploratory. Original and revised identify prompt or training conditions. Exact historical hosted model versions cannot be inferred from those labels. Archived workbooks cover different dates and subsets. Use the [replay outputs](data) for the two comparisons on the front page.

## 4. Read the cross-model tables

In [models.csv](data/models.csv), 2B is the original Qwen3.5-2B KD student on A40. G, Q and L denote Gemma 3 4B, Qwen3.5-4B and Llama 3.2 3B on H100. S denotes Qwen3.5-0.8B in the wider archive. Suffixes 0–4 indicate base, original KD, original OAKD, revised KD and revised OAKD, respectively.

The conservative-prompt summary uses 2B, G1–4, Q1–4 and L1–4. It excludes base models and the 0.8B experiments. These are 13 configurations sharing data and architectures. Each configuration receives equal weight. The percentage reduction is 100 × (mean baseline loss − mean strategy loss) / mean baseline loss. The [replay](reproduce.py) resamples entire families jointly across configurations 10,000 times with seed 42. The low and high columns are percentile limits for absolute Brier gain. The improved column counts configurations with a lower score.

### December 23 update

The [13-configuration workbook](tables/Students-13.xlsx) adds the [L2 and L4 archives](../experiments/student_h100/llama-oakd-results) to the original 11. Historical workbooks and the pinned [previous release](https://github.com/Xeothyfydia/Consensus-building/tree/5aef6ab3d9809980543e91031f4afaaea9ffaac1) retain their original scope.

- [Strategy contrasts](data/effects.csv) and [individual results](data/individual.csv) use conservative prompts. Full means all eligible evidence. E09R means evidence gating. A suffix of _cap denotes 5 pp and _cap1 through _cap4 denote 1–4 pp. Each maximum of k pp gives a limit of 0.04 × k × p(1−p). The heading significant indicates a pointwise interval excluding zero in either direction.
- [KD comparisons](data/kd.csv) use KD as the baseline and OAKD as the alternative. Llama both weights the two teacher pairs equally. All matched pools six pairs across Gemma 4B, Qwen 4B and Llama 3B. The 2B entry has no matched OAKD run in this analysis. [Llama scores](data/llama.csv) include both prompts and parse counts.
- The combined 5 pp strategy improved mean Brier by 3.25% on validation and 1.58% on test relative to full evidence. Neither interval excludes zero. Compared with uncapped gating the cap improved validation by 3.68% and test by 0.85%. Both intervals include zero.
- All intervals are exploratory and unadjusted for multiple comparisons. A [200,000-draw numerical check](data/sensitivity200k.csv) of borderline validation contrasts changes the lower limit for L4 versus L3 with gating from −0.000008 to +0.000066. The pooled Llama gain remains positive and the 13-configuration cap interval still includes zero. These draws measure resampling sensitivity on the same data.

## 5. Rerun an experiment

Start with the [CPU instructions](../README.md#check-the-results-on-a-cpu). For training and inference use the exact revision in the [catalogue](CATALOG.md). Historical scripts check hashes of shared files, and the combined archive includes later versions. For example, run the E17C test in a separate checkout from the repository root.

```bash
git fetch origin codex/h100-e17c
git worktree add --detach ../e17c-replay 37d3d46351b8f3490ad07673d2fe798c8342e336
(cd ../e17c-replay && python experiments/student_h100/e17c/test_cpu.py)
```

GPU launchers assume the original cluster layout. Review the cache, scratch paths, job dependencies and Slurm settings before submission. See [Gemma](../experiments/student_h100/gemma), [Qwen 4B](../experiments/student_h100/qwen4), [Llama and Qwen 0.8B](../experiments/student_h100/smallpair), [revised Qwen 2B](../experiments/student_h100/fresh_student) and [outcome feedback](../experiments/student_h100/feedback). The H100 environment used Transformers 5.5.4, PyTorch 2.10 and PEFT 0.19.1. Obtain base weights separately, including gated model access where required. Hardware and decoding differences can change outputs. Archived analysis ZIPs may refer to original workspace paths.

**Coverage limits.** The archive contains the results available at publication. No completed archive was located for the A40 ungated Qwen 2B OAKD comparison or the A40 base 2B test. Qwen 0.8B S4 was cancelled. Missing results are excluded from the summary. No new GPU training or held-out model selection was performed for this archive.
