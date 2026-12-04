# Checkpoint distillation pilot results

The CPU run used 150 train and 60 validation checkpoints. Reusable blinded
teacher forecasts covered 140 train checkpoints (50 families) and two validation
checkpoints. The paired legacy gate used only the 140 covered train checkpoints.
The full reports in [teacher_scores.json](teacher_scores.json) include
overall, political, nonpolitical, family-weighted, event-weighted and position
slices for train and validation. Uncovered rows fall back to crowd in those
full-pilot reports.

| Forecast | Event-weighted train Brier | Δ vs crowd (95% family CI) | Δ vs Platt | Δ vs horizon-Platt |
|---|---:|---:|---:|---:|
| Raw crowd | 0.21176 | 0 | | |
| Platt | 0.20766 | | 0 | |
| Scheduled horizon-Platt | 0.20782 | | | 0 |
| Legacy teacher | 0.20280 | −0.00896 [−0.02269, +0.00308] | −0.00486 | −0.00502 |
| Legacy halfway 10–90 | 0.20682 | −0.00494 [−0.01225, +0.00148] | −0.00084 | −0.00100 |

Both legacy variants cleared the directional comparisons. All six gate intervals
include zero. The legacy prompts asked the teacher to reason about time
remaining, so this run cannot validate deadline-hidden teaching.

| Student comparison | Pilot status |
|---|---|
| Direct teacher with crowd fallback | Legacy comparison above, fresh run pending |
| Frozen direction log-probabilities | Pending |
| Rationale imitation LoRA | Pending |
| Probability-only distillation | Pending |
| Outcome-filtered distillation | Pending |
| Per-fact scoring | Pending |
| Direct outcome LoRA | Pending |

The workspace had no CUDA device or connected Colab/Kaggle runtime. The owner
selected a free run. The notebooks are staged for a single T4 or P100. GPU
execution, runtime and student performance are unverified. The prompt builder
redacts calendar expressions and common relative deadline phrases. Implicit
timing language in the rules and dated evidence still needs review before
interpreting a fresh gate. Removing dates can change the meaning of some rules.

Keep the pilot on a free GPU and run the fresh teacher gate before student
training. The available results do not justify moving any arm to the A40.
Test forecasts were never scored.

For a CPU rerun, run `python experiments/checkpoint_distillation/pilot.py work/checkpoint_distillation`
then `python experiments/checkpoint_distillation/score.py work/checkpoint_distillation`
in a clone with the pinned upstream branch objects. The scorer is the only
component that opens the outcome source.
