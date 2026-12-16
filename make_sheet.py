"""Blind labelling sheet: 10 rows of version A, seed 1, at least 4 from 40% noise.

Usage: uv run make_sheet.py -> results/human.csv (no score and no judge column).
"""
import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).parent
SEED, SIZE, MIN_HARD = 1, 10, 4


def main() -> None:
    lines = (ROOT / "runs" / "log-A.jsonl").read_text(encoding="utf-8").splitlines()
    records = sorted(map(json.loads, lines), key=lambda r: r["id"])
    rng = random.Random(SEED)
    hard = rng.sample([r for r in records if r["level"] == 0.4], MIN_HARD)
    rest = rng.sample([r for r in records if r not in hard], SIZE - MIN_HARD)
    chosen = hard + rest
    rng.shuffle(chosen)
    out = ROOT / "results" / "human.csv"
    if out.exists():
        raise SystemExit("results/human.csv exists: delete it first to start a new sheet")
    with out.open("w", encoding="utf-8-sig", newline="") as fh:  # BOM so Excel reads it
        writer = csv.writer(fh)
        writer.writerow(["id", "original", "final", "human_kept", "labeler"])
        writer.writerows([r["id"], r["original"], r["final"], "", ""] for r in chosen)
    print("wrote", out.relative_to(ROOT), [r["id"] for r in chosen])


if __name__ == "__main__":
    main()
