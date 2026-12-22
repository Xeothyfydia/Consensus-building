# Brazil unemployment, February 2026

Seven of eight captured contracts passed the window and quote screen. The 4.9% contract was excluded. The 5.6% threshold had the upper middle midpoint closest to 0.5 at 0.585. The full and pilot checkpoints, three simple verification sets, previous extension pool and existing candidates contained no match on parent or Brazilian unemployment target. Other macroeconomic and policy markets can share related evidence.

| As of UTC | Quote UTC | Bid / ask | Cumulative facts | New evidence |
|---|---|---|---:|---|
| Feb 21 | Feb 20 | .00 / .06 | 5 | November and December rolling unemployment, employment and labour underutilization |
| Mar 2 | Mar 1 | .27 / .37 | 7 | Q4 regional and youth unemployment |
| Mar 12 | Mar 11 | .54 / .63 | 10 | January rolling unemployment, unemployed population and employment rate |
| Mar 21 | Mar 20 | .56 / .66 | 12 | Q4 earnings growth by employment type |

Dates are UTC in 2026. The initial zero bid passes the existing spread rule but is a liquidity limitation. The IBGE PNAD Contínua monthly survey uses overlapping rolling quarters. The detailed Q4 report expands on the same period as December. Its cover date is February 20. The archive lists the file on February 26, so availability is conservatively set to February 27 at midnight UTC. Other availability bounds are midnight UTC after the dated release, strictly before the quote and at least 24 hours before the checkpoint. The final update is indirect. Ipea analyzes earnings from the same underlying survey. The March 13 update uses Ipea’s disaggregation by employment type in Figure 2. The January earnings total and mean in the report were already in the March 5 IBGE release and were excluded as repeats. The breakdown is an additional analysis of earlier data, not a fresh unemployment measurement.

Run `python -B build.py` with Poppler’s pdftotext installed and `python -B ../audit_extensions.py`. The source manifest maps archive stems to five Portuguese PDF releases and the directory listing q. Hashes cover uncompressed PDFs. The builder checks source dates, selected passages, target separation and quotes. The optional screen_new.py relies on workspace helpers. Only checkpoint input fields are for model use.
