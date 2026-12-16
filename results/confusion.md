# Confusion matrices (positive = meaning kept)

Reference labels: **Yoav Haramaty (human)**, 10 rows. Basis: list of differences + a model's recommendation; not blind.

| | TP | FP | FN | TN | acc | prec | rec |
|---|---|---|---|---|---|---|---|
| judge agent | 0 | 1 | 1 | 8 | 0.80 | 0.00 | 0.00 |
| cosine >= 0.85 | 0 | 2 | 1 | 7 | 0.70 | 0.00 | 0.00 |

| id | reference | judge (score) | cosine | note |
|---|---|---|---|---|
| t1-char-0.4 | broken | broken (2) | 0.81 |  |
| t1-word-0.4 | broken | kept (3) | 0.91 | **high cosine, broken meaning**; judge disagrees with the label |
| t2-char-0.4 | broken | broken (1) | 0.83 |  |
| t2-word-0.4 | broken | broken (1) | 0.07 |  |
| t3-char-0.4 | broken | broken (2) | 0.71 |  |
| t3-word-0.2 | broken | broken (1) | 0.83 |  |
| t4-char-0.2 | broken | broken (2) | 0.96 | **high cosine, broken meaning** |
| t4-char-0.4 | broken | broken (1) | 0.76 |  |
| t4-none-0.0 | kept | broken (2) | 0.68 | judge disagrees with the label |
| t4-word-0.4 | broken | broken (1) | 0.57 |  |

The judge agent agrees more with the reference labels (0.80 vs 0.70). Ten labels are a demonstration of the method, not evidence (error range about ±23%).
