# Consensus building: ForecastBench pilot

Research into whether dated human commentary and consensus-informed revisions improve AI event forecasts. The current work builds a retrospective politics/current-events training corpus from BTF-3, alongside earlier ForecastBench pilots.

**Current work (20 November 2026):** The [focused two-event pilot](training_data/lifecycle_v3/focus_batch/README.md) is ready as a bounded training-data smoke test: 10 approved checkpoints, five per event, with source-verified labels and separately reviewed inputs/targets. The other 137 research events remain shelved. Model-generated proposals are preserved; edited evidence notes and the baseline-retention guard are explicitly labelled as AI-curator work. The initial arm excludes opinions, article URLs and curator hints. See [event details](training_data/lifecycle_v3/focus_batch/EVENT_DETAILS_DO_NOT_PROMPT.md), [the approved export](training_data/lifecycle_v3/focus_batch/approved_training_export.jsonl), and [the corpus registry](training_data/ACTIVE_CORPUS.json). Generation cost $0.021372; tracked charges/reservations including the earlier experiment total $0.038754 against the $5 cap. This is not the completed 100-event benchmark, an observed crowd comparison, or evidence of predictive improvement.

**Archive access update (20 November 2026):** The replay client now tries the same dated standard replay once when raw `id_` replay has a transport failure. This recovered the April 15 Nuffield and June 19 government captures with matching date evidence. Both have now been body-reviewed for the focused pilot; some court-docket captures still fail in both modes, and post-cutoff captures remain excluded. See [the diagnosis and recovered-source metadata](training_data/lifecycle_v3/archive_transport_diagnosis_DO_NOT_PROMPT.json).

The original four-question pilot, its free-only runner, and its [protocol](PROTOCOL.md) are retained below as historical experiment documentation. Their model restrictions do not describe the current Qwen authorization.

## Files

- `data/questions.json`: four questions and exact resolution criteria, pinned to
  an upstream ForecastBench commit, with source checksum.
- `data/evidence.json`: common evidence and separately collected human views.
- `data/followup.json`: evidence retrieved after the AI's search plans.
- `data/outcomes.json`: verified resolutions, initially empty; never model inputs.
- `runs/pilot-2026-11-16/`: exact prompts, model outputs, hashes, usage, errors,
  timestamps, and a readable forecast table.
- `pilot.py`: free-only API runner and paired Brier evaluator (Python stdlib).
- `test_pilot.py`: scoring, isolation, validation and price-guard checks.

## Run

Python 3.11+; no dependencies. In bash, enter a key without placing it in history:

```bash
read -rs -p 'OpenRouter key: ' OPENROUTER_API_KEY
export OPENROUTER_API_KEY
python pilot.py initial --run runs/my-new-run
```

This generates independent forecasts, a human-evidence report, consensus-informed
forecasts and targeted research queries. Inspect `*_plan.json`, execute up to two
queries per question, and save short sourced notes in `data/followup.json`.
Record source dates, access level, actual queries and retrieval time. Do not use
post-cutoff information or invent unavailable future observations. The included
packets document the first run, not a permanently current news feed.

```bash
python pilot.py final --run runs/my-new-run
python pilot.py report --run runs/my-new-run
python -m unittest -v
unset OPENROUTER_API_KEY
```

Use a fresh run directory after changing evidence, models or prompts. Successful
requests are checkpointed; failures are recorded and can be retried. The runner
checks catalog prices, selects only explicit free model IDs and imposes zero
provider max prices. It records reported cost but never authorization headers.
Provider quotas and availability may still prevent completion.

## Resolve and score later

After checking the authoritative resolution source, add an entry such as the
following to an outcome file (illustrative ID and date, not a real outcome):

```json
{
  "metaculus:EXAMPLE": {
    "outcome": 1,
    "source_url": "https://www.metaculus.com/questions/EXAMPLE/",
    "resolved_at": "2027-01-05T12:00:00+00:00"
  }
}
```

Run `python pilot.py report --labels data/outcomes.json`. Lower Brier is better.
The report averages paired score differences across models within each question;
the question is the unit of analysis. Unresolved events receive no score.
These raw scores are not ForecastBench's official difficulty-adjusted scores.

## Sources

[ForecastBench datasets](https://www.forecastbench.org/datasets/),
[benchmark documentation](https://www.forecastbench.org/docs/), and
[upstream dataset repository](https://github.com/forecastingresearch/forecastbench-datasets).
Every evidence note links to its original source. Notes are brief paraphrases;
full news articles are not redistributed.

## Secrets and repository visibility

Set API keys in the process environment. Never commit `.env`, credentials, or
authorization headers. The supplied chat key is not embedded in any project file.
The GitHub repository was initially public and was confirmed private before
publication of this pilot, as originally requested.
