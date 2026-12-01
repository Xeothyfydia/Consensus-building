# Multi-checkpoint timeline dataset (in progress)

Each event gets a dated timeline of material changes and 3 to 5 checkpoints. At a checkpoint the model sees only the question, the rules, a short background pinned before the first checkpoint, the timeline entries whose source is at least 24 hours older than the checkpoint, and the crowd probability at that time. It outputs a log-odds shift to the crowd probability, scored by Brier against the outcome (same target as the scalar-head LoRA).

Full design: https://claude.ai/artifact/1VeP3KV6qLBZYiGQmmUR4x

Fixed so far (Dec 1 2026):
- Prompt cap: 2,048 Qwen2.5 tokens per checkpoint (about 25 timeline entries).
- Checkpoints at 10/30/50/70/90% of [max(market open, decisive bound - 180 d), decisive bound - 1 d], snapped to 00:00 UTC, at least 7 days apart, minimum 3 per event, window at least 42 days.
- Crowd value: last daily price at or before the checkpoint, at most 7 days old; Kalshi uses the bid/ask midpoint and drops spreads above 0.10.
- Timelines are built forward from daily Wikipedia revision diffs, with archived news only to fill gaps.
- Events come from the verified single-cutoff set and keep their family's split. The single-cutoff splits, validation and epoch-2 sets are not changed.

Files:
- `candidate_screen_train.json`: every train event with a Kalshi, Polymarket or Manifold crowd source, its window and rule-placed checkpoints. Built by `screen_multi_checkpoint_candidates.py` (raw API responses cached under `work/multi_checkpoint/price_cache/`). 295 of 446 are eligible.
- `pilot_events.json`: 30 pilot events (20 political, 10 nonpolitical), at most 2 per family, 146 checkpoints, with Wikipedia anchor articles.
- `fetch_wiki_revision_diffs.py` (repo root): run where Wikipedia is reachable; writes daily revision sentence diffs to `work/multi_checkpoint/wiki_diffs/`.

No outcome labels are stored in this folder yet.
