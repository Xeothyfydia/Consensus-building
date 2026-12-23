# Improving crowd forecasts with small language models

**Updated analysis** · [13 student configurations including Llama OAKD](https://github.com/Xeothyfydia/Consensus-building/tree/912cd32ddf7a1207c7e4f5d0b03808622d199638/SSEF) · [Comparison workbook](https://github.com/Xeothyfydia/Consensus-building/blob/912cd32ddf7a1207c7e4f5d0b03808622d199638/SSEF/tables/Students-13.xlsx)

**SSEF research archive** · [Start here](https://github.com/Xeothyfydia/Consensus-building/tree/5aef6ab3d9809980543e91031f4afaaea9ffaac1) · [Study data and methods](https://github.com/Xeothyfydia/Consensus-building/tree/5aef6ab3d9809980543e91031f4afaaea9ffaac1/SSEF) · [Student results (PDF)](https://github.com/Xeothyfydia/Consensus-building/blob/5aef6ab3d9809980543e91031f4afaaea9ffaac1/SSEF/tables/Student-results.pdf)

We tested whether small language models could improve prediction-market probabilities by using dated evidence, withholding repeated information and limiting large adjustments.

| Find | Open |
|---|---|
| Dataset | [Checkpoint IDs, events, families and splits](https://github.com/Xeothyfydia/Consensus-building/blob/5aef6ab3d9809980543e91031f4afaaea9ffaac1/SSEF/data/checkpoints.csv) |
| Primary experiment | [Locked E17 protocol](https://github.com/Xeothyfydia/Consensus-building/blob/5aef6ab3d9809980543e91031f4afaaea9ffaac1/experiments/student_h100/weekend/PROTOCOL.md) and [predictions and scores](https://github.com/Xeothyfydia/Consensus-building/tree/5aef6ab3d9809980543e91031f4afaaea9ffaac1/experiments/student_h100/final-results-v1/e17) |
| Additional experiments | [Results by model and strategy](https://github.com/Xeothyfydia/Consensus-building/blob/5aef6ab3d9809980543e91031f4afaaea9ffaac1/SSEF/data/models.csv), [paired effects](https://github.com/Xeothyfydia/Consensus-building/blob/5aef6ab3d9809980543e91031f4afaaea9ffaac1/SSEF/data/effects.csv) and [workbooks](https://github.com/Xeothyfydia/Consensus-building/tree/5aef6ab3d9809980543e91031f4afaaea9ffaac1/SSEF/tables) |
| Reproduction | [CPU instructions](https://github.com/Xeothyfydia/Consensus-building/tree/5aef6ab3d9809980543e91031f4afaaea9ffaac1#check-the-results-on-a-cpu), [experiment guide](https://github.com/Xeothyfydia/Consensus-building/tree/5aef6ab3d9809980543e91031f4afaaea9ffaac1/SSEF) and [source revisions](https://github.com/Xeothyfydia/Consensus-building/blob/5aef6ab3d9809980543e91031f4afaaea9ffaac1/SSEF/CATALOG.md) |

**Primary finding.** On 34 held-out event families the original evidence-gated Qwen3.5-2B student scored 0.206778 versus 0.204331 for the crowd. Lower Brier scores are better. The 95% interval for the gain included zero. Later tests of adjustment limits and other students are exploratory.

For the full study files, select the [ssef-reproduction branch](https://github.com/Xeothyfydia/Consensus-building/tree/ssef-reproduction). The links above pin the version used for this report.

---

## Earlier research and pilot documentation

# Consensus building: ForecastBench pilot

Research into whether dated human commentary and consensus-informed revisions improve AI event forecasts. The current work builds a retrospective politics/current-events training corpus from BTF-3, alongside earlier ForecastBench pilots.

**Current work (20 November 2026):** The 373-question [crowd-first dataset](training_data/simple_forecasting_v1/README.md) is now the **candidate inventory** for individual verification. Only [the verified subset](training_data/simple_forecasting_v1/verification/README.md) is active for training admission; its [live status](training_data/simple_forecasting_v1/verification/STATUS.json) reports completed/pending records and split counts. Each event is reviewed against its exact rules, an outcome source, and dated factual background available before its one forecast date. Missing background is supplemented from verified historical captures or pinned public datasets. Native market settlements and primary-document outcome checks are distinguished, as are minimal incumbency context and richer event-specific background. Original dataset wording, date corrections, source hashes and source-supported claims are retained in the audit. Analyst-reasoning targets and checkpoint series remain unnecessary. No model training or inference spending has started for this verification pass.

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
