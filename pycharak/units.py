"""Turn written doses and bands into whole numbers in one base unit, so Lean can compare them without fractions.

Doses become nanograms (or a count of tablets/vials), weights grams, ages days. An interval end is closed or open as
the words say; where the words do not say, the end is "unclear" and that is reported, not guessed.
"""
import re
from dataclasses import dataclass

NUM = r"(\d+(?:\.\d+)?)"
MASS_NG = {"g": 10**9, "gm": 10**9, "gram": 10**9, "grams": 10**9, "mg": 10**6, "mcg": 1000, "μg": 1000, "ug": 1000}
AGE_DAYS = {"day": 1, "days": 1, "week": 7, "weeks": 7, "wk": 7, "wks": 7, "month": 30, "months": 30, "mo": 30,
            "year": 365, "years": 365, "yr": 365, "yrs": 365}


def whole(x: str, scale: int) -> int:
    v = round(float(x) * scale)
    if abs(v - float(x) * scale) > 1e-6:
        raise ValueError(f"{x} is not a whole number of base units")
    return v


@dataclass(frozen=True)
class Interval:
    lo: int | None  # None: no lower end written
    lo_closed: bool | None  # None: the words do not say
    hi: int | None
    hi_closed: bool | None


@dataclass(frozen=True)
class Dose:
    lo: int  # nanograms, or a count when unit is "tablet", "vial", ...
    hi: int
    unit: str  # "ng", "tablet", "ml", "iu", "unit", ...
    per_kg: bool
    per: str | None  # "day", "dose", "hour", "min", or None if not written


def interval(text: str, scale: dict[str, int], default_unit: str) -> Interval | None:
    """'25-34 kgs', '>=75 kgs', '<5 kg', '5 to <7 kg', 'upto 4 kg', 'above 70 kg', '2 months to 5 years'."""
    t = text.lower().replace("–", "-").strip()
    units = "|".join(sorted(scale, key=len, reverse=True))
    u = lambda s: re.search(rf"({units})\b", s)
    found = u(t)
    unit = found.group(1) if found else default_unit
    m = re.fullmatch(rf"(?:from )?(>=|>|<=|<)?\s*{NUM}\s*(?:{units})?s?\s*(?:-|to|–)\s*(<=|<)?\s*{NUM}\s*(?:{units})?s?", t)
    if m:
        # each number takes the unit written after it; the first borrows the second's when it has none ("1-5 years")
        last = re.search(rf"{re.escape(m.group(4))}\s*({units})", t[m.start(4):])
        hi_unit = last.group(1) if last else unit
        first = re.match(rf"{re.escape(m.group(2))}\s*({units})", t[m.start(2):])
        lo_unit = first.group(1) if first else hi_unit
        return Interval(whole(m.group(2), scale[lo_unit]), m.group(1) != ">", whole(m.group(4), scale[hi_unit]), m.group(3) != "<")
    m = re.fullmatch(rf"(>=|≥|>|above|more than|over|<=|≤|<|below|less than|under|upto|up to|till)\s*{NUM}\s*(?:{units})?s?(?: and above| or more)?", t)
    if m:
        op, v = m.group(1), whole(m.group(2), scale[unit])
        if op in (">=", "≥"):
            return Interval(v, True, None, None)
        if op in (">", "above", "more than", "over"):
            return Interval(v, False, None, None)
        if op in ("<=", "≤"):
            return Interval(None, None, v, True)
        if op in ("<", "below", "less than", "under"):
            return Interval(None, None, v, False)
        return Interval(None, None, v, None)  # "upto 4 kg": whether 4 kg is included is not said
    m = re.fullmatch(rf"{NUM}\s*(?:{units})?s?\s*(?:and above|and more|or more|\+)", t)
    if m:
        return Interval(whole(m.group(1), scale[unit]), True, None, None)
    return None


def weight_band(text: str) -> Interval | None:
    return interval(text, {"kg": 1000, "kgs": 1000, "g": 1}, "kg")


def age_band(text: str) -> Interval | None:
    return interval(text, AGE_DAYS, "years")


def dose(text: str) -> Dose | None:
    """'10 mg/kg', '10-15 mg/kg/day', '500 mg', '2 tablets', '0.5 mg/kg daily', '20 ml/kg'."""
    t = text.lower().replace("–", "-")
    m = re.match(rf"\s*{NUM}(?:\s*(?:-|to)\s*{NUM})?\s*(g|gm|mg|mcg|μg|ug|ml|iu|units?|tablets?|tabs?|vials?|caps(?:ules)?|sachets?)\b(.*)", t)
    if not m:
        return None
    lo, hi, unit, rest = m.group(1), m.group(2) or m.group(1), m.group(3), m.group(4)
    if unit in MASS_NG:
        try:
            lo_v, hi_v, u = whole(lo, MASS_NG[unit]), whole(hi, MASS_NG[unit]), "ng"
        except ValueError:
            return None
    else:
        u = re.sub(r"s$|ules$", "", {"tab": "tablet", "tabs": "tablet"}.get(unit, unit))
        if not re.fullmatch(NUM, lo) or "." in lo + hi:
            return None
        lo_v, hi_v = int(lo), int(hi)
    if re.match(r"\s*/\s*m\s*2", rest):  # per square metre of body surface: never comparable with a flat dose
        u += "/m2"
    per_kg = bool(re.match(r"\s*/\s*kg", rest))
    per = re.search(r"/\s*(day|dose|hr|hour|min)|(?<!twice )(?<!thrice )(?<!times )\b(daily|per day|a day)\b", rest)
    per_word = None if not per else ("day" if per.group(2) else {"hr": "hour"}.get(per.group(1), per.group(1)))
    return Dose(lo_v, hi_v, u, per_kg, per_word)
