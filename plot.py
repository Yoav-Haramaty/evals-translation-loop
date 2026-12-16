# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
"""Quality vs noise. Usage: uv run plot.py [A|B] -> results/noise-<V>.png"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
METRICS = {  # column: (label, colour, marker, scale)
    "cosine_sim": ("cosine_sim (meaning)", "#257de0", "o", 1),
    "levenshtein_sim": ("levenshtein_sim (letters)", "#f47230", "s", 1),
    "judge_score": ("judge_score / 5 (rubric)", "#00b894", "^", 5),
}
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def means(rows: list[dict], kind: str, metric: str, scale: int) -> tuple[list, list]:
    """Mean over the texts per level. Level 0 is the shared no-noise condition."""
    groups = defaultdict(list)
    for row in rows:
        if row["noise"] in ("none", kind):
            groups[float(row["level"])].append(float(row[metric]) / scale)
    levels = sorted(groups)
    return [lv * 100 for lv in levels], [sum(groups[lv]) / len(groups[lv]) for lv in levels]


def main() -> None:
    version = sys.argv[1] if len(sys.argv) > 1 else "A"
    with (ROOT / "results" / f"{version}.csv").open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11, "text.color": INK})
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.9), sharey=True)
    for ax, kind in zip(axes, ("char", "word")):
        for metric, (label, colour, marker, scale) in METRICS.items():
            x, y = means(rows, kind, metric, scale)
            ax.plot(x, y, color=colour, marker=marker, markersize=8, linewidth=2, label=label,
                    markeredgecolor="white", markeredgewidth=1.5)
            print(f"{kind:<5}{metric:<16}", [round(v, 3) for v in y])
        ax.set(xlim=(-2, 42), ylim=(0, 1.04), xticks=[0, 20, 40])
        ax.set_xticklabels(["0%", "20%", "40%"])
        ax.set_title(f"{kind} noise", fontsize=12, color=INK)
        ax.set_xlabel("noise level", color=MUTED)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.tick_params(colors=MUTED, length=0)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color("#c9c9c9")
    axes[0].set_ylabel("score (0-1)", color=MUTED)
    texts = len({r["text"] for r in rows})
    fig.suptitle(f"Quality vs. noise, version {version} (mean of {texts} texts, 1 run, seed 42)",
                 fontsize=14, fontweight="bold", x=0.02, ha="left")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False)
    fig.tight_layout(rect=(0, 0.07, 1, 0.98))
    out = ROOT / "results" / f"noise-{version}.png"
    fig.savefig(out, dpi=160, facecolor="white")
    print("saved", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
