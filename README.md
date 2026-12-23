# Can small language models improve crowd forecasts?

This is the SSEF research archive for a study of binary event forecasts. We tested whether a student model could improve a market probability by using dated numerical evidence, withholding repeated evidence and limiting large adjustments.

**Start here** · [Student results (PDF)](SSEF/tables/Student-results.pdf) · [Dataset index](SSEF/data/checkpoints.csv) · [Experiment guide](SSEF/README.md) · [All source revisions](SSEF/CATALOG.md)

## What happened on the held-out test?

The original Qwen3.5-2B student with evidence gating scored **0.206778**, compared with **0.204331** for the crowd. Lower Brier scores are better. The estimated improvement was −0.002447 with a 95% family bootstrap interval of [−0.007048, +0.000768]. The locked experiment did not establish an advantage over the crowd.

This was the primary H100 comparison across 149 checkpoints from 34 event families. See the [design freeze](SSEF/tables/Design-freeze.md), [test protocol](experiments/student_h100/weekend/PROTOCOL.md), [raw forecasts](experiments/student_h100/final-results-v1/e17) and [reproduced scores](SSEF/data/locked.json).

## What changed when we varied the strategy?

These **exploratory A40** results compare the same original Qwen3.5-2B student on matched checkpoints. Keep these runs separate from the H100 result above. The adaptive cap was investigated after the initial test.

| Strategy | Validation · 324 checkpoints, 30 families | Test · 149 checkpoints, 34 families |
|---|---:|---:|
| Crowd | 0.109709 | 0.204331 |
| Show all eligible evidence | 0.112999 | 0.205451 |
| Show all eligible evidence and cap | 0.109196 | 0.204566 |
| Gate evidence (E09R) | 0.107730 | 0.206984 |
| Gate evidence and cap | 0.108054 | 0.205629 |

Across 13 student configurations, gating and capping together reduced the mean family Brier score relative to always showing evidence by **3.25% on validation** and **1.58% on test**. Both 95% intervals for the absolute gain included zero. These percentages compare strategies within models. They do not measure improvement over the crowd.

[Updated Llama comparison and cap sweep](SSEF/tables/Students-13.xlsx) · [Scores by configuration](SSEF/data/models.csv) · [Paired effects and intervals](SSEF/data/effects.csv) · [Full A40 ablations](SSEF/tables/Qwen-2B-A40-ablations.xlsx)

## Check the results on a CPU

Use Python 3.12 and Bash on Linux. The scoring step works offline once dependencies are installed. It needs no GPU, credentials or API calls.

```bash
git clone --depth 1 --branch ssef-reproduction https://github.com/Xeothyfydia/Consensus-building.git
cd Consensus-building
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r SSEF/requirements.txt
bash SSEF/check.sh
python SSEF/reproduce.py --out replay
```

The check verifies archive checksums, compares recalculated tables with the published values, runs selected CPU tests and rescores the two teacher follow-ups. The last command writes a new copy of the tables to `replay/`. See the [guide](SSEF/README.md) for model training, prompt examples, cohort definitions and missing runs.

[Earlier ForecastBench pilot and dataset history](README-pilot.md)
