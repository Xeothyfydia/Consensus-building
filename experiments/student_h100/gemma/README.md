# Gemma 3 4B IT cross-architecture replication

Run from the checkout root with FORECAST_SCRATCH pointing to the H100 scratch directory.
Use the existing student-venv (Transformers 5.5.4, PyTorch 2.10, PEFT 0.19.1) and offline Gemma snapshot at 093f9f388b31de276ce2de164bdc2081324b9767.
Run bash experiments/student_h100/gemma/submit.sh to check the download and submit missing tasks. Repeat after the array ends to resume interrupted tasks. Each task requests one H100 for up to four hours. The array permits one running task at a time. Use the same checkout and environment for resumes. Training saves every 25 optimizer steps. Inference saves every six examples. Logs and results live in $FORECAST_SCRATCH/gemma-4b-v1. Keep adapters and checkpoints there. The final gemma-four.zip contains predictions, hashes and scores only, with no model weights.

| Index | Targets | Auxiliary turn |
|---|---|---|
| G0 | Unadapted instruction model | None |
| G1 | Original | None |
| G2 | Original | HELPED or HURT |
| G3 | Revised | None |
| G4 | Revised | HELPED or HURT |

Use 2,061 shared examples from feedback/study.py. fresh.json contains only checkpoint ID and assistant text extracted from fresh_teacher/revised/train.jsonl at 12d929be7ddc384647cc939a5a6e947eb3188e4f on codex/training-data-quality (source SHA256 f71cee7cf765b3c5d7aea2c7b4774c4d260daafac90cd5df400896748e245b48).
Use original full-precision messages in all four runs. Merge the system and user turns for Gemma. Mask all user tokens. On changed teacher forecasts only, the auxiliary condition adds a second turn asking whether the teacher beat the crowd, supervised from training outcomes after the assistant answer. This gives 985 original and 1,948 revised auxiliary labels. The amount of supervision varies by teacher. No such turn is used at inference. All runs use seed 42, BF16, text attention Q/V LoRA rank 16, alpha 32, dropout 0.05, three epochs, effective batch 16, learning rate 0.0001.

Use identical full and routed E09R inputs across models on 324 validation and 149 primary test checkpoints. E09R retains changed hard numbers and removes repeated ones. Reuse identical forecasts on changed rows. This requires 797 distinct generations per model. Greedy decoding, 512 new tokens, crowd fallback on invalid answers. Freeze each model's predictions before scoring. Post-process each arm with maximum shift 0.20 times crowd times (1 minus crowd), retaining smaller shifts. Report both weighting schemes, directional counts and paired family bootstrap intervals (10,000 draws). Positive gain favors the first named method. Use G2 vs G1 and G4 vs G3 to assess feedback. Compare like prompts and cap settings. The test outcomes were already examined in E17, so these comparisons are exploratory. Intervals are unadjusted for multiple comparisons and exclude training seed variability.

Run OPENBLAS_NUM_THREADS=1 python experiments/student_h100/gemma/gemma_four.py test for CPU data and fallback checks without Gemma.
