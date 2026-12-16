"""Paired permutation test, A vs B. Usage: uv run ab_test.py -> results/ab.md

H0: B is not better than A. Under H0 the sign of every paired difference is arbitrary,
so we flip signs at random and count how often chance alone does as well as B did.
"""
import csv
import random
import statistics as st
import sys
from pathlib import Path

RESULTS = Path(__file__).parent / "results"
FLIPS, SEED, ALPHA = 10_000, 0, 0.05


def load(version: str) -> dict:
    with (RESULTS / f"{version}.csv").open(encoding="utf-8") as fh:
        return {(r["text"], r["noise"], r["level"]): r for r in csv.DictReader(fh)}


def permutation_p(diffs: list[float]) -> float:
    """One-sided p, with the +1 correction so p is never exactly 0."""
    rng = random.Random(SEED)
    observed = sum(diffs)
    hits = sum(sum(d if rng.random() < 0.5 else -d for d in diffs) >= observed - 1e-12
               for _ in range(FLIPS))
    return (hits + 1) / (FLIPS + 1)


def compare(a: dict, b: dict, metric: str) -> dict:
    x, y = ([float(side[k][metric]) for k in sorted(a)] for side in (a, b))
    diffs = [q - p for p, q in zip(x, y)]
    sd = st.stdev(diffs)
    return {"metric": metric, "A": st.mean(x), "B": st.mean(y), "diff": st.mean(diffs),
            "p": permutation_p(diffs), "effect": st.mean(diffs) / sd if sd else 0.0,
            "up": sum(d > 0 for d in diffs), "down": sum(d < 0 for d in diffs)}


def verdict(r: dict) -> str:
    if r["p"] < ALPHA:
        return f"on {r['metric']} we reject H0 (p = {r['p']:.3f} < {ALPHA})"
    return f"on {r['metric']} an improvement was not proven (p = {r['p']:.3f} >= {ALPHA})"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    a, b = load("A"), load("B")
    if a.keys() != b.keys():
        raise SystemExit("A and B were not run on the same grid")
    tests = [compare(a, b, m) for m in ("judge_score", "cosine_sim")]
    lines = ["# A/B test: one-line prompt (A) vs role + silent checklist (B)", "",
             "**H0:** version B is not better than version A.", "",
             f"Pairs: {len(a)} (4 texts x 5 noise conditions, same seed 42). "
             f"Paired permutation test, {FLIPS:,} random sign flips, seed {SEED}, one-sided.", "",
             "| metric | mean A | mean B | diff | p | effect size (diff / sd) | B better / worse / tied |",
             "|---|---|---|---|---|---|---|"]
    for r in tests:
        tied = len(a) - r["up"] - r["down"]
        lines.append(f"| {r['metric']} | {r['A']:.3f} | {r['B']:.3f} | {r['diff']:+.3f} | {r['p']:.3f} "
                     f"| {r['effect']:+.2f} | {r['up']} / {r['down']} / {tied} |")
    lines += ["", f"**Conclusion:** {'; '.join(map(verdict, tests))}.", ""]
    (RESULTS / "ab.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
