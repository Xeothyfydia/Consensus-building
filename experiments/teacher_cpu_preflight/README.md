# CPU preflight for the expanded 27B teacher experiment

The released inputs contain 2,071 train and 499 validation records. The messages array is the model input. All other fields are join and reporting metadata. The 443 test checkpoints are excluded. Inputs inherit the original teacher question, curated resolution wording, timeline and three-decimal display of the original crowd quote. Scoring uses the full stored crowd probability.

Rebuild with `python build.py /path/to/expanded/training_data/multi_checkpoint_v1/full` using expanded corpus revision c71f235. The builder joins original teacher prompts with both validation evidence passes and the three frozen political packet files. It retains dated legacy measure lines, drops legacy freeform summaries, and checks added facts against the earlier of the quote and checkpoint. Date-only values are conservatively treated as end of UTC day. This is a structural and timestamp audit of previously curated data. It does not independently verify the underlying statements or detect every possible hindsight cue within natural language.

Coverage CSVs count the evidence actually rendered. Hard numbers means a dedicated measurement block. Timeline only means at least one dated timeline entry and no such block. Neither means neither marker occurred. Some timeline entries may contain figures or have little predictive relevance.

Run `python pilot.py` to reproduce the 64 validation IDs. Largest-remainder proportional allocation across domain and evidence class precedes deterministic hash sampling within each stratum. This is a diagnostic pilot, not an independent final evaluation. Run `python replay.py /path/to/expanded/training_data` for the saved original teacher scoring check. Intervals use 10,000 paired family bootstrap draws with seed 42. Use the strict final-field check when integrating a runner; the replay does not modify the production parser.

Run `python lengths.py /path/to/tokenizer-assets` with tokenizers and Jinja2. Each model subdirectory named in the script contains tokenizer.json, chat_template.jinja and a revision file. lengths.json identifies the measured revisions. For the teacher, reserve room for generation in addition to the prompt lengths shown. For the student, the smoke test uses the original paired assistant targets and their own prompts. Measure lengths again when the new 27B targets exist. Five original training pairs would be truncated at 4,096 tokens; a length of at least 4,413 fits these pairs. The preflight does not launch inference or training.

## Running the pilot

On a GPU server with the project vLLM environment, run from this directory:

    /opt/teacher/venv/bin/python run_pilot.py --limit 2

Inspect the two final answers and their parse status in pilot_outputs/27b-forecasts.jsonl. To resume the same pilot, run the same command without --limit. Each completed batch is atomically saved. The pilot uses one forecast per checkpoint, up to 4,096 initial tokens and a 512-token continuation on length stops. CPU replay uses saved original teacher answers and a separate filename. It exercises persistence and parsing but does not simulate GPU memory or throughput.

The pinned revision was published 2026-04-24 02:38:46 UTC per the Hugging Face model commit history. The revision changed README example code. pilot_revision_audit.csv records the checkpoint and quote comparisons; neither timestamp establishes model training data membership.
