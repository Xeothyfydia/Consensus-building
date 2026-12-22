# Original 2B versus base on the A40

Exploratory post-E17 comparison. Use bash launch.sh --check then bash launch.sh from this directory. The CPU-only synthetic check is python run.py --cpu-test.

Both models see the same 149 primary E17D full-evidence prompts and the same 103 removed-evidence variants. E09R reuses 46 unchanged full-route forecasts and those 103 variants. The earlier-exposure cohort is excluded. The main comparison is student_full_vs_base_full by family. E09R, checkpoint weighting and crowd comparisons are secondary. Positive gains favour the first named method. Invalid replies use the crowd. Intervals use 10,000 paired whole-family bootstrap draws with seed 42 and no multiplicity adjustment.

Both models run again to match batch composition. Individual answers can differ from earlier runs with other padding or batch order. No training or replacement of locked results. Results and resumable batches go to ~/forecast-results/a40-base2b-v1. Share base2b.zip after completion.
