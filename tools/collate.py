#!/usr/bin/env python3
"""Compare each single-topic STW with the same workflow inside the specialty "All" PDFs and the volumes.

Two official copies of one workflow should state the same quantities. Flowchart boxes come out of a PDF in varying
order, so pages are compared as multisets of quantities (a number or range with its unit), not word by word.
Writes data/collation.json: for each topic page and each copy page that matches it, the quantities only one states.
"""
import json, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MATCH = 0.6  # share of the topic page's words that must be on a copy page for it to count as the same workflow
TOKEN = re.compile(r"\w+(?:[.,/-]\w+)*|[<>=≥≤%]+")
NUMBER = r"\d+(?:\.\d+)?"
UNIT = (r"mg/kg/day|mg/kg/dose|mg/kg|mcg/kg/min|mcg/kg|μg/kg|units?/kg|u/kg|iu/kg|ml/kg/hr|ml/kg/hour|ml/kg|g/kg|"
        r"mg/m2|mg/dl|mmol/l|meq/l|mg|mcg|μg|g|ml|iu|units?|tablets?|tabs?|kgs?|hours?|hrly|hourly|days?|weeks?|"
        r"months?|years?|yrs?|mmhg|/min|%")
QUANTITY = re.compile(rf"([<>]=?\s*)?{NUMBER}(?:\s*(?:-|to)\s*{NUMBER})?\s*(?:{UNIT})(?![a-z])")


def words(text: str) -> list[str]:
    return TOKEN.findall(text.lower())


def quantities(text: str) -> Counter:
    text = re.sub(r"\s*/\s*", "/", text.lower())  # PDFs break "mg/ kg" across lines
    return Counter(re.sub(r"\s+", "", m.group(0)) for m in QUANTITY.finditer(text))


# Some PDFs (Volume IV most of all) use a font whose symbols extract as Arabic-block letters, so ">" may come out as
# "ڽ". Their meaning can only be guessed, so such pages are not compared; the count is reported as a limit.
BROKEN_FONT = re.compile(r"[\u0590-\u06ff\u0250-\u02af]")


def main() -> int:
    docs = json.loads((ROOT / "data/registry.json").read_text())
    text = {d["sha256"]: json.loads((ROOT / f"data/text/{d['sha256']}.json").read_text())["pages"] for d in docs}
    copies = [d for d in docs if d["kind"] in ("stw_specialty_all", "stw_volume")]
    out, skipped = [], 0
    for topic in (d for d in docs if d["kind"] == "stw_topic"):
        for tp in text[topic["sha256"]]:
            tw = words(tp["text"])
            if len(tw) < 40:
                continue
            tset = set(tw)
            for copy in copies:
                if copy["kind"] == "stw_specialty_all" and copy["specialty"] != topic["specialty"]:
                    continue
                if copy["kind"] == "stw_volume" and copy["volume"] != topic["volume"]:
                    continue
                best = max(text[copy["sha256"]], key=lambda p: len(tset & set(words(p["text"]))) / len(tset))
                cw = words(best["text"])
                if len(tset & set(cw)) / len(tset) < MATCH:
                    continue
                if BROKEN_FONT.search(tp["text"]) or BROKEN_FONT.search(best["text"]):
                    skipped += 1
                    continue
                tq, cq = quantities(tp["text"]), quantities(best["text"])
                only_topic, only_copy = sorted((tq - cq).elements()), sorted((cq - tq).elements())
                out.append({"topic_sha256": topic["sha256"], "topic_title": topic["title"], "topic_page": tp["n"],
                            "copy_sha256": copy["sha256"], "copy_title": copy["title"], "copy_current": copy["current"],
                            "copy_page": best["n"], "only_in_topic": only_topic, "only_in_copy": only_copy})
    (ROOT / "data/collation.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    differing = [c for c in out if c["only_in_topic"] or c["only_in_copy"]]
    print(f"{len(out)} topic/copy page pairs compared; {len(differing)} state different quantities; "
          f"{skipped} pairs not compared because a page has broken font symbols")
    return 0


if __name__ == "__main__":
    sys.exit(main())
