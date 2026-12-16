# A/B test: one-line prompt (A) vs role + silent checklist (B)

**H0:** version B is not better than version A.

Pairs: 20 (4 texts x 5 noise conditions, same seed 42). Paired permutation test, 10,000 random sign flips, seed 0, one-sided.

| metric | mean A | mean B | diff | p | effect size (diff / sd) | B better / worse / tied |
|---|---|---|---|---|---|---|
| judge_score | 2.050 | 2.200 | +0.150 | 0.347 | +0.15 | 3 / 2 / 15 |
| cosine_sim | 0.738 | 0.760 | +0.022 | 0.382 | +0.07 | 10 / 10 / 0 |

**Conclusion:** on judge_score an improvement was not proven (p = 0.347 >= 0.05); on cosine_sim an improvement was not proven (p = 0.382 >= 0.05).
