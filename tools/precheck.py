#!/usr/bin/env python3
"""A model reads each finding next to its cited pages and says whether it is true of the text.

This is not a person's check and is never shown as one. It only orders the queue a person works through.
Writes data/precheck.json: finding id -> {verdict, reason, model}. Already checked ids are skipped.
"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL = "sonnet"
OUT = ROOT / "data/precheck.json"


def page_text(sha: str, n: int) -> str:
    return next(p["text"] for p in json.loads((ROOT / f"data/text/{sha}.json").read_text())["pages"] if p["n"] == n)


def ask(f: dict) -> dict:
    pages = {(c["sha256"], c["page"]) for c in f["cites"]} | {tuple(p) for p in f.get("pages", [])}
    body = f"FINDING:\n{f['text']}\n\nQUOTES CITED:\n" + "\n".join(f"- {c['quote']}" for c in f["cites"]) + "\n\n" + \
        "\n\n".join(f"PAGE {sha[:12]} p{n}:\n{page_text(sha, n)}" for sha, n in sorted(pages))
    r = subprocess.run(["claude", "-p", "--model", MODEL, "--tools", "", "--strict-mcp-config", "--no-session-persistence",
                        "--output-format", "text", "--system-prompt-file", str(ROOT / "prompts/precheck.md")],
                       input=body, capture_output=True, text=True, cwd="/tmp", timeout=600)
    out = r.stdout.strip()
    try:
        v = json.loads(out[out.index("{"): out.rindex("}") + 1])
        assert v["verdict"] in ("true", "false", "unclear")
    except (ValueError, KeyError, AssertionError):
        v = {"verdict": "unclear", "reason": f"unreadable answer: {out[:200]}"}
    return {**v, "model": MODEL}


def main() -> int:
    done = json.loads(OUT.read_text()) if OUT.exists() else {}
    findings = json.loads((ROOT / "data/findings.json").read_text())
    done = {k: v for k, v in done.items() if k in {f["id"] for f in findings}}  # drop verdicts on findings that no longer exist
    todo = [f for f in findings if f["id"] not in done]
    with ThreadPoolExecutor(6) as pool:
        for f, v in zip(todo, pool.map(ask, todo)):
            done[f["id"]] = v
            OUT.write_text(json.dumps(done, indent=1, ensure_ascii=False) + "\n")
    counts = {}
    for v in done.values():
        counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
    print(f"{len(todo)} new; all: {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
