# E29 independent review

Give only the downloaded review.html to two independent reviewers unfamiliar with the earlier ratings. Each opens it offline, scores both answers, exports progress regularly and sends the final 48/48 JSON separately. No scores are uploaded automatically. Do not share the key or prior scores until both exports are frozen.

The fixed sample spans all 33 families. Within 19 political cases, 4 had neither response hold the displayed price, 7 had one and 8 had both. For 29 nonpolitical cases these counts are 9, 10 and 10. Selection balances family counts first, then domain and number of holds. It is designed for agreement assessment, not population prevalence. Style may identify the models.

From this directory run `python score.py first.json second.json`. IDs 0 and 1 denote human raters, 2 denotes the prior Codex ratings and 3 denotes the human mean on common applicable cases. Report linear weighted kappa for ordinal criteria and paired student minus base differences with 10,000 family bootstrap draws. The overall scale is 0–100. Individual criteria are 0–2.
