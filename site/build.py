#!/usr/bin/env python3
"""Build site/dist/index.html: one static page with the findings, a drug lookup and a dosing-table checker.

Everything is in the page (no server). The data is the agreed records and the listed findings, quotes only.
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from pycharak.text import normalize
from report import load

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Charak Check: Indian clinical guidance, checked</title>
<style>
body{font:17px/1.6 system-ui,sans-serif;max-width:960px;margin:0 auto;padding:2.5rem 1.2rem 4rem;color:#1d1d1f}
h1{font-size:2.4rem;line-height:1.15;margin:0 0 .6rem} h2{font-size:1.6rem;margin:3.5rem 0 .4rem}
.lede{font-size:1.15rem;color:#333;max-width:44rem} .muted{color:#666;font-size:.9rem}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:1px;background:#ddd;border:1px solid #ddd;margin:2rem 0}
.stats div{background:#fff;padding:1rem} .stats b{display:block;font-size:1.8rem;line-height:1.2}
.f{border-top:1px solid #ddd;padding:1.6rem 0;display:grid;grid-template-columns:1fr 1fr;gap:1.5rem}
.f h3{grid-column:1/-1;margin:0;font-size:1.2rem} .f .doc{grid-column:1/-1;margin:-1rem 0 0;color:#666;font-size:.9rem}
blockquote{margin:0 0 .8rem;padding:.3rem .9rem;border-left:3px solid #b0b0b0;font-family:Georgia,serif;font-size:1.05rem}
pre{margin:0;background:#f5f5f3;padding:.8rem;font-size:.78rem;line-height:1.5;overflow-x:auto;white-space:pre-wrap;word-break:break-all}
.label{font-size:.75rem;text-transform:uppercase;letter-spacing:.06em;color:#666;margin-bottom:.3rem}
ol li,ul li{margin:.35rem 0} input,textarea{width:100%;font:inherit;padding:.5rem;box-sizing:border-box}
table{border-collapse:collapse;width:100%;font-size:.92rem} td,th{border-bottom:1px solid #eee;padding:.4rem;text-align:left;vertical-align:top}
.bad{color:#a40000} .ok{color:#1b6e3a} code{font-size:.85rem} mark{background:#ffe08a}
a{color:#2a6f97;text-underline-offset:2px} a:hover{color:#1d1d1f}
input,textarea,select{font:inherit;border:1px solid #c8c8c8;border-radius:6px;background:#fff;color:inherit}
input:focus,textarea:focus,select:focus{outline:2px solid #2a6f97;outline-offset:1px;border-color:#2a6f97}
select{padding:.45rem .6rem;width:100%;margin-bottom:.3rem} textarea{resize:vertical}
input[type=range]{width:100%;margin:1.2rem 0 .4rem;accent-color:#a40000;border:0}
.toy{background:#fafaf8;border:1px solid #e4e4e0;border-radius:10px;padding:1.2rem 1.4rem;margin-top:1rem}
.toy .f{border-top:0;padding:.4rem 0 0} .toy svg{display:block;margin-top:.4rem}
#verdict{margin:.8rem 0 0;font-size:1.05rem}
#bq textarea{margin-bottom:.6rem;font-size:.95rem}
#bb div{display:grid;grid-template-columns:minmax(7rem,1fr) 4.5rem auto 4.5rem auto;align-items:center;gap:.4rem;margin:.35rem 0;font-size:.95rem}
#bb input{width:100%;padding:.3rem .4rem}
#bout{margin-top:.6rem} #bout pre{margin:.7rem 0 .3rem}
.ok,.bad{display:inline-block;padding:.15rem .55rem;border-radius:5px;font-size:.95rem}
.ok{color:#1b6e3a;background:#e6f4ea} .bad{color:#a40000;background:#fbe9e9}
#out .bad,#verdict .bad{padding:0 .3rem}
#q{padding:.6rem .8rem} #t tr:hover td{background:#fafaf8} th{font-size:.85rem;color:#555;font-weight:600}
#copies .f:first-child{border-top:0}
@media(max-width:700px){.f{grid-template-columns:1fr}}
</style></head><body>
<h1>Charak Check</h1>
<p class="lede">India's official dosing guidance, read page by page and checked by a computer. Every finding below is a
statement about the text, with the exact words, the page, and a Lean proof that the words are there.</p>
<p class="muted">Sources: ICMR standard treatment workflows and guidelines, NLEM 2022, the banned drug lists, the
facility-wise essential drug list, and the TB, malaria and IMNCI programme guidelines. No doctor has reviewed these
findings, and none of them says what a dose should be.</p>
__STATS__

<h2>What we found</h2>
<p class="muted">Ordered from the clearest to the least clear. None has been checked by a person yet; a model pre-check
found each one true of the text, and the ones it found false are left out.</p>
__FINDINGS__

<h2>Drag a weight</h2>
<p>Pick one of the tables above and move the weight. A band lights up when the weight is in it. A filled dot is an end
the band includes, a hollow dot an end it leaves out.</p>
<div class="toy">
<select id="pick"></select> <span class="muted" id="src"></span>
<input type="range" id="w" min="0" step="100">
<div id="ruler"></div>
<p id="verdict"></p>
</div>

<h2>Try to break a proof</h2>
<p>These are the facts Lean proves for the table you picked. Change one letter of a quote, or move a band edge, and see
whether the proof would still go through. This is the mutation test the project runs on every proof.</p>
<div class="toy">
<div class="f"><div><div class="label">The quotes</div><div id="bq"></div></div>
<div><div class="label">The bands</div><div id="bb"></div></div></div>
<div id="bout"></div>
</div>

<h2>Copy against copy</h2>
<p>The same workflow is published as its own PDF and again inside larger PDFs. Where the copies disagree, the
quantities are marked.</p>
<div class="toy" id="copies"></div>

<h2>Smaller gaps: bands that skip the fraction between two whole kilograms</h2>
<p class="muted">Bands such as "25-34" then "35-49" leave out weights like 34.5 kg. This matters only where a weight is
not rounded to a whole kilogram before the table is used.</p>
__SMALL__

<h2>How it works</h2>
<ol>
<li><b>Fetch and pin.</b> Each of the source files is downloaded from the government site and fixed by its SHA-256.</li>
<li><b>Read twice.</b> Two different models read every dosing page on their own. A dose record is kept only if both
made it, its quote is on the page, and every number in it is in the quote.</li>
<li><b>Check.</b> Weight bands are checked in Lean: a weight two bands both claim, or a weight no band claims. Copies of
the same workflow are compared for different quantities.</li>
<li><b>Prove.</b> Each quote is a number (its bytes in base 256), and Lean's kernel checks it sits at that place in the
page. Each band fact is computed by the kernel. No step is assumed.</li>
<li><b>Try to break it.</b> Every proof is altered on purpose, by one byte, one place, or one band edge, and Lean must
reject each altered one. A separate engine in JavaScript re-checks every fact.</li>
</ol>

<h2>What this does not show</h2>
<ul>
<li>Whether a dose is right. That is for doctors; no doctor has reviewed these findings.</li>
<li>That a table was read correctly. Lean proves the words are on the page, not that they were read into the right
table. A person checks each finding before it counts as checked.</li>
<li>Scanned pages (no OCR), and pages whose fonts extract as the wrong symbols.</li>
</ul>
<p><a href="https://github.com/hitl-systems/charak-check">Code, data and every proof</a> ·
<a href="https://github.com/hitl-systems/charak-check/blob/main/docs/limits.md">Full limits</a></p>

<h2>What the guidance says about a drug</h2>
<input id="q" placeholder="Type a drug, for example amoxicillin" autocomplete="off">
<p class="muted" id="n"></p>
<table id="t"></table>

<h2>Check a dosing table</h2>
<p>Paste one weight band per line, such as <code>&lt;15 kg</code>, <code>16-34 kg</code>, <code>&gt;=75 kg</code>.
The check finds weights two bands share and weights no band covers, the same way the Lean engine does.</p>
<textarea id="bands" rows="6">25-34 kg
35-49 kg
50-64 kg
65-75 kg
>=75 kg</textarea>
<p id="out"></p>

<script src="https://cdn.jsdelivr.net/npm/minisearch@7.2.0/dist/umd/index.min.js"></script>
<script>
const RECORDS = __RECORDS__;
const SOURCES = __SOURCES__;
const TOYS = __TOYS__;
__PLAY__
</script>
</body></html>
"""


def main() -> int:
    reg = {d["sha256"]: d for d in json.loads((ROOT / "data/registry.json").read_text())}
    title = lambda d: d["title"] if d["title"] and not d["title"].startswith("Microsoft Word") else Path(d["urls"][0]).name
    findings = json.loads((ROOT / "data/findings.json").read_text())
    pre, person = load("data/precheck.json"), load("checks.json")
    listed = [f for f in findings if person.get(f["id"], {}).get("verdict") != "rejected"
              and (f["id"] in person or pre.get(f["id"], {}).get("verdict") != "false")]
    lean = (ROOT / "Charak/Gen/Findings.lean").read_text()

    def theorem(name: str) -> str:
        m = re.search(rf"(?ms)^theorem {name} :.*?decide( \+kernel)?$", lean)
        if not m:
            return ""
        # a quote theorem carries the quote as one long hex number: show its start and its length
        return re.sub(r"0x([0-9a-f]{12})[0-9a-f]+", lambda h: f"0x{h[1]}…", m[0])

    def drug(f):
        return f.get("drug") or (f.get("topic") or "").strip()

    def cite(c):
        return f'<blockquote>"{html.escape(c["quote"])}"</blockquote>'

    order = ["band_gap", "band_overlap", "copy_differs", "phc_not_stocked", "documents_differ", "banned_recommended"]
    blocks, seen = [], set()
    for f in sorted((f for f in listed if f["kind"] in order), key=lambda f: order.index(f["kind"])):
        doc = reg[f["cites"][0]["sha256"]]
        if (f["kind"], f["text"], doc["sha256"]) in seen:
            continue
        seen.add((f["kind"], f["text"], doc["sha256"]))
        pages = sorted({(reg[c["sha256"]]["sha256"], c["page"]) for c in f["cites"]})
        where = "; ".join(f'<a href="{html.escape(reg[s_]["urls"][0])}">{html.escape(title(reg[s_]))}</a>, page {n}' for s_, n in pages)
        text = f["text"]
        if f["kind"] == "copy_differs":
            text = (f'the single PDF has {", ".join(f["only_in_topic"]) or "nothing extra"}, where '
                    f'"{f["copy"]}" has {", ".join(f["only_in_copy"]) or "nothing extra"}.')
        proofs = [theorem(f"{f['id']}_band")] + [theorem(f"{f['id']}_quote{i}") for i in range(len(f["cites"]))]
        blocks.append(f'<div class="f"><h3>{html.escape(drug(f).capitalize())}: {html.escape(text)}</h3>'
                      f'<p class="doc">{where}</p>'
                      f'<div><div class="label">What the page says</div>{"".join(cite(c) for c in f["cites"])}</div>'
                      f'<div><div class="label">What Lean proves</div><pre>{html.escape(chr(10).join(p for p in proofs if p))}</pre></div></div>')
    small, rows = {}, []
    for f in listed:
        if f["kind"] == "band_gap_between_whole_kg":
            k = (f["cites"][0]["sha256"], f["cites"][0]["page"], f["w"])
            small.setdefault(k, {"f": f, "drugs": set()})["drugs"].add(drug(f))
    for (sha, n, w), v in sorted(small.items(), key=lambda x: (title(reg[x[0][0]]), x[0][2])):
        a_, b_ = v["f"]["cites"][0]["quote"], v["f"]["cites"][1]["quote"]
        rows.append(f'<tr><td>{w / 1000:g} kg</td><td>{html.escape(", ".join(sorted(v["drugs"])))}</td>'
                    f'<td>"{html.escape(a_)}" then "{html.escape(b_)}"</td>'
                    f'<td><a href="{html.escape(reg[sha]["urls"][0])}">{html.escape(title(reg[sha]))}</a>, p{n}</td></tr>')
    small_html = ("<table><tr><th>Weight left out</th><th>Drug</th><th>Bands, as written</th><th>Source</th></tr>"
                  + "".join(rows) + "</table>") if rows else "<p>None.</p>"
    recs = [json.loads(l) for l in (ROOT / "data/records.jsonl").open()]
    keep = ("sha256", "page", "ingredients", "dose", "frequency", "weight_band", "age", "condition", "quote")
    records = [{k: r.get(k) for k in keep} for r in recs]
    sources = {s: {"url": reg[s]["urls"][0], "title": title(reg[s])} for s in {r["sha256"] for r in recs}}
    toys = {"tables": [], "copies": []}
    band_kinds = ["band_gap", "band_overlap", "band_gap_between_whole_kg"]
    seen_tables = set()
    for f in sorted((f for f in listed if f["kind"] in band_kinds), key=lambda f: band_kinds.index(f["kind"])):
        c0 = f["cites"][0]
        if (f["text"], c0["sha256"]) in seen_tables:
            continue
        seen_tables.add((f["text"], c0["sha256"]))
        quotes = []
        for i, c in enumerate(f["cites"]):
            m = re.search(rf"theorem {f['id']}_quote{i} :\n\s+occurs \S+ 0x[0-9a-f]+ \d+ (\d+)", lean)
            if m:
                quotes.append({"text": normalize(c["quote"]), "after": int(m[1])})  # the bytes Lean proved
        toys["tables"].append({"drug": drug(f), "source": title(reg[c0["sha256"]]), "url": reg[c0["sha256"]]["urls"][0],
                               "page": c0["page"], "kind": f["kind"], "w": f["w"], "i": f["i"], "j": f["j"],
                               "bands": f["bands"], "rows": f["rows"], "quotes": quotes})
    for f in listed:
        if f["kind"] == "copy_differs":
            topic_sha = f["pages"][0][0]
            toys["copies"].append({"topic": f["topic"], "copy": f["copy"], "only_a": f["only_in_topic"], "only_b": f["only_in_copy"],
                                   "a": [c["quote"] for c in f["cites"] if c["sha256"] == topic_sha],
                                   "b": [c["quote"] for c in f["cites"] if c["sha256"] != topic_sha]})
    agree, mutation = load("data/agree.json"), load("data/mutation.json")
    killed = sum(m["killed"] for m in mutation.values())
    mutants = sum(m["mutants"] for m in mutation.values())
    tiles = [(len(reg), "source files, each pinned by SHA-256"),
             (len(list((ROOT / "data/readings/a").glob("*.json"))), "dosing pages read, twice"),
             (f"{agree.get('agreed', 0):,}", "dose records both readings agree on"),
             (len(blocks) + len(rows), "findings"),
             (len(re.findall(r"(?m)^theorem ", lean)), "Lean theorems, no axioms beyond Lean's own"),
             (f"{killed}/{mutants}", "deliberately broken proofs that Lean rejected")]
    stats = '<div class="stats">' + "".join(f"<div><b>{v}</b>{html.escape(t)}</div>" for v, t in tiles) + "</div>"
    # "</" inside the JSON would end the script tag early
    js = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    out = (PAGE.replace("__STATS__", stats).replace("__FINDINGS__", "\n".join(blocks) or "<p>None yet.</p>")
           .replace("__SMALL__", small_html)
           .replace("__RECORDS__", js(records)).replace("__SOURCES__", js(sources)).replace("__TOYS__", js(toys))
           .replace("__PLAY__", (ROOT / "site/play.js").read_text().replace("</", "<\\/")))
    (ROOT / "site/dist").mkdir(parents=True, exist_ok=True)
    (ROOT / "site/dist/index.html").write_text(out)
    print(f"site/dist/index.html: {len(listed)} findings, {len(records)} records, {len(out) // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
