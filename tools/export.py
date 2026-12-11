#!/usr/bin/env python3
"""Write dist/dataset/: the agreed records and the listed findings as JSON Lines, with a dataset card.

Nothing is uploaded here. Uploading is a separate, deliberate step.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pycharak.quote import check_publishable
sys.path.insert(0, str(ROOT / "tools"))
from report import load

CARD = """---
license: apache-2.0
language: [en]
tags: [medical, india, clinical-guidelines, dosing, lean4]
---
# Charak Check: dose records from Indian clinical guidance

Dose records read from ICMR standard treatment workflows, ICMR guidelines and national programme guidelines, with the
findings that checks on them produced. Built by https://github.com/hitl-systems/charak-check.

- `records.jsonl` ({records} rows): a drug, dose, band and condition, with the exact quote (at most 40 words), the
  source file's SHA-256 and page. Kept only when two independent model readings agreed.
- `findings.jsonl` ({findings} rows): statements about the text, such as weight bands that leave a weight uncovered,
  each with its quotes. `checked_by` is set only when a person checked it.

These are readings of the text, not medical advice. No doctor has reviewed them. Source documents belong to their
publishers (ICMR, MoHFW, CDSCO); quotes are short extracts for review. See docs/limits.md in the repository.
"""


def main() -> int:
    out = ROOT / "dist/dataset"
    out.mkdir(parents=True, exist_ok=True)
    recs = [json.loads(l) for l in (ROOT / "data/records.jsonl").open()]
    pre, person = load("data/precheck.json"), load("checks.json")
    findings = [{**f, "checked_by": person.get(f["id"], {}).get("by")} for f in json.loads((ROOT / "data/findings.json").read_text())
                if person.get(f["id"], {}).get("verdict") != "rejected"
                and (f["id"] in person or pre.get(f["id"], {}).get("verdict") != "false")]
    for name, rows in (("records", recs), ("findings", findings)):
        with (out / f"{name}.jsonl").open("w") as f:
            for r in rows:
                for q in [r.get("quote")] + [c["quote"] for c in r.get("cites", [])]:
                    if q:
                        check_publishable(q)
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (out / "README.md").write_text(CARD.format(records=len(recs), findings=len(findings)))
    print(f"dist/dataset: {len(recs)} records, {len(findings)} findings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
