#!/usr/bin/env python3
"""Read the national lists into data/lists/*.json. Every entry keeps the exact words it was read from, and its page.

nlem.json    NLEM 2022 medicines with their level of care (P, S, T)
banned.json  banned drugs and combinations, with the notice that banned each
phc.json     the facility-wise essential drug list: which drugs each level stocks
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pycharak.drugs import canonical, ingredients
from pycharak.text import locate

OUT = ROOT / "data/lists"


def pages(name_part: str):
    doc = next(d for d in json.loads((ROOT / "data/registry.json").read_text())
               if any(name_part in u for u in d["urls"]) or name_part in d["path"])
    return doc, json.loads((ROOT / f"data/text/{doc['sha256']}.json").read_text())["pages"]


def entry(doc, page, quote, **fields):
    assert locate(page["text"], quote), quote
    return {**fields, "sha256": doc["sha256"], "page": page["n"], "quote": quote}


NLEM_ROW = re.compile(r"(?<![\d.])(\d{1,2}\.\d{1,2}(?:\.\d{1,2})?) ([A-Z][^|]{1,80}?)\*{0,2} ((?:[PST], ?){0,2}[PST])(?= )")


def nlem():
    doc, ps = pages("nlem2022")
    out = []
    for p in ps:
        for m in NLEM_ROW.finditer(p["text"]):
            name = m[2].strip()
            if len(name.split()) > 8:
                continue
            out.append(entry(doc, p, m[0], number=m[1], name=name, drug=canonical(name),
                             levels=sorted(set(re.findall("[PST]", m[3])))))
    return out


GAZETTE = re.compile(r"(?:hereby prohibits|prohibiting) the manufacture for sale, sale (?:or|and) distribution(?: for human use)? of "
                     r"(?:drug |the )?fixed dose combination of ([^;\[]{3,200}?)(?: for human use)?,? with immediate effect"
                     r"|fixed dose combination of ([^;\[]{3,200}?) for human use, with immediate effect")
LIST_156 = re.compile(r"(?<!\d)(\d{1,3})\. ([^.]{3,250}?) (S\.O\. ?\d{3,4} ?\(E\)) Dated (\d\d\.\d\d\.\d{4})")
OLD_LIST = re.compile(r"(?<!\d)(\d{1,3})\. ((?:(?!\d{1,3}\. ).){3,300}?) ((?:GSR|G\.S\.R\.|S\.O\.) ?NO\.? ?\d{2,4} ?\(E\) ?Dated ?[\d. ]{8,12})")


def banned():
    out = []
    for name_part, notice in (("banned_16fdc", "Gazette, June 2026"), ("banned_14fdc", "Gazette, 2 June 2023")):
        doc, ps = pages(name_part)
        for p in ps:
            for m in GAZETTE.finditer(p["text"]):
                written = m[1] or m[2]
                name = re.sub(r"\s+(dispersible tablets?|tablets?|syrup|suspension|injection|oral liquid)$", "", written, flags=re.I)
                out.append(entry(doc, p, m[0], name=written, ingredients=sorted(ingredients(name)), notice=notice,
                                 kind="combination"))
    doc, ps = pages("156%20FDCs")
    for p in ps:
        for m in LIST_156.finditer(p["text"]):
            out.append(entry(doc, p, m[0], name=m[2], ingredients=sorted(ingredients(m[2])),
                             notice=f"{m[3]} dated {m[4]}", kind="combination"))
    doc, ps = pages("Updated%20Banned")
    for p in ps:
        for m in OLD_LIST.finditer(p["text"]):
            name = m[2].strip()
            # "Fixed dose combination of X with Y" and "except" clauses describe classes; a person must match those
            is_class = bool(re.search(r"fixed dose combination|combinations? of|except|any other|with", name, re.I))
            out.append(entry(doc, p, m[0], name=name, ingredients=[] if is_class else sorted(ingredients(name)),
                             notice=m[3], kind="class" if is_class else ("combination" if "+" in name else "single")))
    return out


FACILITY = {"Sub Centre": "SHC", "Primary Health Centre": "PHC", "Community Health Centre": "CHC"}
PHC_ROW = re.compile(r"(?<!\d)(\d{1,3})\. ([A-Z][A-Za-z0-9 ,()\-/+']{2,60}?) ((?:[PST], ?){0,2}[PST])(?= )")


def phc():
    doc, ps = pages("aam_facility_wise_eml")
    out, level = [], None
    for p in ps:
        head = next((v for k, v in FACILITY.items() if k in p["text"][:120]), None)
        level = head or level
        for m in PHC_ROW.finditer(p["text"]):
            out.append(entry(doc, p, m[0], name=m[2].strip(), drug=canonical(m[2]), facility=level))
    return out


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("nlem", nlem), ("banned", banned), ("phc", phc)):
        rows = fn()
        (OUT / f"{name}.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
        kinds = {}
        for r in rows:
            k = r.get("kind") or r.get("facility") or "medicine"
            kinds[k] = kinds.get(k, 0) + 1
        print(f"{name}: {len(rows)} entries {kinds}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
