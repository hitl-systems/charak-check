#!/usr/bin/env python3
"""Compare the two independent readings. A record both readers made (same page, ingredients, dose, band, age) is agreed.

data/records.jsonl       agreed records: the only ones checks may publish
data/review_queue.jsonl  records only one reader made, for a person to accept or reject
data/agree.json          agreement counts, overall and per document kind
"""
import hashlib, json, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pycharak.drugs import canonical


def squash(s) -> str:
    return re.sub(r"[\s.]+", "", (s or "").lower()).replace("kgs", "kg")


def key(r: dict) -> tuple:
    ings = frozenset(canonical(i) for i in r["ingredients"])
    return r["sha256"], r["page"], ings, squash(r["dose"]), squash(r.get("weight_band")), squash(r.get("age"))


def load(reader: str) -> dict:
    out = {}
    for line in (ROOT / "data/readings" / f"{reader}.jsonl").open():
        r = json.loads(line)
        out.setdefault(key(r), r)
    return out


def main() -> int:
    a, b = load("a"), load("b")
    pages_b = {(k[0], k[1]) for k in b}
    pages_a = {(k[0], k[1]) for k in a}
    kinds = {d["sha256"]: d["kind"] for d in json.loads((ROOT / "data/registry.json").read_text())}
    agreed, queue, stats = [], [], Counter()
    for k, r in a.items():
        if (k[0], k[1]) not in pages_b:
            continue  # reader B has not read this page (or had nothing to keep): no comparison possible
        if k in b:
            agreed.append({**r, "ingredients": sorted(k[2]), "quote_b": b[k]["quote"]})
            stats["agreed"] += 1
            stats[f"agreed:{kinds[k[0]]}"] += 1
        else:
            queue.append({**r, "only": "a"})
            stats["only_a"] += 1
    for k, r in b.items():
        if (k[0], k[1]) in pages_a and k not in a:
            queue.append({**r, "only": "b"})
            stats["only_b"] += 1
    with (ROOT / "data/records.jsonl").open("w") as f:
        for r in agreed:  # the id follows the content, so a person's check of a record survives a rerun
            rid = "r" + hashlib.sha256(json.dumps([r["sha256"], r["page"], r["quote"], r["ingredients"], r["dose"]]).encode()).hexdigest()[:10]
            f.write(json.dumps({"id": rid, **r}, ensure_ascii=False) + "\n")
    with (ROOT / "data/review_queue.jsonl").open("w") as f:
        for r in queue:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    total = stats["agreed"] + stats["only_a"] + stats["only_b"]
    stats["agreement"] = round(stats["agreed"] / total, 3) if total else 0
    (ROOT / "data/agree.json").write_text(json.dumps(dict(sorted(stats.items())), indent=1) + "\n")
    print(dict(stats))
    return 0


if __name__ == "__main__":
    sys.exit(main())
