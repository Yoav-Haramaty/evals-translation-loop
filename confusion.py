# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
"""Judge the judge: reference labels vs (1) the judge agent, (2) cosine >= 0.85.

Positive = meaning kept. Usage: uv run confusion.py -> results/confusion.md + .png
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS = Path(__file__).parent / "results"
THRESHOLD = 0.85
JUDGE, COSINE = "judge agent", f"cosine >= {THRESHOLD}"


def load(name: str) -> list[dict]:
    with (RESULTS / name).open(encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def matrix(pairs: list[tuple[bool, bool]]) -> dict:
    """pairs = (reference says kept, predictor says kept)."""
    m = {"TP": pairs.count((True, True)), "FP": pairs.count((False, True)),
         "FN": pairs.count((True, False)), "TN": pairs.count((False, False))}
    ratio = lambda a, b: a / b if b else float("nan")  # noqa: E731
    m["acc"] = ratio(m["TP"] + m["TN"], len(pairs))
    m["prec"] = ratio(m["TP"], m["TP"] + m["FP"])
    m["rec"] = ratio(m["TP"], m["TP"] + m["FN"])
    return m


def draw(tables: dict, source: str) -> None:
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11})
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.6))
    for ax, (name, m) in zip(axes, tables.items()):
        grid = [[m["TP"], m["FN"]], [m["FP"], m["TN"]]]
        ax.imshow(grid, cmap="Blues", vmin=0, vmax=10)
        for i, row in enumerate((("TP", "FN"), ("FP", "TN"))):
            for j, key in enumerate(row):
                colour = "white" if m[key] > 5 else "#191919"
                ax.text(j, i, f"{m[key]}\n{key}", ha="center", va="center", fontsize=15, color=colour)
        ax.set_xticks([0, 1], ["says kept", "says broken"])
        ax.set_yticks([0, 1], ["kept", "broken"])
        ax.set_ylabel(f"reference label ({source})", color="#666666")
        ax.set_title(f"{name}\naccuracy {m['acc']:.2f}, precision {m['prec']:.2f}, recall {m['rec']:.2f}",
                     fontsize=12)
        ax.tick_params(length=0)
        for spine in ax.spines.values():
            spine.set_visible(False)
    fig.tight_layout()
    fig.savefig(RESULTS / "confusion.png", dpi=160, facecolor="white")


def main() -> None:
    scores = {f"{r['text']}-{r['noise']}-{float(r['level'])}": r for r in load("A.csv")}
    sheet = load("human.csv")
    missing = [r["id"] for r in sheet if r["human_kept"].strip().lower() not in ("yes", "no")]
    if missing:
        raise SystemExit(f"human_kept must be yes/no, still empty for: {missing}")
    rows = [{"id": r["id"], "kept": r["human_kept"].strip().lower() == "yes",
             "judge": scores[r["id"]]["meaning_preserved"] == "True",
             "score": scores[r["id"]]["judge_score"],
             "cos": float(scores[r["id"]]["cosine_sim"])} for r in sheet]
    source = ", ".join(sorted({r["labeler"] or "human" for r in sheet}))
    basis = ", ".join(sorted({r.get("basis") or "not stated" for r in sheet}))
    tables = {JUDGE: matrix([(r["kept"], r["judge"]) for r in rows]),
              COSINE: matrix([(r["kept"], r["cos"] >= THRESHOLD) for r in rows])}
    lines = ["# Confusion matrices (positive = meaning kept)", "",
             f"Reference labels: **{source}**, {len(rows)} rows. Basis: {basis}.", "",
             "| | TP | FP | FN | TN | acc | prec | rec |", "|---|---|---|---|---|---|---|---|"]
    for name, m in tables.items():
        lines.append(f"| {name} | {m['TP']} | {m['FP']} | {m['FN']} | {m['TN']} "
                     f"| {m['acc']:.2f} | {m['prec']:.2f} | {m['rec']:.2f} |")
    lines += ["", "| id | reference | judge (score) | cosine | note |", "|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: r["id"]):
        trap = r["cos"] >= THRESHOLD and not r["kept"]
        miss = r["judge"] != r["kept"]
        note = "; ".join(filter(None, ["**high cosine, broken meaning**" if trap else "",
                                       "judge disagrees with the label" if miss else ""]))
        lines.append(f"| {r['id']} | {'kept' if r['kept'] else 'broken'} | "
                     f"{'kept' if r['judge'] else 'broken'} ({r['score']}) | {r['cos']:.2f} | {note} |")
    acc = {name: m["acc"] for name, m in tables.items()}
    best = "They tie" if acc[JUDGE] == acc[COSINE] else f"The {max(acc, key=acc.get)} agrees more"
    lines += ["", f"{best} with the reference labels ({acc[JUDGE]:.2f} vs {acc[COSINE]:.2f}). "
              "Ten labels are a demonstration of the method, not evidence (error range about ±23%).", ""]
    (RESULTS / "confusion.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    draw(tables, source)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
