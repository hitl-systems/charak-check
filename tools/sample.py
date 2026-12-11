#!/usr/bin/env python3
"""Draw a fixed random sample of agreed records for a person to check against the page (accuracy of the readings).

Writes data/audit_sample.jsonl. A person records each verdict in audit.json as {record id: "right" | "wrong"}.
With verdicts present, prints the measured accuracy with a 95% Wilson interval.
"""
import json, math, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIZE = 100


def wilson(k: int, n: int) -> tuple[float, float]:
    p, z = k / n, 1.96
    mid, half = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (mid - half) / (1 + z * z / n), (mid + half) / (1 + z * z / n)


def main() -> int:
    recs = [json.loads(l) for l in (ROOT / "data/records.jsonl").open()]
    sample = random.Random(20261211).sample(recs, min(SIZE, len(recs)))
    with (ROOT / "data/audit_sample.jsonl").open("w") as f:
        for r in sample:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    done = json.loads((ROOT / "audit.json").read_text()) if (ROOT / "audit.json").exists() else {}
    verdicts = [done[r["id"]] for r in sample if r["id"] in done]
    if verdicts:
        k = verdicts.count("right")
        lo, hi = wilson(k, len(verdicts))
        print(f"{k}/{len(verdicts)} right ({lo:.0%} to {hi:.0%}, 95%)")
    else:
        print(f"{len(sample)} records sampled; none checked yet")
    return 0


if __name__ == "__main__":
    sys.exit(main())
