# Teacher rationales: results (Dec 1–3, 2026)

**Verdict: null.** A 27B reasoning model, given the same inputs as the crowd-adjustment models, does not beat the crowd.
The pre-registered rule tested on 500 unseen training questions was worse than the crowd with an interval that
excludes zero. The student step was not run, because a student trained to imitate a teacher with no skill cannot
gain skill.

## Setup

* Teacher: `Qwen/Qwen3.5-27B-FP8`, revision `2e1b21350ce589fcaafbb3c7d7eac526a7aed582` (published before 2026-03-16,
  the earliest forecast date in any split), vLLM 0.19.1 on the A40, thinking on, temperature 0.6, 2 answers per
  question averaged in log-odds, 6,144-token cap. Median answer about 5,000 tokens (thinking included), about 5% cut off.
* Input: crowd probability and source, question, resolution rules, verified pre-forecast background, forecast date
  (`common.user_prompt`). Outcomes were never in a prompt.
* Forecasts scored: `teacher`; `teacher_halfway` (halfway between crowd and teacher in log-odds, no fitted weights);
  `halfway_10_90` (halfway only when the crowd is between 10% and 90%, otherwise the crowd), fixed after the first
  validation run and before any train scoring.
* The teacher is zero-shot, so the 500 training questions (256 families) are a clean evaluation set for it.

## Results (Brier, lower is better)

| Run | Forecast | Overall | Political | Nonpolitical | Family-weighted | vs crowd, 95% CI (families) |
|---|---|---:|---:|---:|---:|---|
| Validation v1 (100 q) | crowd | .15784 | .19584 | .06013 | .07885 | |
| | teacher | .17836 | .18972 | .14913 | .15196 | +.0205 (−.0103, +.1143) |
| | teacher_halfway | .15576 | .19144 | .06402 | .08189 | −.0021 (−.0139, +.0150) |
| Validation v2 (100 q) | teacher | .15823 | .19638 | .06013 | .07897 | +.0004 (−.0035, +.0055) |
| | teacher_halfway | .15797 | .19601 | .06013 | .07891 | +.0001 (−.0018, +.0026) |
| | halfway_10_90 | .15800 | .19605 | .06013 | .07891 | +.0002 (−.0018, +.0027) |
| **Train v1 (500 q, clean)** | crowd | .13901 | .11862 | .16145 | .15313 | |
| | teacher | .14630 | .12002 | .17522 | .16070 | +.0073 (+.0032, +.0155) |
| | teacher_halfway | .14150 | .11860 | .16671 | .15587 | +.0025 (+.0007, +.0061) |
| | **halfway_10_90** | .14163 | .11854 | .16705 | .15633 | **+.0026 (+.0009, +.0062)** |

Direction of moves (questions moved at least 2 points, accuracy vs what a correct crowd implies):
train v1 teacher .291 vs .374 on 79 moves; halfway_10_90 .250 vs .399 on 44. The teacher's moves go the wrong way
more often than chance-by-crowd.

## What we learned

1. **v1 overrides confident crowds from stale background.** Its worst validation misses were weekly gas-price
   thresholds: the background said $4.10 on Nov 5, the threshold was $4.06 on Nov 9, the crowd (observed Nov 7)
   was 1.5%, and the teacher said 0.8 to 0.95, reasoning that "use only the information below" meant the crowd was
   wrong. The crowd usually sees newer data than our background.
2. **v2 (a prompt note that the background can be stale) makes the teacher defer:** it moved 9 of 100 questions
   and matched the crowd.
3. **v1's validation gains (Brazil, the 10–90% band) did not replicate** on 500 unseen questions.
4. Consistent with the outcome-trained LoRAs (scalar and direction heads, 0.5B to 9B), the verified background
   adds little beyond what the crowd already prices. The only gain seen anywhere is recalibrating the crowd (Platt).

## Engineering notes for this server

8 GB container RAM limit (vLLM's torch.compile is killed silently, so use `compilation_config` mode 0 with
`FULL_DECODE_ONLY` CUDA graphs: ~300 tokens/s; eager is ~30); CUDA 12.2 driver (newest usable PyTorch 2.10 / vLLM
0.19.1); the Jupyter environment sets `SETUPTOOLS_USE_DISTUTILS=stdlib`, which breaks Python 3.12 (set `local`);
"Failed to initialize NVML" after a kernel restart needs a server restart.
