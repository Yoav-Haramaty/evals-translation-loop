"""10/90 audit: product calls (translators) vs testing calls. Usage: uv run audit.py

The CSV holds the total per loop; the split per agent comes from runs/log-*.jsonl.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent
KEYS = ("calls", "input_tokens", "output_tokens", "cost_usd")


def split(version: str) -> dict:
    """Totals for translators and judge, checked against the CSV total."""
    total = {"translators": dict.fromkeys(KEYS, 0), "judge": dict.fromkeys(KEYS, 0)}
    log = (ROOT / "runs" / f"log-{version}.jsonl").read_text(encoding="utf-8")
    for rec in map(json.loads, log.splitlines()):
        for agent, step in rec["steps"].items():
            bucket = total["judge" if agent == "judge" else "translators"]
            bucket["calls"] += 1
            for key in KEYS[1:]:
                bucket[key] += step[key]
    with (ROOT / "results" / f"{version}.csv").open(encoding="utf-8") as fh:
        csv_cost = sum(float(r["cost_usd"]) for r in csv.DictReader(fh))
    if abs(csv_cost - sum(b["cost_usd"] for b in total.values())) > 0.001:
        raise SystemExit(f"log and CSV disagree on the cost of {version}")
    return total


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    a, b = split("A"), split("B")
    rows = [("Product: translators, version A", a["translators"]), ("Testing: judge, version A", a["judge"]),
            ("Testing: translators, version B", b["translators"]), ("Testing: judge, version B", b["judge"])]
    cost = sum(r["cost_usd"] for _, r in rows)
    tokens = sum(r["input_tokens"] + r["output_tokens"] for _, r in rows)
    lines = ["# 10/90 audit", "", "| what | calls | tokens in | tokens out | cost (USD) | share of cost |",
             "|---|---|---|---|---|---|"]
    for name, r in rows:
        lines.append(f"| {name} | {r['calls']} | {r['input_tokens']:,} | {r['output_tokens']:,} "
                     f"| {r['cost_usd']:.3f} | {r['cost_usd'] / cost:.0%} |")
    product = rows[0][1]
    share = (product["input_tokens"] + product["output_tokens"]) / tokens
    lines += ["", f"**Total:** {sum(r['calls'] for _, r in rows)} calls, {tokens:,} tokens, ${cost:.2f}. "
              f"Product {product['cost_usd'] / cost:.0%} of cost and {share:.0%} of tokens; the rest is testing.", "",
              "Input tokens include cached tokens. Cost is `total_cost_usd` as reported by the CLI.", ""]
    (ROOT / "results" / "audit.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
