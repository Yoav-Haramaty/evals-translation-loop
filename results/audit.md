# 10/90 audit

| what | calls | tokens in | tokens out | cost (USD) | share of cost |
|---|---|---|---|---|---|
| Product: translators, version A | 56 | 66,737 | 39,405 | 0.033 | 8% |
| Testing: judge, version A | 20 | 30,611 | 4,091 | 0.163 | 41% |
| Testing: translators, version B | 60 | 79,128 | 61,871 | 0.046 | 11% |
| Testing: judge, version B | 20 | 30,204 | 3,663 | 0.157 | 39% |

**Total:** 156 calls, 315,710 tokens, $0.40. Product 8% of cost and 34% of tokens; the rest is testing.

Input tokens include cached tokens. Cost is `total_cost_usd` as reported by the CLI.
