"""Provisional blind labels for results/human.csv, made by a separate model, NOT by a human.

Usage: python label_proxy.py  (fills only empty human_kept cells; labeler = "claude-opus proxy")
The labeler sees only ORIGINAL and FINAL: no score, no judge, no noise level.
A human should overwrite human_kept with their own yes/no and set labeler = "human".
"""
import csv
import json
from pathlib import Path

from claude_cli import call_agent

ROOT = Path(__file__).parent
SHEET = ROOT / "results" / "human.csv"
PROMPT = """You are a careful bilingual annotator labelling translation round trips.
You get ORIGINAL and FINAL. Decide only one thing: is the meaning kept?
Answer "yes" if a reader of FINAL would learn the same facts and claims as from ORIGINAL
(same people, numbers, dates, negations, causes and conclusions; wording may differ).
Answer "no" if any of those changed, was lost or was invented.
Reply ONLY with JSON: {"kept": "yes"|"no", "why": "one line"}"""


def parse(text: str) -> dict:
    answer = json.loads(text[text.index("{"): text.rindex("}") + 1])
    if answer.get("kept") not in ("yes", "no"):
        raise ValueError("kept must be yes or no")
    return answer


def main() -> None:
    with SHEET.open(encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    log = (ROOT / "runs" / "labels-proxy.jsonl").open("a", encoding="utf-8", newline="\n")
    for row in rows:
        if row["human_kept"].strip():
            continue
        reply = call_agent(f"ORIGINAL:\n{row['original']}\n\nFINAL:\n{row['final']}", PROMPT, "opus", parse)
        row["human_kept"], row["labeler"] = reply["parsed"]["kept"], "claude-opus proxy (not a human)"
        log.write(json.dumps({"id": row["id"], **reply["parsed"], "cost_usd": reply["cost_usd"],
                              "model": reply["model"]}, ensure_ascii=False) + "\n")
        print(row["id"], reply["parsed"]["kept"], "-", reply["parsed"]["why"][:110])
    with SHEET.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
