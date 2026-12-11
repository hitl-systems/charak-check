#!/usr/bin/env python3
"""Write the Lean proofs of data/findings.json into Charak/Gen/ (gitignored: it holds page text).

Pages/<doc>_p<n>.lean  one page in normal form, as a base-256 number
Findings.lean          per finding: each quote is on its page (`occurs`), and the band fact (`mem`, `unclaimed`)
Axioms.lean            `#print axioms` for every theorem, run by tools/audit.sh

Every theorem is closed by `decide +kernel` or `decide`: the kernel computes it; nothing is assumed.
"""
import json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pycharak.text import lean_nat, locate, normalize

GEN = ROOT / "Charak/Gen"


def page_name(sha: str, n: int) -> str:
    return f"p_{sha[:12]}_{n}"


def band_lean(b: dict) -> str:
    opt = lambda v: "none" if v is None else f"some {v}"
    return f"⟨{opt(b['lo'])}, {str(b['loClosed']).lower()}, {opt(b['hi'])}, {str(b['hiClosed']).lower()}⟩"


def main() -> int:
    findings = json.loads((ROOT / "data/findings.json").read_text())
    shutil.rmtree(GEN, ignore_errors=True)
    (GEN / "Pages").mkdir(parents=True)
    texts, pages, body, names, missing = {}, set(), [], [], 0
    for f in findings:
        for c, cite in enumerate(f["cites"]):
            if "quote" not in cite:
                continue
            sha, n = cite["sha256"], cite["page"]
            if sha not in texts:
                texts[sha] = {p["n"]: p["text"] for p in json.loads((ROOT / f"data/text/{sha}.json").read_text())["pages"]}
            quote = normalize(cite["quote"])
            at = locate(texts[sha][n], quote)
            if not at:
                missing += 1
                print(f"{f['id']}: quote not on {sha[:12]} p{n}: {quote[:60]}")
                continue
            if (sha, n) not in pages:
                pages.add((sha, n))
                (GEN / "Pages" / f"{page_name(sha, n)}.lean").write_text(
                    f"namespace Charak.Pages\ndef {page_name(sha, n)} : Nat := {lean_nat(texts[sha][n])}\nend Charak.Pages\n")
            name = f"{f['id']}_quote{c}"
            names.append(name)
            body.append(f"/-- {quote.replace('-/', '- /')} -/\ntheorem {name} :\n    occurs Pages.{page_name(sha, n)} {lean_nat(quote)} {at[0]} {at[1]} := by\n  decide +kernel\n")
        if f["kind"].startswith("band_"):
            t = f"[{', '.join(band_lean(b) for b in f['bands'])}]"
            name = f"{f['id']}_band"
            names.append(name)
            if f["kind"] == "band_overlap":
                body.append(f"/-- {f['text']} -/\ntheorem {name} :\n    let t : List Band := {t}\n"
                            f"    t[{f['i']}]!.mem {f['w']} = true ∧ t[{f['j']}]!.mem {f['w']} = true := by\n  decide\n")
            else:
                body.append(f"/-- {f['text']} -/\ntheorem {name} :\n    unclaimed ({t} : List Band) {f['w']} = true := by\n  decide\n")
    imports = "".join(f"import Charak.Gen.Pages.{page_name(s, n)}\n" for s, n in sorted(pages))
    (GEN / "Findings.lean").write_text(f"{imports}import Charak.Kernel.Text\nimport Charak.Band\n\nnamespace Charak\n\n"
                                       + "\n".join(body) + "\nend Charak\n")
    (GEN / "Axioms.lean").write_text("import Charak.Gen.Findings\n" + "".join(f"#print axioms Charak.{n}\n" for n in names))
    print(f"{len(names)} theorems over {len(pages)} pages; {missing} quotes not found")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
