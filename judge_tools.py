# /// script
# requires-python = ">=3.10"
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""The judge's numeric tools: letter distance and meaning distance.

Usage: uv run judge_tools.py FILE_A FILE_B   -> JSON
       uv run judge_tools.py --selftest      -> the booklet's ORIG / R1 / R3 paradox
"""
import functools
import json
import os
import sys
from pathlib import Path

from rapidfuzz.distance import Levenshtein

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TQDM_DISABLE", "1")

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"
ORIG = "Dr. Cohen did not approve the budget for 2025, because the report arrived late."
R1 = "Dr. Cohen did not approve the 2025 budget because the report came late."
R3 = "Dr. Kahn approved the budget for 2025, although the report arrived late."


@functools.lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer  # slow import, load once

    return SentenceTransformer(MODEL_NAME)


def levenshtein_sim(a: str, b: str) -> float:
    """1 - edit distance / length of the longer text."""
    longest = max(len(a), len(b))
    return 1.0 if longest == 0 else 1 - Levenshtein.distance(a, b) / longest


def cosine_sim(a: str, b: str) -> float:
    """Dot product of normalized sentence embeddings."""
    va, vb = _model().encode([a, b], normalize_embeddings=True, show_progress_bar=False)
    return float(va @ vb)


def measure(a: str, b: str) -> dict:
    cos = cosine_sim(a, b)
    return {
        "levenshtein_sim": round(levenshtein_sim(a, b), 4),
        "cosine_sim": round(cos, 4),
        "cosine_dist": round(1 - cos, 4),
    }


def selftest() -> int:
    """Letters prefer the WRONG sentence (R3); meaning prefers the right one (R1)."""
    rows = {"ORIG vs R1": measure(ORIG, R1), "ORIG vs R3": measure(ORIG, R3)}
    print(f"{'pair':<12}{'levenshtein':>12}{'cosine':>9}{'cos_dist':>10}")
    for name, m in rows.items():
        print(f"{name:<12}{m['levenshtein_sim']:>12.2f}{m['cosine_sim']:>9.2f}{m['cosine_dist']:>10.2f}")
    good, bad = rows.values()
    paradox = bad["levenshtein_sim"] > good["levenshtein_sim"] and good["cosine_sim"] > bad["cosine_sim"]
    print("paradox reproduced:", paradox)
    return 0 if paradox else 1


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    a, b = (Path(p).read_text(encoding="utf-8").strip() for p in sys.argv[1:])
    print(json.dumps(measure(a, b)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
