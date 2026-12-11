#!/usr/bin/env python3
"""Run every check and write data/findings.json. Each finding names its records and the exact quotes behind it.

band_overlap, band_gap   from the Lean engine (lake exe charak) on tables of agreed records
banned_recommended       a recommended combination or drug whose ingredient set is on a banned list
phc_not_stocked          a dose assigned to SHC/PHC for a drug the facility list does not have at that level
copy_differs             two official copies of one workflow state different quantities (from data/collation.json)
documents_differ         two current documents give doses that do not overlap for one drug, route, band and condition
"""
import hashlib, json, re, subprocess, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pycharak.units import age_band, dose, weight_band
sys.path.insert(0, str(ROOT / "tools"))
from collate import QUANTITY

ENGINE = ROOT / ".lake/build/bin/charak"


def records() -> list[dict]:
    return [json.loads(l) for l in (ROOT / "data/records.jsonl").open()]


def tables(recs: list[dict]) -> dict[str, list[dict]]:
    """Records of one dosing table: same page, same ingredients, same condition, each with a clear weight band."""
    groups = defaultdict(list)
    for r in recs:
        band = weight_band(r.get("weight_band") or "")
        if not band or None in ((band.lo_closed if band.lo is not None else True), (band.hi_closed if band.hi is not None else True)):
            continue
        cond = re.sub(r"\W+", " ", (r.get("condition") or "").lower()).strip()
        d = dose(r["dose"] or "")
        per = "?" if not d else d.unit + ("/kg" if d.per_kg else "")  # a mg/kg table and a mg/m2 table are two tables
        k = f"{r['sha256'][:12]}_p{r['page']}_{'+'.join(r['ingredients'])}_{cond}_{per}"
        if all(x["weight_band"] != r["weight_band"] for x in groups[k]):  # one row per band
            groups[k].append({**r, "band": band})
    return {k: v for k, v in groups.items() if len(v) > 1}


def band_json(b) -> dict:
    return {"lo": b.lo, "loClosed": bool(b.lo_closed), "hi": b.hi, "hiClosed": bool(b.hi_closed)}


def run_engine(tabs: dict[str, list[dict]], path: Path) -> list[dict]:
    path.write_text(json.dumps([{"id": k, "bands": [band_json(r["band"]) for r in rows]} for k, rows in tabs.items()]))
    return json.loads(subprocess.run([str(ENGINE), str(path)], capture_output=True, text=True, check=True).stdout)


def cite(r: dict) -> dict:
    return {"record": r.get("id"), "sha256": r["sha256"], "page": r["page"], "quote": r["quote"]}


def band_findings(recs):
    tabs = tables(recs)
    out, seen = [], set()
    for f in run_engine(tabs, ROOT / "data/tables.json"):
        rows = tabs[f["table"]]
        same = (rows[0]["sha256"], rows[0]["page"], tuple(rows[0]["ingredients"]), f["kind"], f["w"])
        if same in seen:  # one table read under two condition names
            continue
        seen.add(same)
        if f["kind"] == "gap":  # the band after the gap: the one that starts nearest above w
            f["j"] = min((j for j, r in enumerate(rows) if r["band"].lo is not None and r["band"].lo >= f["w"]),
                         key=lambda j: rows[j]["band"].lo)
        involved = [rows[f["i"]], rows[f["j"]]]
        kg = f["w"] / 1000
        if f["kind"] == "overlap":
            a, b = rows[f["i"]]["band"], rows[f["j"]]["band"]
            where = (f"every weight below {min(a.hi, b.hi) / 1000:g} kg" if a.lo is None and b.lo is None and None not in (a.hi, b.hi)
                     else f"{kg:g} kg")
            text = (f"The bands \"{rows[f['i']]['weight_band']}\" and \"{rows[f['j']]['weight_band']}\" both include "
                    f"{where}, with different doses: {rows[f['i']]['dose']} and {rows[f['j']]['dose']}.")
        else:
            text = (f"A weight of {kg:g} kg is in no band of this table: it falls between \"{rows[f['i']]['weight_band']}\" "
                    f"and \"{rows[f['j']]['weight_band']}\".")
            if f["w"] % 1000:
                f["kind"] = "gap_between_whole_kg"
                text += " No whole-kilogram weight falls in this gap, so it matters only if weights are not rounded."
        out.append({"kind": f"band_{f['kind']}", "table": f["table"], "w": f["w"],
                    "bands": [band_json(r["band"]) for r in rows], "i": f["i"], "j": f["j"],
                    "rows": [{"label": r["weight_band"], "dose": r["dose"]} for r in rows],
                    "drug": " + ".join(rows[0]["ingredients"]), "text": text, "cites": [cite(r) for r in involved]})
    return out


def banned_findings(recs):
    banned = json.loads((ROOT / "data/lists/banned.json").read_text())
    by_set = defaultdict(list)
    for b in banned:
        if b["ingredients"]:
            by_set[frozenset(b["ingredients"])].append(b)
    out = []
    for r in recs:
        hits = by_set.get(frozenset(r["ingredients"]))
        if hits and len(r["ingredients"]) > 1 or (hits and hits[0]["kind"] == "single"):
            b = hits[0]
            out.append({"kind": "banned_recommended", "drug": " + ".join(r["ingredients"]),
                        "text": f"The guidance gives a dose of {' + '.join(r['ingredients'])}; this is banned under {b['notice']}.",
                        "cites": [cite(r), {"list": "banned", "sha256": b["sha256"], "page": b["page"], "quote": b["quote"]}]})
    return out


def phc_findings(recs):
    stock = json.loads((ROOT / "data/lists/phc.json").read_text())
    have = defaultdict(set)
    for s in stock:
        have[s["facility"]].add(s["drug"])
    reach = {"SHC": {"SHC"}, "PHC": {"SHC", "PHC"}}  # a PHC also has what a sub centre has
    facility_text = " ".join(p["text"].lower() for p in json.loads(
        (ROOT / f"data/text/{stock[0]['sha256']}.json").read_text())["pages"])
    out = []
    for r in recs:
        level = r.get("care_level")
        if level not in reach:
            continue
        stocked = set().union(*(have[f] for f in reach[level]))
        for ing in r["ingredients"]:
            if ing not in stocked and ing not in facility_text:  # absent from the parsed rows and from the raw text
                out.append({"kind": "phc_not_stocked", "drug": ing,
                            "text": f"The guidance gives {ing} at {level} level; the facility-wise essential drug list does not have it at that level.",
                            "cites": [cite(r)]})
    return out


def context(sha: str, n: int, quantity: str, texts: dict, other: tuple[str, int]) -> dict | None:
    """The words around a quantity on a page, short enough to publish, as a cite Lean can check.

    The quantity is quoted where it differs from the other copy: an occurrence whose word before it is followed by the
    same quantity in the other copy (such as "Doxycycline 100 mg" in both) is shared, so the next one is taken.
    """
    for s_ in (sha, other[0]):
        if s_ not in texts:
            texts[s_] = {p["n"]: p["text"] for p in json.loads((ROOT / f"data/text/{s_}.json").read_text())["pages"]}
    page, compact = texts[sha][n], re.sub(r"\s+", "", texts[other[0]][other[1]].lower())
    found = []
    for m in QUANTITY.finditer(page):
        if re.sub(r"\s+", "", re.sub(r"\s*/\s*", "/", m[0].lower())) == quantity:
            starts = [x.end() for x in re.finditer(" ", page[: m.start()])]
            ends = [m.end() + x.start() for x in re.finditer(" ", page[m.end():])]
            a = starts[-8] if len(starts) >= 8 else 0  # eight words before, four after: one unbroken slice of the page
            b = ends[4] if len(ends) > 4 else len(page)
            before = re.findall(r"[a-z]+", page[: m.start()].lower())[-1:]
            found.append(({"sha256": sha, "page": n, "quote": page[a:b]}, bool(before) and before[0] + quantity in compact))
    return next((q for q, shared in found if not shared), found[0][0] if found else None)


def words(s) -> set[str]:
    return set(re.findall(r"[a-z]{3,}", (s or "").lower()))


def documents_findings(recs):
    current = {d["sha256"] for d in json.loads((ROOT / "data/registry.json").read_text()) if d.get("current", True)}
    groups = defaultdict(list)
    for r in recs:
        d = dose(r["dose"] or "")
        band = weight_band(r.get("weight_band") or "") or age_band(r.get("age") or "")
        if d and r["sha256"] in current and len(r["ingredients"]) == 1:
            groups[(r["ingredients"][0], (r.get("route") or "").lower(), band, d.unit, d.per_kg, d.per)].append((r, d))
    out, seen = [], set()
    for (drug, route, band, *_), rows in groups.items():
        for i, (a, da) in enumerate(rows):
            for b, db in rows[i + 1:]:
                ca, cb = words(a.get("condition")), words(b.get("condition"))
                similar = ca and cb and len(ca & cb) / len(ca | cb) >= 0.5
                if a["sha256"] == b["sha256"] or not similar or not (da.hi < db.lo or db.hi < da.lo):
                    continue
                pair = tuple(sorted((a["id"], b["id"])))
                if pair in seen:
                    continue
                seen.add(pair)
                out.append({"kind": "documents_differ", "drug": drug,
                            "text": f"Two documents give different doses of {drug} ({route or 'route not stated'}) for "
                                    f"\"{a.get('condition')}\" and \"{b.get('condition')}\"" +
                                    (f", {a.get('weight_band') or a.get('age')}" if band else "") +
                                    f": {a['dose']} and {b['dose']}.",
                            "cites": [cite(a), cite(b)]})
    return out


def copy_findings():
    out, texts, seen = [], {}, set()
    for c in json.loads((ROOT / "data/collation.json").read_text()):
        same = (c["topic_sha256"], c["topic_page"], c["copy_sha256"])
        if c["copy_current"] and (c["only_in_topic"] or c["only_in_copy"]) and same not in seen:
            seen.add(same)
            topic, copy = (c["topic_sha256"], c["topic_page"]), (c["copy_sha256"], c["copy_page"])
            quotes = [context(*topic, q, texts, copy) for q in c["only_in_topic"]] + \
                     [context(*copy, q, texts, topic) for q in c["only_in_copy"]]
            out.append({"kind": "copy_differs", "drug": None, "topic": c["topic_title"], "copy": c["copy_title"],
                        "only_in_topic": c["only_in_topic"], "only_in_copy": c["only_in_copy"],
                        "text": f"\"{c['topic_title']}\" as a single PDF and inside \"{c['copy_title']}\" (p{c['copy_page']}) state different quantities.",
                        "pages": [[c["topic_sha256"], c["topic_page"]], [c["copy_sha256"], c["copy_page"]]],
                        "cites": [q for q in quotes if q]})
    return out


def main() -> int:
    recs = records()
    findings = band_findings(recs) + banned_findings(recs) + phc_findings(recs) + documents_findings(recs) + copy_findings()
    for f in findings:  # the same finding keeps its id across runs, so a person's check stays attached to it
        f["id"] = "f" + hashlib.sha256(json.dumps([f["kind"], f["text"], f["cites"]], sort_keys=True).encode()).hexdigest()[:10]
    (ROOT / "data/findings.json").write_text(json.dumps(findings, indent=1, ensure_ascii=False) + "\n")
    counts = defaultdict(int)
    for f in findings:
        counts[f["kind"]] += 1
    print(f"{len(recs)} agreed records -> {len(findings)} findings {dict(counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
