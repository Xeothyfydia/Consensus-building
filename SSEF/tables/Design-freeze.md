# SSEF experimental design freeze • 16 December 2026

The analysis is closed to new model selection, prompt changes, new events, changes to eligibility or weights, and new experimental arms. Jobs 931 (fresh adapter), 946 (paired validation) and 955 (E17 test) remain in scope. Job 955 submission was reported before this record was prepared. No real E17 scores or outcomes were inspected for this report. The printed synthetic test hash is excluded.

The existing protocol and implementation at [e326b9b](https://github.com/Xeothyfydia/Consensus-building/tree/e326b9bacbdeafa58379fd61b7e20741b61cb040/experiments/student_h100/weekend) govern the analysis. The following is a record of those decisions, not a new protocol.

- Primary result is primary.family.gain95.old_R_vs_crowd from job 955. Positive values favour the original adapter. Report the estimate and both interval limits regardless of sign. Use primary.family.brier for the corresponding scores.
- Report the fresh adapter separately even if it performs better on job 946. Report all secondary comparisons, cutoffs and parse failures. Keep earlier-exposure families out of the primary estimate.
- Retain e17.zip, both raw forecasts, freeze.json, the manifest and the scores. Record any deviations. Do not choose a different analysis after reading results.
- The design lock precedes scoring. The two real prediction files receive their own freeze inside job 955 before outcomes are joined.

## File checksums

SHA-256 from the submitted commit, relative to experiments/student_h100/weekend.

```
579688ebc1e391918aaa75d605f90e877a8aaa179f793dcd0639e08f44a53825  PROTOCOL.md
c27a27f14efc52bb719c3dedc50467193b1c7943b2a098d7997fe7bb7c062e47  blind.json.gz
866a85bb8b21d21ece2f61228e751adfb2872393380d5e7e74f846f101766cf1  blind.lock.jsonl
0292c100232c08c5fe1b2bf4096b71d080e42bdb6bca737de2663b4e2ae44195  e17.py
afe71e8ddb7753fb457d1a0aa5db3017747ffe2d1c924cd5f1f1ff86857daf90  job.sbatch
127cd7cb4954059f12dc88d4c185e1b999c8db20540a304acc84d1369504c1c3  submit.sh
0b0c9c7d99552f273a03367d454b38714710e3a2e914c7107c8717bc1cc094ca  ../e09r_pair/run.py
a8ee5177a1c9cdde765096a2f36f5c462968ad5fccda57f4173b2ad76578e319  ../validate.py
716caddb996332ce4c27a64610c808df150b0638c6495818fd5ce2f89021c1c8  ../reproducibility-v1/adapter/adapter_model.safetensors
```
# E09R blind evaluation v1

This is a pre-outcome lock for the enriched overlay. Run python blind.py with Python 3.11 or newer, assertions enabled and the source commit d701229f44b37130faca9626af015f555af9a3be available locally. The lock fingerprints every routed input. Never regenerate it to accommodate a failed check. The template retains the E09I A system, guide and closing text at 6ac94d7. The evidence renderer explicitly labels availability bounds and preserves both crowd references at stored precision. Dates use the prior release rule in README.md. Preserve first occurrences of identical lines. No derived files, version identifiers or flight numbers. Indirect evidence and possible semantic duplication remain limitations.

Exclude 93 first checkpoints because a previous block is required. Compare the entire eligible rendered block with the previous checkpoint of that event. Use full when nonempty and different, otherwise remove the evidence lines and insert [No data supplied.]. This is R. P substitutes the crowd forecast on the removed route. Every numerical-change interval is on the full route. The other 44 full cases reflect other packet changes.

The 239 IDs in earlier_ids.txt come from the checkpoint_id field only of experiments/multi_checkpoint_step1/test_predictions.jsonl at 99c317ff61e953696753096869f12d3c1a32a0af. Separate every family represented there. This screen cannot rule out all historical exposure or model pretraining leakage.

| Cohort | Families | Subsequent checkpoints | Full | Removed | Changed numerical reading |
|---|---:|---:|---:|---:|---:|
| Primary | 34 | 149 | 46 | 103 | 36 |
| Earlier baseline family | 32 | 201 | 98 | 103 | 64 |

Primary endpoint is crowd Brier minus original Codex-trained 2B R Brier averaged within each primary family and then equally across families. Report paired percentile bounds from 10,000 whole-family draws with replacement, NumPy default_rng seed 42. Keep the original adapter primary regardless of validation rankings. Secondary analyses include job 931 R, both P variants, checkpoint weighting, numerical changes and the earlier baseline cohort. No pooling new event candidates. Report all signs and uncertainty.

Before any scoring, run both adapters with the pinned model and parser from e09r_pair at 6ac94d7, greedy decoding, thinking off, 512 new tokens, identical batch order and hardware. Record versions, adapter hashes and exact inputs. Reject truncation of inputs. Preserve cutoff or unparsable answers, count them and fall back to crowd. Stop on missing IDs or unresolved labels. Freeze both prediction files and their checksums before joining outcomes. Report departures separately. No model forecasts or scores are part of this lock.
