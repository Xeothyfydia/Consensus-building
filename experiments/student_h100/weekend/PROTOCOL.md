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
