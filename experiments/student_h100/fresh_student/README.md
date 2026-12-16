# Fresh Codex to Qwen3.5-2B, paired history validation

Run from a dedicated checkout on the shared H100 VM with FORECAST_SCRATCH pointing to the existing student environment and model cache.

    bash experiments/student_h100/fresh_student/submit.sh

Keep that checkout until the job finishes. One four-hour Slurm job trains a new rank-16 LoRA adapter using the original trainer, seed 42, 3 epochs, effective batch 16, learning rate 0.0001. Only the assistant turns contribute to loss. The verified fresh_teacher/revised/train.jsonl file supplies all 2,061 training examples. No existing adapter is used as initialization. The base revision is pinned in train.py.

Before fitting, verify the repairs, export hash, disjoint families and validation prompts. Use greedy decoding with thinking disabled and a 512-token output limit. For 366 checkpoints, supply the immediately preceding same-event numerical block, timestamp and E09C comparison instruction alongside the current packet. Both blocks must exist. For 133 other cases reuse the standard forecast. Both arms get the full current quote. No earlier market quote is appended.

Primary endpoint is standard minus comparison Brier across all 499 validation checkpoints, averaging within each of 33 families then weighting families equally. Positive favors history. Secondary outputs include checkpoint weighting, comparisons to the crowd, history-eligible cases and history excluding Brazil elections. Each failed parse falls back to the current quote for the primary analysis. Also report complete pairs. Paired 95% intervals resample whole families 10,000 times with seed 42. The combined intervention cannot separate instructions from data. Validation has been used for prompt development. The test split remains reserved.

Results are under ~/forecast-results/fresh-history-2b-v1 including logs, adapter, predictions.json and scores.json. Scratch holds training checkpoints every 25 steps. On timeout run the same submit command in the same checkout. A completed adapter is checksum-checked and reused. Inference resumes from saved batches. No automatic resubmission. CPU checks run with python experiments/student_h100/fresh_student/test_cpu.py.
