# Contract interpretation and publication age pilot

Use the 33 validation cases from source_dependence.py, one per family. Regenerate all arms contemporaneously, with full quotes. Compare each intervention against the fresh control using paired Brier gain, 10,000 family draws and leave-one-family-out sensitivity. Crowd comparisons are secondary. These are descriptive 95% intervals without multiple-testing correction. The cases have been studied before and are unsuitable for confirmation. Age uses existing publication stamps only. Each intervention combines several instructions so the cause of any change remains uncertain.

Run python -B prompt_age.py, assign each of nine folders to a fresh context, then run with freeze and commit before score. Each context sees eleven different families in one arm. Use the same message substituting the directory.

Read only DIR/packet.json with shell, no other resources. Answer each supplied historical forecasting prompt independently, as of its date only, no outcomes or external lookup. Write answers in order in DIR/out.json as JSON array of strings each containing exactly the two requested RATIONALE and PROBABILITY lines. Report count only.

## Pilot results

All 99 answers passed format checks and were frozen at 3a89830 before scoring. Run python -B prompt_age.py score. Positive gains favor the intervention.

|Arm|Brier|Gain vs fresh control (95% interval)|Gain vs crowd (95% interval)|
|---|---:|---|---|
|Crowd|0.141157| | |
|Control|0.124962| | |
|Contract and metric|0.123142|+0.001820 [−0.001952, +0.005783]|+0.018015 [+0.003445, +0.036265]|
|Age and freshness|0.126149|−0.001188 [−0.003596, +0.000378]|+0.015008 [+0.003159, +0.030355]|

The contract prompt gained at least 0.000585 over control under every single family omission. Both intervention intervals against control span zero. Retain the existing teacher. No new labels or evidence entered prompts. The study cannot distinguish prompt effects from worker variability or model memory. In particular, the earlier control on the same sample scored 0.133546, a larger change between runs than either intervention here.
