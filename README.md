# Consensus building: ForecastBench pilot

A human-assisted test of whether consensus-informed, targeted research improves
AI event forecasts. Uses existing free small-active-parameter models via
OpenRouter. No training and no paid fallback models.

**Status:** prospective feasibility pilot. Predictions can be made today; accuracy
cannot be measured until the selected events resolve. Four questions are too few
to validate the hypothesis. Read [PROTOCOL.md](PROTOCOL.md) for the fixed design,
controls, limitations, and the distinction between expert and crowd consensus.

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
