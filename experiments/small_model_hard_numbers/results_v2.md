# Small-model hard-numbers run 2

Forecast commit b708d97. Each of the six configurations produced two samples per arm on 550 checkpoints. Within each arm the scorer averages parsed probabilities in log-odds space and uses the crowd if both samples fail. Differences below are Brier score differences. Negative values favor the first forecast. Intervals are paired 95% percentile intervals from 4,000 family bootstrap draws (seed 0). The first three scopes weight events equally and average checkpoints within events. The final scope also weights each family equally.

| Configuration | Scope | Rows / events / families | Crowd | With numbers | Without numbers | With − crowd [95% CI] | Without − crowd [95% CI] | With − without [95% CI] |
|---|---|---:|---:|---:|---:|---|---|---|
| 2B budget | Overall | 550 / 118 / 93 | 0.2168 | 0.2439 | 0.2378 | +0.0271 [+0.0145, +0.0385] | +0.0210 [+0.0027, +0.0410] | +0.0061 [-0.0120, +0.0254] |
| 2B budget | Political | 25 / 5 / 4 | 0.2234 | 0.2996 | 0.2511 | +0.0762 [-0.0368, +0.2281] | +0.0278 [+0.0000, +0.0537] | +0.0485 [-0.0667, +0.2212] |
| 2B budget | Nonpolitical | 525 / 113 / 89 | 0.2165 | 0.2414 | 0.2372 | +0.0249 [+0.0129, +0.0365] | +0.0207 [+0.0017, +0.0429] | +0.0043 [-0.0140, +0.0238] |
| 2B budget | Equal families | 550 / 118 / 93 | 0.2221 | 0.2462 | 0.2338 | +0.0241 [+0.0109, +0.0380] | +0.0117 [+0.0013, +0.0231] | +0.0124 [-0.0042, +0.0286] |
| 2B nothink | Overall | 550 / 118 / 93 | 0.2168 | 0.2694 | 0.2394 | +0.0526 [+0.0317, +0.0729] | +0.0225 [+0.0064, +0.0379] | +0.0300 [+0.0073, +0.0528] |
| 2B nothink | Political | 25 / 5 / 4 | 0.2234 | 0.2640 | 0.2576 | +0.0406 [+0.0028, +0.0730] | +0.0342 [+0.0147, +0.0545] | +0.0064 [-0.0448, +0.0394] |
| 2B nothink | Nonpolitical | 525 / 113 / 89 | 0.2165 | 0.2696 | 0.2386 | +0.0531 [+0.0308, +0.0738] | +0.0220 [+0.0049, +0.0388] | +0.0311 [+0.0076, +0.0548] |
| 2B nothink | Equal families | 550 / 118 / 93 | 0.2221 | 0.2681 | 0.2416 | +0.0459 [+0.0246, +0.0688] | +0.0195 [+0.0049, +0.0358] | +0.0264 [-0.0001, +0.0529] |
| 4B budget | Overall | 550 / 118 / 93 | 0.2168 | 0.2161 | 0.2205 | -0.0007 [-0.0123, +0.0101] | +0.0036 [-0.0035, +0.0102] | -0.0043 [-0.0161, +0.0073] |
| 4B budget | Political | 25 / 5 / 4 | 0.2234 | 0.1740 | 0.2064 | -0.0494 [-0.1091, +0.0014] | -0.0170 [-0.0364, +0.0000] | -0.0324 [-0.1052, +0.0102] |
| 4B budget | Nonpolitical | 525 / 113 / 89 | 0.2165 | 0.2180 | 0.2211 | +0.0014 [-0.0102, +0.0123] | +0.0045 [-0.0026, +0.0110] | -0.0031 [-0.0150, +0.0093] |
| 4B budget | Equal families | 550 / 118 / 93 | 0.2221 | 0.2201 | 0.2239 | -0.0020 [-0.0153, +0.0107] | +0.0018 [-0.0048, +0.0087] | -0.0038 [-0.0177, +0.0094] |
| 4B nothink | Overall | 550 / 118 / 93 | 0.2168 | 0.2174 | 0.2199 | +0.0005 [-0.0111, +0.0124] | +0.0031 [-0.0044, +0.0102] | -0.0025 [-0.0141, +0.0104] |
| 4B nothink | Political | 25 / 5 / 4 | 0.2234 | 0.1692 | 0.2105 | -0.0542 [-0.1420, +0.0289] | -0.0129 [-0.0381, +0.0268] | -0.0413 [-0.1022, +0.0102] |
| 4B nothink | Nonpolitical | 525 / 113 / 89 | 0.2165 | 0.2195 | 0.2203 | +0.0030 [-0.0082, +0.0143] | +0.0038 [-0.0037, +0.0114] | -0.0008 [-0.0126, +0.0123] |
| 4B nothink | Equal families | 550 / 118 / 93 | 0.2221 | 0.2230 | 0.2240 | +0.0009 [-0.0121, +0.0146] | +0.0018 [-0.0055, +0.0105] | -0.0009 [-0.0148, +0.0133] |
| 9B budget | Overall | 550 / 118 / 93 | 0.2168 | 0.2098 | 0.2177 | -0.0070 [-0.0158, +0.0017] | +0.0009 [-0.0036, +0.0055] | -0.0079 [-0.0161, +0.0002] |
| 9B budget | Political | 25 / 5 / 4 | 0.2234 | 0.1953 | 0.2065 | -0.0280 [-0.0574, +0.0174] | -0.0169 [-0.0363, +0.0016] | -0.0112 [-0.0304, +0.0185] |
| 9B budget | Nonpolitical | 525 / 113 / 89 | 0.2165 | 0.2104 | 0.2182 | -0.0061 [-0.0153, +0.0023] | +0.0017 [-0.0027, +0.0064] | -0.0078 [-0.0164, +0.0002] |
| 9B budget | Equal families | 550 / 118 / 93 | 0.2221 | 0.2144 | 0.2231 | -0.0077 [-0.0182, +0.0023] | +0.0009 [-0.0040, +0.0061] | -0.0086 [-0.0184, +0.0007] |
| 9B nothink | Overall | 550 / 118 / 93 | 0.2168 | 0.2126 | 0.2188 | -0.0042 [-0.0117, +0.0034] | +0.0020 [-0.0009, +0.0050] | -0.0062 [-0.0139, +0.0015] |
| 9B nothink | Political | 25 / 5 / 4 | 0.2234 | 0.2246 | 0.2226 | +0.0012 [-0.0216, +0.0362] | -0.0008 [-0.0028, +0.0019] | +0.0020 [-0.0190, +0.0356] |
| 9B nothink | Nonpolitical | 525 / 113 / 89 | 0.2165 | 0.2121 | 0.2187 | -0.0045 [-0.0122, +0.0031] | +0.0021 [-0.0008, +0.0055] | -0.0066 [-0.0144, +0.0013] |
| 9B nothink | Equal families | 550 / 118 / 93 | 0.2221 | 0.2178 | 0.2247 | -0.0044 [-0.0130, +0.0037] | +0.0026 [-0.0008, +0.0061] | -0.0070 [-0.0156, +0.0011] |

## Final-answer parsing

Each arm has 1,100 samples. A fallback counts one checkpoint-arm with no parsed answer.

| Configuration | With numbers parsed | Without numbers parsed | Crowd fallbacks |
|---|---:|---:|---:|
| 2B budget | 1058 | 1097 | 3 |
| 2B nothink | 1099 | 1100 | 0 |
| 4B budget | 1100 | 1100 | 0 |
| 4B nothink | 1100 | 1100 | 0 |
| 9B budget | 1100 | 1100 | 0 |
| 9B nothink | 1100 | 1100 | 0 |

The pushed forecasts omitted the per-run metadata files. For the canonical scorer, model names and the March 2 revision date came from the corresponding first-run metadata under the same revision-pin protocol. Mode came from the output directory and two samples per arm were verified from every forecast record. These metadata fields do not affect the overall, domain or family-weighted Brier comparisons.
