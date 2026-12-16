# /// script
# requires-python = ">=3.10"
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""Manager agent: 4 texts x 5 noise conditions = 20 loops, 4 calls per loop.

Usage: uv run run_loop.py --version A [--workers 4] [--resume]
"""
import argparse
import csv
import json
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from claude_cli import call_agent
from judge_tools import measure
from noise import add_noise

ROOT = Path(__file__).parent
SEED = 42
CONDITIONS = [("none", 0.0), ("char", 0.2), ("char", 0.4), ("word", 0.2), ("word", 0.4)]
CHAIN = [("fr", "french"), ("he", "hebrew"), ("en", "final")]
COLUMNS = ["text", "noise", "level", "cosine_sim", "levenshtein_sim", "judge_score",
           "meaning_preserved", "input_tokens", "output_tokens", "cost_usd", "seconds"]
LOCK = threading.Lock()


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def parse_verdict(text: str) -> dict:
    """First JSON object in the judge's reply, checked against the rubric schema."""
    match = re.search(r"\{.*?\}", text, re.S)
    if not match:
        raise ValueError(f"judge returned no JSON: {text[:120]}")
    verdict = json.loads(match.group())
    if verdict.get("score") not in (1, 2, 3, 4, 5):
        raise ValueError(f"bad score: {verdict.get('score')}")
    for key in ("meaning_preserved", "names_ok", "numbers_ok", "negation_ok", "invented"):
        if not isinstance(verdict.get(key), bool):
            raise ValueError(f"{key} is not a boolean")
    return verdict


def run_one(version: str, name: str, kind: str, level: float) -> dict:
    """One loop: noise -> FR -> HE -> EN -> metrics -> judge (original + final only)."""
    original = read(ROOT / "texts" / f"{name}.txt")
    record = {"id": f"{name}-{kind}-{level}", "version": version, "text": name, "noise": kind,
              "level": level, "seed": SEED, "original": original,
              "noisy": add_noise(original, kind, level, SEED)}
    steps, current = {}, record["noisy"]
    for lang, field in CHAIN:
        prompt = read(ROOT / "versions" / version / f"translator-{lang}.md")
        steps[lang] = call_agent(current, prompt, "haiku")
        output = steps[lang].pop("text")
        if output is None:  # the API safety filter refused: the product failed, the chain stops
            current = record["final"] = f"[no translation: the API safety filter refused step {lang}]"
            break
        current = record[field] = output
    with LOCK:  # one embedding model, shared by the threads
        record["metrics"] = measure(original, current)
    message = (f"ORIGINAL:\n{original}\n\nFINAL:\n{current}\n\n"
               f"judge_tools.py metrics: {json.dumps(record['metrics'])}")
    steps["judge"] = call_agent(message, read(ROOT / "versions" / "judge.md"), "sonnet", parse_verdict)
    steps["judge"].pop("text")
    record["judge"] = steps["judge"].pop("parsed")
    record["steps"] = steps
    record["finished_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return record


def to_row(rec: dict) -> dict:
    total = lambda key: sum(step[key] for step in rec["steps"].values())  # noqa: E731
    return {"text": rec["text"], "noise": rec["noise"], "level": rec["level"],
            "cosine_sim": rec["metrics"]["cosine_sim"],
            "levenshtein_sim": rec["metrics"]["levenshtein_sim"],
            "judge_score": rec["judge"]["score"],
            "meaning_preserved": rec["judge"]["meaning_preserved"],
            "input_tokens": total("input_tokens"), "output_tokens": total("output_tokens"),
            "cost_usd": round(total("cost_usd"), 6), "seconds": round(total("seconds"), 1)}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", choices=["A", "B"], required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--resume", action="store_true", help="keep loops already in the log")
    args = parser.parse_args()
    log = ROOT / "runs" / f"log-{args.version}.jsonl"
    done = {}
    if args.resume and log.exists():
        done = {r["id"]: r for r in map(json.loads, read(log).splitlines())}
    else:
        log.write_text("", encoding="utf-8")
    grid = [(p.stem, kind, level) for p in sorted((ROOT / "texts").glob("t*.txt"))
            for kind, level in CONDITIONS]
    todo = [g for g in grid if f"{g[0]}-{g[1]}-{g[2]}" not in done]
    measure("warm", "up")  # load the model before the threads start
    start = time.perf_counter()
    with ThreadPoolExecutor(args.workers) as pool:
        futures = [pool.submit(run_one, args.version, *g) for g in todo]
        for future in as_completed(futures):
            rec = future.result()
            done[rec["id"]] = rec
            with log.open("a", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            print(f"[{len(done):>2}/{len(grid)}] {rec['text']} {rec['noise']:<4} {rec['level']}  "
                  f"cos {rec['metrics']['cosine_sim']:.2f}  judge {rec['judge']['score']}  "
                  f"{'OK' if rec['judge']['meaning_preserved'] else 'FAIL'}", flush=True)
    rows = [to_row(done[f"{n}-{k}-{lv}"]) for n, k, lv in grid]
    out = ROOT / "results" / f"{args.version}.csv"
    with out.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"saved {out.relative_to(ROOT)}, {log.relative_to(ROOT)}")
    print(f"{4 * len(rows)} calls, {sum(r['input_tokens'] for r in rows):,} tokens in, "
          f"{sum(r['output_tokens'] for r in rows):,} out, ${sum(r['cost_usd'] for r in rows):.2f}, "
          f"{time.perf_counter() - start:.0f}s")


if __name__ == "__main__":
    main()
