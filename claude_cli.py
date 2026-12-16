"""One isolated agent call = one fresh `claude -p` process that lives and dies.

Isolation: empty temp folder as cwd, no tools, no MCP servers, no skills, no
user/project settings, no saved session. The agent sees its system prompt and stdin.
"""
import json
import os
import random
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

TIMEOUT_S = 240
REFUSAL = "can't help with this"  # the API safety filter refused the input
ISOLATION = [
    "--tools", "", "--strict-mcp-config", "--setting-sources", "",
    "--disable-slash-commands", "--no-session-persistence",
]


def find_claude() -> str:
    """Locate the CLI. On Windows prefer claude.exe: a .cmd cuts multi-line prompts."""
    found = shutil.which("claude")
    if not found:
        raise SystemExit("claude CLI not found on PATH")
    exe = Path(found).parent / "node_modules/@anthropic-ai/claude-code/bin/claude.exe"
    return str(exe) if os.name == "nt" and exe.exists() else found


def call_once(text: str, system_prompt: str, model: str) -> dict:
    """Run one call and return the answer with its real usage numbers."""
    cmd = [find_claude(), "-p", "--model", model, "--system-prompt", system_prompt,
           "--output-format", "json", *ISOLATION]
    start = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="agent-", ignore_cleanup_errors=True) as empty:
        proc = subprocess.run(cmd, input=text, capture_output=True, text=True,
                              encoding="utf-8", cwd=empty, timeout=TIMEOUT_S)
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(f"no JSON from claude: {(proc.stderr or proc.stdout)[:300]}") from None
    refused = data.get("is_error") and REFUSAL in str(data.get("result"))
    if (data.get("is_error") and not refused) or not str(data.get("result", "")).strip():
        raise RuntimeError(f"claude error: {str(data.get('result'))[:300]}")
    usage = data["usage"]
    return {
        "text": None if refused else data["result"].strip(),
        "refused": bool(refused),
        "model": ",".join(data.get("modelUsage", {})) or model,
        "input_tokens": usage["input_tokens"] + usage.get("cache_creation_input_tokens", 0)
        + usage.get("cache_read_input_tokens", 0),
        "output_tokens": usage["output_tokens"],
        "cost_usd": data["total_cost_usd"],
        "seconds": round(time.perf_counter() - start, 2),
    }


def call_agent(text: str, system_prompt: str, model: str, parse=None, retries: int = 4) -> dict:
    """call_once with exponential backoff. `parse` may reject a malformed answer.

    Failed attempts are counted in `attempts`, so a retry is never hidden in the log.
    A refusal is retried once; if it stands, it is returned as a result (`refused`).
    """
    for attempt in range(1, retries + 1):
        try:
            reply = call_once(text, system_prompt, model)
            if reply["refused"] and attempt < 2:
                raise RuntimeError("refused by the safety filter, trying once more")
            if parse and not reply["refused"]:
                reply["parsed"] = parse(reply["text"])
            reply["attempts"] = attempt
            return reply
        except (RuntimeError, ValueError, subprocess.TimeoutExpired) as err:
            if "authenticate" in str(err) or attempt == retries:
                raise
            wait = 5 * 2 ** (attempt - 1) + random.random() * 3
            print(f"  retry {attempt}/{retries - 1} in {wait:.0f}s: {str(err)[:120]}", flush=True)
            time.sleep(wait)
    raise AssertionError("unreachable")
