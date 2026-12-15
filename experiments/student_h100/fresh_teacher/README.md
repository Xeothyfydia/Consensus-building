# Fresh Codex training targets for Qwen3.5-2B

Run python build.py from this folder. The first count printed is the replication sample. Retain all 225 frozen replication answers. For the remaining 1,836 examples, the manifest assigns one checkpoint per family per context, including 825 remaining US midterms examples. Collect only training rows with the same ten prior exclusions. No outcomes, validation targets, prior answers or test prompts are sent to the workers.

Use one new Codex worker with no inherited history per missing name, replacing only t0000 below.

Work only in /tmp/teacher-fresh-v2/t0000. Read only file in, forecast each CASE independently per instructions, write file out as plain CASE n then RATIONALE: and PROBABILITY: lines for each. No other sources. Reply saved only.

Re-run build.py to validate and freeze the first valid answers. Only after 2,061 unique targets pass does it export train.jsonl with matched system/user/assistant turns in the original training order. Verify grounding separately before training. No existing adapters, targets or training scripts are overwritten.
