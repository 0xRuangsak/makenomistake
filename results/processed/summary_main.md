# Analysis summary (main)

Completed invocations: 4320 / 4320 attempted; failed: 0; tool-call invocations: 1; parse failures: 25.

Served models: {'haiku': ['claude-haiku-5-5'], 'sonnet': ['claude-sonnet-5-5'], 'opus': ['claude-opus-5-5']}

## Accuracy by model and condition (%)

| model | P0 | P0r | P1 | P8 | P9 | P10 |
|---|---|---|---|---|---|---|
| haiku | 88.3 (n=240) | 89.6 (n=240) | 90.4 (n=240) | 90.4 (n=240) | 87.1 (n=240) | 88.3 (n=240) |
| sonnet | 94.6 (n=240) | 95.8 (n=240) | 95.4 (n=240) | 95.4 (n=240) | 91.7 (n=240) | 95.0 (n=240) |
| opus | 96.7 (n=240) | 97.5 (n=240) | 95.8 (n=240) | 96.2 (n=240) | 98.8 (n=240) | 95.8 (n=240) |

## Primary hypothesis H1: P1 vs P0

Pooled Δ = +0.69 pp, 95% CI [-1.4, +2.9], 90% CI [-1.1, +2.5]; exact McNemar p = 0.6089 (n10=33, n01=28, pairs=720); RER = +0.102 [-0.3, +0.4]; classification: **practical equivalence**; MDE(80%) ≈ 3.1 pp.

| model | n | acc P0 | acc P1 | Δ pp | 95% CI | p (McNemar) | p (Holm) |
|---|---|---|---|---|---|---|---|
| haiku | 240 | 88.3 | 90.4 | +2.1 | [-2.1, +6.3] | 0.458 | 1 |
| sonnet | 240 | 94.6 | 95.4 | +0.8 | [-2.5, +4.2] | 0.815 | 1 |
| opus | 240 | 96.7 | 95.8 | -0.8 | [-3.7, +2.1] | 0.791 | 1 |

## Secondary family (Holm)

| contrast | Δ pp | 95% CI | p | p Holm | class |
|---|---|---|---|---|---|
| H2: P1 vs P10 | +0.83 | [-1.2, +2.8] | 0.497 | 1 | practical equivalence |
| H3a: P8 vs P0r | -0.28 | [-2.2, +1.7] | 0.89 | 1 | practical equivalence |
| H3b: P8 vs P1 † | +0.14 | [-1.9, +2.2] | 1 | 1 | practical equivalence |
| H4: P9 vs P0r | -1.81 | [-3.9, +0.3] | 0.111 | 0.445 | inconclusive |

## A/A check: P0r vs P0 (identical prompts, stages M2 vs M1)

Δ = +1.11 pp, 95% CI [-0.8, +3.1], McNemar p = 0.322; discordant pairs 50 of 720 (6.9%); per model {'haiku': 0.09583333333333334, 'opus': 0.041666666666666664, 'sonnet': 0.07083333333333333}.

## Exploratory (BH-FDR)

| contrast | models | Δ pp | 95% CI | p | q (BH) | class |
|---|---|---|---|---|---|---|
| P10 vs P0 | haiku,sonnet,opus | -0.14 | [-2.1, +1.8] | 1 | 1 | practical equivalence |
| P9 vs P1 † | haiku,sonnet,opus | -1.39 | [-3.6, +0.8] | 0.26 | 0.347 | inconclusive |
| P9 vs P8 | haiku,sonnet,opus | -1.53 | [-3.6, +0.6] | 0.185 | 0.347 | inconclusive |
| P10 vs P0r † | haiku,sonnet,opus | -1.25 | [-3.1, +0.6] | 0.253 | 0.347 | practical equivalence |

† cross-stage contrast (conditions collected in different stages; see the A/A check).
