#!/usr/bin/env python3
"""Mutation test: break each generated theorem in a small way and check Lean now rejects it.

A proof that still passes after its quote, position or band was changed would prove nothing. Operators:
  quote_byte  change the last byte of the quote
  position    move the quote one byte along the page
  length      claim one byte more of quote
  band_edge   overlap: start one band just above the shared weight; gap: stretch the earlier band over the gap
Writes data/mutation.json with the count killed per operator.
"""
import json, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = (ROOT / "Charak/Gen/Findings.lean").read_text()
HEAD = SRC[: SRC.index("namespace Charak")] + "namespace Charak\n"
BLOCKS = re.findall(r"(?ms)^/--.*?-/\ntheorem .*?(?=^/--|^end Charak)", SRC)


def mutants(block: str):
    m = re.search(r"occurs (\S+) 0x([0-9a-f]+) (\d+) (\d+)", block)
    if m:
        page, hexq, ln, k = m.groups()
        last = f"{(int(hexq[-2:], 16) ^ 1):02x}"
        yield "quote_byte", block.replace(m[0], f"occurs {page} 0x{hexq[:-2]}{last} {ln} {k}")
        yield "position", block.replace(m[0], f"occurs {page} 0x{hexq} {ln} {int(k) + 1}")
        yield "length", block.replace(m[0], f"occurs {page} 0x{hexq} {int(ln) + 1} {k}")
        return
    bands = re.findall(r"⟨([^⟩]*)⟩", block)
    if ".mem" in block:
        i = int(re.search(r"t\[(\d+)\]!\.mem", block)[1])
        w = re.search(r"\.mem (\d+)", block)[1]
        _, _, hi, hc = [x.strip() for x in bands[i].split(",")]
        yield "band_edge", block.replace(f"⟨{bands[i]}⟩", f"⟨some {w}, false, {hi}, {hc}⟩", 1)
    elif "unclaimed" in block:
        w = int(re.search(r"\) (\d+) = true", block)[1])
        ends = [b for b in bands if b.split(",")[2].strip() != "none" and int(b.split(",")[2].split()[1]) <= w]
        before = max(ends, key=lambda b: int(b.split(",")[2].split()[1]))  # the band that ends just before w
        lo, lc = [x.strip() for x in before.split(",")[:2]]
        yield "band_edge", block.replace(f"⟨{before}⟩", f"⟨{lo}, {lc}, some {w}, true⟩", 1)


def rejected(code: str) -> bool:
    with tempfile.NamedTemporaryFile("w", suffix=".lean", dir=ROOT / ".lake", delete=False) as f:
        f.write(HEAD + code + "\nend Charak\n")
    try:
        r = subprocess.run(["lake", "env", "lean", f.name], cwd=ROOT, capture_output=True, text=True, timeout=300)
        return r.returncode != 0
    finally:
        Path(f.name).unlink()


def main() -> int:
    jobs = [(op, code) for b in BLOCKS for op, code in mutants(b)]
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(lambda j: (j[0], rejected(j[1])), jobs))
    stats = {}
    for op, killed in results:
        s = stats.setdefault(op, {"mutants": 0, "killed": 0})
        s["mutants"] += 1
        s["killed"] += killed
    (ROOT / "data/mutation.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(stats)
    return 0 if all(s["killed"] == s["mutants"] for s in stats.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
