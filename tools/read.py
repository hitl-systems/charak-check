#!/usr/bin/env python3
"""Ask a model to read every dose on every page that mentions one; keep only readings whose quote is on the page.

    python3 tools/read.py a      # reader A (sonnet)
    python3 tools/read.py b      # reader B (haiku), an independent second reading

Raw answers go to data/readings/<reader>/<sha>_p<n>.json (resumable); kept records to data/readings/<reader>.jsonl.
A reading is not trusted: a record is kept only if its quote is on the page and every number in its dose,
maximum and weight band is inside its quote.
"""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pycharak.quote import MAX_QUOTE_WORDS
from pycharak.text import locate, normalize

READERS = {"a": "sonnet", "b": "haiku"}
KINDS = {"stw_topic", "programme", "icmr_guideline"}
DOSE = re.compile(r"\d\s*(mg|mcg|μg|g/|ml|mL|IU|units|tab|caps)|mg/kg|kg", re.I)
PROMPT = ROOT / "prompts/read_dose.md"
NUM = re.compile(r"\d+(?:\.\d+)?")
WORKERS = 6


def pages():
    for doc in json.loads((ROOT / "data/registry.json").read_text()):
        if doc["kind"] in KINDS:
            for p in json.loads((ROOT / f"data/text/{doc['sha256']}.json").read_text())["pages"]:
                if p["words"] >= 20 and DOSE.search(p["text"]):
                    yield doc, p


def ask(model: str, text: str) -> str:
    r = subprocess.run(
        ["claude", "-p", "--model", model, "--tools", "", "--strict-mcp-config", "--no-session-persistence",
         "--output-format", "text", "--system-prompt-file", str(PROMPT)],
        input=f"PAGE:\n{text}", capture_output=True, text=True, timeout=600, cwd="/tmp")
    if r.returncode:
        raise RuntimeError(r.stderr[-500:])
    return r.stdout


def parse(raw: str) -> list:
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?|```$", "", raw).strip()
    return json.loads(raw[raw.find("["): raw.rfind("]") + 1])


def keep(rec: dict, page: str) -> str | None:
    """Why a record is rejected, or None if it is kept."""
    q = normalize(rec.get("quote") or "")
    if not q or not locate(page, q):
        return "quote not on page"
    if len(q.split()) > MAX_QUOTE_WORDS:
        return "quote too long"
    nums = set(NUM.findall(q))
    for key in ("dose", "max_dose", "weight_band"):
        missing = set(NUM.findall(rec.get(key) or "")) - nums
        if missing:
            return f"{key} numbers {sorted(missing)} not in quote"
    if not rec.get("ingredients"):
        return "no ingredients"
    return None


def main() -> int:
    reader = sys.argv[1]
    model, out = READERS[reader], ROOT / "data/readings" / reader
    out.mkdir(parents=True, exist_ok=True)
    prompt_hash = sha256(PROMPT.read_bytes()).hexdigest()[:12]
    todo = [(d, p) for d, p in pages() if not (out / f"{d['sha256']}_p{p['n']}.json").exists()]
    print(f"reader {reader} ({model}): {len(todo)} pages to read", flush=True)

    def one(job):
        doc, p = job
        try:
            raw = ask(model, p["text"])
        except Exception as e:
            return f"FAILED {doc['path']} p{p['n']}: {e}"
        (out / f"{doc['sha256']}_p{p['n']}.json").write_text(json.dumps(
            {"sha256": doc["sha256"], "page": p["n"], "model": model, "prompt": prompt_hash, "raw": raw}, ensure_ascii=False))
        return None

    with ThreadPoolExecutor(WORKERS) as pool:
        for i, err in enumerate(pool.map(one, todo), 1):
            if err:
                print(err, flush=True)
            if i % 25 == 0:
                print(f"{i}/{len(todo)}", flush=True)

    texts = {}
    kept = rejected = unparsed = 0
    reasons = {}
    with (ROOT / "data/readings" / f"{reader}.jsonl").open("w") as f:
        for path in sorted(out.glob("*.json")):
            r = json.loads(path.read_text())
            if r["sha256"] not in texts:
                texts[r["sha256"]] = {p["n"]: p["text"] for p in json.loads((ROOT / f"data/text/{r['sha256']}.json").read_text())["pages"]}
            try:
                recs = parse(r["raw"])
            except Exception:
                unparsed += 1
                continue
            for i, rec in enumerate(recs):
                if not isinstance(rec, dict):
                    continue
                why = keep(rec, texts[r["sha256"]][r["page"]])
                if why:
                    rejected += 1
                    reasons[why.split(" [")[0]] = reasons.get(why.split(" [")[0], 0) + 1
                    continue
                kept += 1
                rec.update(sha256=r["sha256"], page=r["page"], n=i, reader=reader, model=r["model"], prompt=r["prompt"],
                           quote=normalize(rec["quote"]))
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"kept {kept}, rejected {rejected} {reasons}, unparsable pages {unparsed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
