# Source dependence pilot

Question: does discounting repeated mentions of a single observation improve Codex forecasts? A measurement may appear in the timeline, as a data point and in a derived comparison. Repetition could be mistaken for independent corroboration. We test one instruction without removing facts or hiding the price.

Freeze one validation checkpoint per family by minimum SHA256 of dependence-v1/ followed by ID. Include families even if no repetitions occur. The sample targets average family performance at one checkpoint per family. It cannot estimate checkpoint-weighted performance across all 499. No test data. Use both exact crowd mentions and the frozen job 784 messages. The sole intervention inserts NOTE in source_dependence.py before the output instructions. Both arms use the same Codex CLI, medium effort, one fresh ephemeral thread per forecast and no tools. Hash determines order per ID. No imputation. Freeze all 66 responses before opening validation labels.

Primary gain is control Brier minus intervention Brier. Secondary comparison is crowd minus intervention. Paired bootstrap whole families 10,000 times with seed 42. One checkpoint per family gives identical checkpoint and equal-family weights. Inspect minimum leave-one-out gains. A positive lower bound for both and positive gains under every single omission justify only independent confirmation, never automatic replacement. Model recollection, prior validation exploration and limited power remain. Original Codex invocation settings are unknown so the matched control is a new baseline.

Run from experiments/student_h100 with Python 3.10+ and NumPy. Run python -B source_dependence.py to verify packets without labels. With authenticated CLI use python -B source_dependence.py --model gpt-5.4 --out "$HOME/source-dependence-v1". One process only. The alias cannot guarantee the underlying snapshot.

## Hosted execution status

Packet preparation verified 33 pairs with SHA256 1319eecc3d2b155fbd02353f741451159bcc1534901d40535d911ef203f065cf. The first call stopped before any model output with "Error: failed to initialize in-process app-server client: Read-only file system (os error 30)". The default CLI home reports a ChatGPT login but is read-only. An isolated writable CLI home returned "Not logged in". No authentication files were transferred. No forecast, label join or Brier comparison occurred. Resume in an authenticated writable CLI environment. No evidence yet warrants changing the teacher targets.

## Prespecified worker amendment before generation

The CLI produced no answers. Use separate Codex workers without inherited history, two workers at most concurrently. Each arm gets a separate fresh worker for each small identical batch, families in sorted order distributed round-robin over six batches of five or six. The sole instruction difference remains NOTE. Workers can only read their own isolated packet and write their own response file, no external retrieval or prior forecasts. Validate output counts, archive session IDs, assign exact prompt hashes and freeze before opening validation labels. Same scoring and exclusions. CLI medium effort and model snapshot cannot be confirmed for workers. Interaction between different questions within one batch remains possible. No pooling with other experiments.

## Worker results

All 66 answers parsed and were frozen at 67c69b8 before joining validation labels. Reproduce with `python -B source_workers.py score`. Each worker had a unique task path, saved as worker in each record. No platform session UUID was available. Workers received these instructions with their own directory substituted for DIR.

> Read only DIR/packet.json with shell, no other resources. Answer each supplied historical forecasting prompt independently, as of its date only, no outcomes or external lookup. Write answers in order in DIR/out.json as JSON array of strings each containing exactly the two requested RATIONALE and PROBABILITY lines. Report count only.

| Measure | Brier | Gain vs comparator | Paired 95% interval | Minimum gain after one omission |
|---|---:|---:|---:|---:|
| Dependence prompt | 0.132718 | | | |
| Control | 0.133546 | +0.000828 | [−0.001128, +0.003923] | −0.000495 |
| Crowd | 0.141157 | +0.008439 | [−0.000111, +0.020961] | +0.003278 |

The treatment's small improvement over control reverses under one family omission. Both intervals include zero. Do not replace existing teacher rationales on this evidence. These intervals address family sampling, without accounting for variability across worker sessions.
