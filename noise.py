"""Deterministic noise for the manager agent: breaks the input BEFORE translator-fr only.

Usage: uv run noise.py FILE --type char|word --level 0.2 --seed 42
Standard library only. Same seed -> same output.
"""
import argparse
import random
import re
import sys
from pathlib import Path

NEIGHBOURS = {
    "q": "wa", "w": "qes", "e": "wrd", "r": "etf", "t": "ryg", "y": "tuh",
    "u": "yij", "i": "uok", "o": "ipl", "p": "ol", "a": "qsz", "s": "adw",
    "d": "sfe", "f": "dgr", "g": "fht", "h": "gjy", "j": "hku", "k": "jli",
    "l": "kop", "z": "xa", "x": "zcs", "c": "xvd", "v": "cbf", "b": "vng",
    "n": "bmh", "m": "nj",
}
RANDOM_WORDS = [
    "banana", "spaceship", "violin", "cactus", "umbrella", "penguin",
    "volcano", "sandwich", "ladder", "pirate", "carpet", "trumpet",
    "iceberg", "pumpkin", "bicycle", "lantern", "dolphin", "teapot",
]


def _check(level: float) -> None:
    if not 0 <= level <= 1:
        raise ValueError(f"level must be between 0 and 1, got {level}")


def _neighbour(ch: str, rng: random.Random) -> str:
    """A key next to `ch` on a QWERTY keyboard, keeping the case."""
    new = rng.choice(NEIGHBOURS.get(ch.lower(), ch.lower()))
    return new.upper() if ch.isupper() else new


def char_noise(text: str, level: float, seed: int) -> str:
    """Corrupt a fraction `level` of the letters: replace, delete or swap."""
    _check(level)
    rng = random.Random(seed)
    letters = [i for i, ch in enumerate(text) if ch.isalpha()]
    chosen = set(rng.sample(letters, round(level * len(letters))))
    out, i = [], 0
    while i < len(text):
        ch = text[i]
        if i not in chosen:
            out.append(ch)
            i += 1
            continue
        action = rng.choice(["replace", "delete", "swap"])
        has_next = i + 1 < len(text) and text[i + 1].isalpha()
        if action == "swap" and has_next:
            out.append(text[i + 1] + ch)
            i += 2  # the swapped partner is already written
            continue
        if action != "delete":  # replace, or a swap with no letter after it
            out.append(_neighbour(ch, rng))
        i += 1
    return "".join(out)


def word_noise(text: str, level: float, seed: int) -> str:
    """Replace a fraction `level` of the words by unrelated words."""
    _check(level)
    rng = random.Random(seed)
    parts = re.split(r"(\s+)", text)
    words = [i for i, part in enumerate(parts) if re.search(r"\w", part)]
    for i in rng.sample(words, round(level * len(words))):
        core = re.search(r"\w(?:.*\w)?", parts[i])  # keeps punctuation around it
        parts[i] = parts[i][:core.start()] + rng.choice(RANDOM_WORDS) + parts[i][core.end():]
    return "".join(parts)


def add_noise(text: str, kind: str, level: float, seed: int) -> str:
    """Single entry point used by run_loop.py."""
    if kind == "none" or level == 0:
        return text
    return {"char": char_noise, "word": word_noise}[kind](text, level, seed)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--type", choices=["char", "word"], required=True)
    parser.add_argument("--level", type=float, default=0.2)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    text = args.file.read_text(encoding="utf-8").strip()
    print(add_noise(text, args.type, args.level, args.seed))


if __name__ == "__main__":
    main()
