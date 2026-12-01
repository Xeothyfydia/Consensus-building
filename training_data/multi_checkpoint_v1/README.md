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

## Pilot build (Dec 1 2026)

`build_multi_checkpoint_pilot.py` turns the pulled revision diffs (`work/multi_checkpoint/wiki_diffs/`, fetched on the JupyterLab server) into `pilot/timelines.jsonl`, `pilot/checkpoints.jsonl` and `pilot/leak_audit_DO_NOT_PROMPT.json`. Timeline entries are sentences Wikipedia editors added, kept verbatim and dated by the revision that added them; no model rewrites them.

Filters: boilerplate/list sections, entries under 8 words, cosmetic rewordings, sentences reverted by the next daily revision, near-duplicates of earlier entries, hindsight wording ("ultimately", "eventually", "later revealed"), and sentences stating a past fact dated after their revision.

Result: 1,149 entries over 146 checkpoints; prompts median 471 and max 2,010 estimated tokens (cap 2,048, 20 checkpoints trimmed). 14 of 30 events (12 political, 2 nonpolitical) have at least 5 entries at their median checkpoint; 68 of 146 checkpoints have 5 or more. Thin events: House races (candidate info sits in tables/templates the parser drops), low-traffic pages (ceasefire, NATO summit, SCOTUS case, national emergency), a failed search anchor (Florida Amendment 3), and most central-bank/market events, which need official releases rather than Wikipedia.

Token counts use a chars/3.6 estimate; pass `--tokenizer path/to/tokenizer.json` for exact Qwen2.5 counts.

### Round 2 (Dec 1 2026)

Ten thin events were re-fetched (`pilot_round2_anchors.json`, output `work/multi_checkpoint/wiki_diffs_r2/`, which replaces round 1 for those events). The fetcher now keeps subsections under a section filter, flattens wikitable rows (polls, ratings, candidates) and prefixes short list items and table rows with their headings. One search anchor resolved to an unrelated page (Iran war ceasefire for the Russia-Ukraine ceasefire question) and is excluded via `exclude_titles`.

Result: 1,374 entries; 18 of 30 events (16 political, 2 nonpolitical) have at least 5 entries at their median checkpoint; 83 of 146 checkpoints have 5 or more; prompts median 504, max 2,013 estimated tokens. Still thin: Russia-Ukraine ceasefire, SCOTUS mail ballots, Florida Amendment 3, NATO summit (early checkpoints), and all central-bank, oil, Tesla and METR events. Known parser gaps: poll rows lose their candidate header, and race ratings inside templates (e.g. Tossup) are dropped.
