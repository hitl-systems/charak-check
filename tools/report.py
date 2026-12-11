#!/usr/bin/env python3
"""Write docs/findings.md from data/findings.json.

A finding is listed as checked only when a person has recorded it in checks.json ({id: {"verdict", "by", "note"}}).
The model pre-check orders the rest and is always labelled as a model's. Findings a person rejected are counted, not shown.
"""
import json, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pycharak.quote import check_publishable

KIND = {
    "band_overlap": "Weight bands that overlap",
    "band_gap": "Weights that no band covers",
    "band_gap_between_whole_kg": "Gaps between whole-kilogram bands",
    "banned_recommended": "Doses given for banned drugs or combinations",
    "phc_not_stocked": "Drugs given at a facility level that does not stock them",
    "copy_differs": "Copies of one workflow that state different quantities",
}


def load(name: str) -> dict:
    p = ROOT / name
    return json.loads(p.read_text()) if p.exists() else {}


def source(reg: dict, sha: str, page: int) -> str:
    d = reg[sha]
    title = d["title"] if d["title"] and not d["title"].startswith("Microsoft Word") else Path(d["urls"][0]).name
    return f"[{title}]({d['urls'][0]}), page {page}"


def entry(f: dict, reg: dict, pre: dict, person: dict) -> str:
    lines = [f"### {f['text']}", ""]
    for c in f["cites"]:
        check_publishable(c["quote"])
        lines.append(f"- \"{c['quote']}\" ({source(reg, c['sha256'], c['page'])})")
    proofs = f"`Charak.{f['id']}_quote*`" + (f", `Charak.{f['id']}_band`" if f["kind"].startswith("band_") else "")
    lines += ["", f"Lean: {proofs}. Id `{f['id']}`."]
    if f["id"] in person:
        p = person[f["id"]]
        lines.append(f"Checked by {p['by']}: {p['verdict']}." + (f" {p['note']}" if p.get("note") else ""))
    elif f["id"] in pre:
        lines.append(f"Not yet checked by a person. Model pre-check ({pre[f['id']]['model']}): "
                     f"{pre[f['id']]['verdict']}. {pre[f['id']]['reason']}")
    return "\n".join(lines) + "\n"


def main() -> int:
    findings = json.loads((ROOT / "data/findings.json").read_text())
    reg = {d["sha256"]: d for d in json.loads((ROOT / "data/registry.json").read_text())}
    pre, person = load("data/precheck.json"), load("checks.json")
    agree, mutation = load("data/agree.json"), load("data/mutation.json")
    shown = [f for f in findings if person.get(f["id"], {}).get("verdict") != "rejected"
             and (f["id"] in person or pre.get(f["id"], {}).get("verdict") != "false")]
    hidden = Counter("rejected by a person" if f["id"] in person else "model pre-check: false"
                     for f in findings if f not in shown)
    checked = sum(f["id"] in person for f in shown)
    out = ["# Findings", "",
           f"{len(findings)} findings from {agree.get('agreed', 0)} dose records that two independent model readings agreed on. "
           f"{len(shown)} are listed below; {checked} of them have been checked by a person. "
           f"Not listed: {', '.join(f'{n} {k}' for k, n in hidden.items()) or 'none'}.", "",
           "Each finding is a statement about the text of the documents, not about medicine. No doctor has reviewed "
           "these findings, and none of them says what a dose should be.", "",
           "Lean proves that every quote below is on the cited page and that the weight arithmetic holds. It does not "
           "prove that the text was read into the right table: that is what the person check is for. "
           f"Mutation test: {sum(m['killed'] for m in mutation.values())} of {sum(m['mutants'] for m in mutation.values())} "
           "altered proofs were rejected.", ""]
    for kind, title in KIND.items():
        group = [f for f in shown if f["kind"] == kind]
        if group:
            out += [f"## {title} ({len(group)})", ""] + [entry(f, reg, pre, person) for f in group]
    (ROOT / "docs/findings.md").write_text("\n".join(out))
    print(f"docs/findings.md: {len(shown)} listed, {checked} person-checked, hidden {dict(hidden)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
