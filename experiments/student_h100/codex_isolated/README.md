# Paired Codex validation experiment

The two pilot records use separate Codex workers with no inherited conversation, each reading only one temporary packet. The first validation ID in file order was used. Both workers inherited the parent model. The underlying snapshot was not verified. Exclude the pilot from the CLI run and regenerate this pair to keep the interface constant.

Run from experiments/student_h100 using Python 3.10+ with NumPy and an authenticated Codex CLI supporting ephemeral JSON sessions. Set MODEL to a single available model ID, preferably a dated snapshot. Use the same CLI version throughout.

    python -X utf8 run_codex_pairs.py --model "$MODEL" --out "$HOME/codex-pairs-v1" --limit 1
    python -X utf8 run_codex_pairs.py --model "$MODEL" --out "$HOME/codex-pairs-v1"

Run one process only. Each answer gets a separate temporary directory and thread. No tool calls are accepted. The runner checks requested model, CLI version, effort, thread uniqueness and prompt hashes. A model alias cannot guarantee the underlying server snapshot. An error stops the run. Inspect before resuming with the same command. No crowd imputation. The CLI failed to authenticate in the hosted workspace, so only parser and input tests and the separate worker pilot have run.

The primary contrast is hidden minus visible Brier on all 499 validation checkpoints. Report equal-family weighting, political and nonpolitical subsets, and sensitivity excluding six indirect market signals. Positive values favor showing the full stored quote. Whole-family paired bootstrap with seed 42 and 10,000 draws. Labels are loaded only after freezing 998 responses. These are historical questions and model pretraining may include outcomes. Leave test and training untouched.
