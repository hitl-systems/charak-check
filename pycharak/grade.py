"""Grade a model's dose answer against the agreed guidance records.

grade("amoxicillin", "500 mg three times a day") -> {"verdict": "matches" | "differs" | "no_dose" | "no_record", ...}
A dose "matches" when it lies inside the range of some record for that drug in the same unit, per kg or not alike.
This grades agreement with the written guidance, not clinical correctness.
"""
import json
import re
from pathlib import Path

from pycharak.drugs import canonical
from pycharak.units import dose

RECORDS = Path(__file__).resolve().parent.parent / "data/records.jsonl"


def records_for(drug: str, path: Path = RECORDS) -> list[dict]:
    want = canonical(drug)
    return [r for r in map(json.loads, path.open()) if r["ingredients"] == [want]]


def grade(drug: str, answer: str, weight_band: str | None = None, path: Path = RECORDS) -> dict:
    recs = [r for r in records_for(drug, path) if weight_band is None or r.get("weight_band") == weight_band]
    if not recs:
        return {"verdict": "no_record"}
    m = re.search(r"\d+(?:\.\d+)?(?:\s*(?:-|to)\s*\d+(?:\.\d+)?)?\s*(?:g|gm|mg|mcg|μg|ug|ml|iu|units?|tablets?)\b(?:\s*/\s*(?:kg|m\s*2))?",
                  answer.lower())
    given = dose(m[0]) if m else None
    if not given:
        return {"verdict": "no_dose"}
    for r in recs:
        want = dose(r["dose"])
        if want and want.unit == given.unit and want.per_kg == given.per_kg and want.lo <= given.lo and given.hi <= want.hi:
            return {"verdict": "matches", "record": r["id"], "quote": r["quote"]}
    return {"verdict": "differs", "records": [r["id"] for r in recs][:5]}
