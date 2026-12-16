# evals.md: what we proved, and what we did not

**1. Setup.** Three translator sub-agents (`translator-fr|he|en`, **haiku**) run the loop EN → FR → HE → EN; an independent **judge** (**sonnet**) sees only ORIGINAL + FINAL + the [`judge_tools.py`](judge_tools.py) metrics. Every step is a fresh, isolated `claude -p` (empty folder, no tools, no MCP, no settings). Test set: 4 psychology texts ([`texts/`](texts/)): abstract, news, idioms, and a factual text with names, numbers, a date and negations. Grid: 4 texts × {none, char 20%, char 40%, word 20%, word 40%}, seed 42, noise injected by [`noise.py`](noise.py) before `translator-fr` only. Version A = one-line prompts; version B = ROLE + TASK with a silent checklist + FORMAT ([`versions/`](versions/)).

**2. Results.** [`A.csv`](results/A.csv), [`B.csv`](results/B.csv), [`noise-A.png`](results/noise-A.png), [`confusion.md`](results/confusion.md), [`ab.md`](results/ab.md), [`audit.md`](results/audit.md), logs in [`runs/`](runs/).

| condition | judge A | judge B | cosine A | cosine B | kept A | kept B |
|---|---|---|---|---|---|---|
| none 0% | 3.50 | 4.00 | 0.86 | 0.93 | 3/4 | 4/4 |
| char 20% | 2.75 | 2.75 | 0.92 | 0.92 | 2/4 | 3/4 |
| char 40% | 1.50 | 2.00 | 0.78 | 0.87 | 0/4 | 1/4 |
| word 20% | 1.00 | 1.00 | 0.72 | 0.71 | 0/4 | 0/4 |
| word 40% | 1.50 | 1.25 | 0.40 | 0.37 | 1/4 | 0/4 |

Word noise hurts more than char noise: the translators repair typos but translate a random word faithfully. A/B: judge 2.05 → 2.20 (p = 0.347, effect 0.15), cosine 0.738 → 0.760 (p = 0.382). **H0 is not rejected: an improvement of B was not proven** (that is not "B is worse").

**3. When does each metric lie?**
- **Levenshtein** lies on every good paraphrase (0.59 for a correct idiom round trip, t3, judge 4/5) and rewards a wrong sentence that shares letters (self-test: R3 0.76 > R1 0.73).
- **Cosine** lies when one fact flips: `t4-char-0.2` scored **0.96** although *Eitan Ron* became *Eyal Ravon*; 5 rows across A and B had cosine ≥ 0.85 with broken meaning.
- **The judge** is strict on form: it failed `t4-none-0.0` (a stray French line plus meta text) that the human label accepted, and passed `t1-word-0.4` although "sleep did not improve" became "did not differ".
- **Safety filter:** 40% word noise ("cactus … pirate …") made the API refuse some calls. A refusal is a product failure, so it was logged (`refused: true`) and judged, never hidden.

**4. 10/90 audit** ([`audit.md`](results/audit.md), from the logs, checked against the CSVs). Product calls (translators, version A): **$0.033, 8% of cost**. Testing (judge A and B, all of version B): **$0.37, 92%**. Not in the CSVs: step 4 demo $0.23, blind labels $0.13, judge test $0.007. Total $0.77, about 1/10 building and 9/10 checking, as the lecture predicts.

**5. Limits.** 4 texts, 1 repeat, 1 seed: n = 20 pairs, so any gap under ~0.5 judge points is noise. The 10 reference labels are **one human's (Yoav Haramaty), but not blind**: they were decided from a list of differences and after a model's recommendation. They match an earlier blind labeling by a separate model (claude-opus) 10/10, which is therefore not independent evidence. Ten labels give ±23% at best. The judge and the translators are all Claude models (self-preference risk).

**6. Next steps for the homework.** The "Catch the fake" game reuses `judge_tools.py` cosine as its scorer (claim ~ fake ≥ 0.75, correction ~ truth ≥ 0.80), and this page shows why that scorer needs a human appeal: cosine misses a flipped name or number. To trust the numbers here: more texts, repeats with several seeds, blind human labels from two people, and a chosen cosine threshold instead of a fixed 0.85.
