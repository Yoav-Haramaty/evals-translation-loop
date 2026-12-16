# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
"""Render real console logs as terminal-style PNGs for the README.

Usage: uv run make_screenshots.py OUT.png "TITLE" LOG.txt [LOG2.txt ...]
Text is copied verbatim from the log files: nothing is typed by hand.
"""
import sys
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BG, FG, DIM, BAR = "#1e1e1e", "#e6e6e6", "#8a8a8a", "#2d2d2d"
WIDTH = 118


def lines_of(paths: list[str]) -> list[str]:
    out = []
    for path in paths:
        for raw in Path(path).read_text(encoding="utf-8").splitlines():
            out.extend(textwrap.wrap(raw, WIDTH, replace_whitespace=False) or [""])
        out.append("")
    return out


def main() -> None:
    out, title, *paths = sys.argv[1:]
    lines = lines_of(paths)
    height = 0.6 + 0.205 * len(lines)
    fig = plt.figure(figsize=(13, height), facecolor=BG)
    fig.patches.append(plt.Rectangle((0, 1 - 0.42 / height), 1, 0.42 / height,
                                     transform=fig.transFigure, color=BAR))
    fig.text(0.012, 1 - 0.27 / height, f"PowerShell 7   {title}", color=DIM, fontsize=10,
             family="Consolas", va="center")
    for i, line in enumerate(lines):
        colour = DIM if line.startswith("$") else FG
        fig.text(0.012, 1 - (0.62 + 0.205 * i) / height, line, color=colour, fontsize=10,
                 family="Consolas", va="top")
    fig.savefig(out, dpi=130, facecolor=BG)
    print("saved", out, len(lines), "lines")


if __name__ == "__main__":
    main()
