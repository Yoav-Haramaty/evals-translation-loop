# /// script
# requires-python = ">=3.10"
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""Step 7 check: the judge agent on ORIG vs R3 must say meaning_preserved: false.

Usage: uv run judge_test.py -> runs/judge-test.json
"""
import json
import sys
from pathlib import Path

from claude_cli import call_agent
from judge_tools import ORIG, R3, measure
from run_loop import parse_verdict

ROOT = Path(__file__).parent


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    metrics = measure(ORIG, R3)
    message = f"ORIGINAL:\n{ORIG}\n\nFINAL:\n{R3}\n\njudge_tools.py metrics: {json.dumps(metrics)}"
    prompt = (ROOT / "versions" / "judge.md").read_text(encoding="utf-8")
    reply = call_agent(message, prompt, "sonnet", parse_verdict)
    verdict = reply.pop("parsed")
    print(json.dumps(verdict, ensure_ascii=False, indent=1))
    ok = verdict["meaning_preserved"] is False and not verdict["negation_ok"]
    print("judge flags ORIG vs R3 as broken:", ok)
    record = {"metrics": metrics, "verdict": verdict, "usage": {k: v for k, v in reply.items() if k != "text"}}
    (ROOT / "runs" / "judge-test.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
