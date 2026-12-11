#!/usr/bin/env python3
"""Build site/dist/index.html: one static page with the findings, a drug lookup and a dosing-table checker.

Everything is in the page (no server). The data is the agreed records and the listed findings, quotes only.
"""
import html, json, re, sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from pycharak.text import normalize
from report import load

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Charak Check: Indian clinical guidance, checked</title>
<meta name="description" content="India's official dosing tables, read page by page and compared by computer, with the exact quote and page for every finding.">
<meta property="og:title" content="Charak Check: Indian clinical guidance, checked">
<meta property="og:description" content="Copies of one ICMR workflow give minocycline 100 mg and 200 mg. Each finding quotes the page it came from.">
<style>
:root{--ink:#16181d;--muted:#5f626b;--line:#e4e0d6;--paper:#fbfaf6;--card:#fff;--soft:#f3f1ea;--accent:#0e6b66;--red:#b3261e;
--serif:Charter,"Bitstream Charter","Iowan Old Style","Palatino Linotype",Georgia,serif;--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
*{box-sizing:border-box} html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.62 system-ui,-apple-system,"Segoe UI",sans-serif;-webkit-font-smoothing:antialiased}
.wrap{max-width:1000px;margin:0 auto;padding:0 1.25rem}
a{color:var(--accent);text-underline-offset:3px;text-decoration-thickness:1px} a:hover{color:var(--ink)}
.bar{position:sticky;top:0;z-index:10;background:rgba(251,250,246,.9);backdrop-filter:saturate(1.4) blur(10px);border-bottom:1px solid var(--line)}
.bar .wrap{display:flex;align-items:center;gap:1.5rem;height:58px;overflow-x:auto;white-space:nowrap;scrollbar-width:none}
.bar .brand{font:700 1.2rem var(--serif);color:var(--ink);text-decoration:none;margin-right:auto;display:flex;align-items:center;gap:.5rem}
.brand i{width:12px;height:12px;border-radius:3px;background:var(--accent);box-shadow:5px 5px 0 var(--red)}
.bar a:not(.brand){color:var(--muted);text-decoration:none;font-size:.9rem} .bar a:not(.brand):hover{color:var(--ink)}
.bar .gh{border:1px solid var(--line);border-radius:999px;padding:.32rem .85rem;background:var(--card);color:var(--ink)!important}
h1,h2,h3{font-family:var(--serif);font-weight:700;letter-spacing:-.012em;text-wrap:balance}
h1{font-size:clamp(2.1rem,4.8vw,3.2rem);line-height:1.08;margin:2.6rem 0 .9rem;max-width:20ch}
h2{font-size:clamp(1.55rem,3.2vw,2.1rem);line-height:1.18;margin:0 0 .7rem;max-width:36ch}
h3{font-size:1.2rem;line-height:1.35;margin:0}
section{padding-top:4.5rem;scroll-margin-top:40px}
.kicker{font:700 .72rem/1 system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--red);margin:0 0 .9rem;display:flex;align-items:center;gap:.6rem}
.kicker::after{content:"";flex:1;height:1px;background:var(--line)}
.lede{font:1.22rem/1.55 var(--serif);color:#2b2d33;max-width:40rem;margin:0 0 .8rem}
p{max-width:44rem} .muted{color:var(--muted);font-size:.9rem}
.note{display:inline-flex;gap:.5rem;align-items:baseline;font-size:.88rem;color:var(--muted);border:1px solid var(--line);background:var(--card);border-radius:999px;padding:.3rem .85rem}
.note::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--red);flex:none;transform:translateY(-1px)}
.toy{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:1.3rem 1.5rem;margin-top:1.4rem;box-shadow:0 1px 0 rgba(0,0,0,.02),0 12px 32px -18px rgba(30,30,20,.18)}
.hero .toy{margin-top:2.2rem}
.toyhead{display:flex;flex-wrap:wrap;gap:.4rem 1rem;align-items:baseline;justify-content:space-between;margin-bottom:.2rem}
.toyhead b{font:700 1rem var(--serif)}
.f{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:1.4rem 1.5rem;margin:1rem 0;display:grid;grid-template-columns:1fr 1fr;gap:1.1rem 1.8rem}
.f h3{grid-column:1/-1} .f .doc{grid-column:1/-1;margin:-.6rem 0 0;color:var(--muted);font-size:.88rem}
.f p{margin:0 0 .6rem;font-size:.95rem}
.toy .f{border:0;padding:0;margin:0;box-shadow:none;background:none}
.label{font:700 .68rem/1 system-ui,sans-serif;text-transform:uppercase;letter-spacing:.12em;color:var(--muted);margin-bottom:.6rem}
blockquote{margin:0 0 .7rem;padding:.15rem 0 .15rem .95rem;border-left:3px solid var(--accent);font:1.04rem/1.5 var(--serif);color:#2b2d33}
pre{margin:0;background:var(--soft);border-radius:8px;padding:.8rem .9rem;font:.76rem/1.55 var(--mono);overflow-x:auto;white-space:pre-wrap;word-break:break-all}
details{margin-top:.3rem} summary{cursor:pointer;font-size:.86rem;color:var(--accent);list-style:none;display:inline-flex;gap:.35rem;align-items:center;user-select:none}
summary::-webkit-details-marker{display:none} summary::before{content:"+";font:700 1rem/1 var(--mono);width:1rem}
details[open] summary::before{content:"\\2212"} details[open] summary{margin-bottom:.6rem}
ol,ul{padding-left:1.2rem;max-width:44rem} ol li,ul li{margin:.5rem 0}
input,textarea,select{width:100%;font:inherit;color:inherit;background:var(--card);border:1px solid #d6d2c7;border-radius:8px;padding:.55rem .7rem;transition:border-color .15s,box-shadow .15s}
input:focus,textarea:focus,select:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 3px rgba(14,107,102,.18)}
select{padding:.5rem .7rem;cursor:pointer} textarea{resize:vertical}
input[type=range]{padding:0;border:0;box-shadow:none;margin:1.1rem 0 .2rem;accent-color:var(--red);background:none;cursor:ew-resize}
.toy svg{display:block;margin-top:.3rem}
#verdict{margin:.9rem 0 0;font-size:1.05rem;max-width:none}
#bq textarea{margin-bottom:.6rem;font:.95rem/1.45 var(--serif)}
#bb div{display:grid;grid-template-columns:minmax(7rem,1fr) 4.5rem auto 4.5rem auto;align-items:center;gap:.4rem;margin:.35rem 0;font-size:.93rem}
#bb input{padding:.32rem .45rem}
#bout{margin-top:.8rem} #bout pre{margin:.8rem 0 .35rem}
.ok,.bad{display:inline-block;padding:.12rem .55rem;border-radius:6px;font-size:.93rem}
.ok{color:#17663a;background:#e5f3ea} .bad{color:var(--red);background:#fbe8e6}
#out .bad,#verdict .bad{padding:0 .35rem}
mark{background:#ffe08a;border-radius:3px;padding:0 .1em}
.tablewrap{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow-x:auto;margin-top:1rem}
table{border-collapse:collapse;width:100%;font-size:.92rem}
td,th{border-bottom:1px solid #efece5;padding:.6rem .8rem;text-align:left;vertical-align:top}
tr:last-child td{border-bottom:0} th{font:700 .68rem/1.2 system-ui,sans-serif;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);background:var(--soft)}
#t:empty{display:none} #t tr:hover td{background:#fcfbf7}
#q{font-size:1.05rem;padding:.75rem 1rem}
code{font:.84rem var(--mono);background:var(--soft);padding:.05rem .3rem;border-radius:4px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);border-radius:14px;overflow:hidden;margin:1.2rem 0}
.stats div{background:var(--card);padding:1.1rem 1.2rem;font-size:.9rem;color:var(--muted)} .stats b{display:block;font:700 2rem/1.15 var(--serif);color:var(--ink);margin-bottom:.2rem}
.nw{white-space:nowrap} .copies .label{margin-top:1rem} .copies blockquote{font-size:1.08rem}
footer{margin-top:5rem;border-top:1px solid var(--line);padding:1.6rem 0 3rem;color:var(--muted);font-size:.88rem}
@media(max-width:520px){.brand span,.bar .gh{display:none}.bar .wrap{gap:1rem}}
@media(max-width:700px){.f{grid-template-columns:1fr;padding:1.1rem}.toy{padding:1rem}.bar .wrap{gap:1.1rem}section{padding-top:3.2rem}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
</style></head><body>
<header class="bar"><nav class="wrap" aria-label="Sections">
<a class="brand" href="#top"><i aria-hidden="true"></i><span>Charak Check</span></a>
<a href="#found">Findings</a><a href="#try">Try it</a><a href="#lookup">Look up</a><a href="#check">Check a table</a>
<a class="gh" href="https://github.com/hitl-systems/charak-check">GitHub</a>
</nav></header>
<main class="wrap" id="top">

<section class="hero" style="padding-top:0">
<h1>India's dosing guidance, checked by a computer</h1>
<p class="lede">ICMR publishes its treatment workflow for bacterial skin infections three times: as its own PDF, and
inside two larger books. The copies do not agree. The single PDF says <b>minocycline 100 mg</b> twice a day. Both books
say <b>200 mg</b>, and spell the drug "Minocycine".</p>
<p class="note">No doctor has reviewed these findings, and none of them says what a dose should be.</p>
<div class="toy">
<div class="toyhead"><b>One workflow, three official copies</b><span class="muted">the quantities that differ are marked</span></div>
<div id="copies"></div>
</div>
</section>

<section>
<p class="kicker">Why</p>
<h2>Why check guidance with a computer</h2>
<p>Guidance is copied from one document into another, and dosing tables split patients into weight bands, such as
"&lt;15 kg" and "16-34 kg". A dose can change between copies, and hand-written bands can skip a weight or give one
weight two rows. A reader can easily miss that. A computer that compares every copy and turns every band into numbers
cannot.</p>
<p>AI models read the pages and ordinary code finds the problems. Lean, a language that lets a computer check every
step, then checks two narrow things: that each quote is really on its page, and the weight-band arithmetic. It does not
check that a table was read correctly, so each finding card below says what is checked and what is assumed.</p>
</section>

<section id="found">
<p class="kicker">What we found</p>
<h2>__HEADLINE__</h2>
<p class="muted">None has been checked by a person yet. An AI model checked each one against the page first, and any it
found false are left out.</p>
__FINDINGS__
</section>

<section>
<p class="kicker">Edge weights</p>
<h2>__GAPHEAD__</h2>
<p>Each of these tables ends one band just below a weight and starts the next just above it, such as "&lt;27 kg" then
"&gt; 27 kg". Weights are usually recorded to the whole kilogram, so a child recorded at exactly that weight matches no
row.</p>
__GAPS__
</section>

<section>
<p class="kicker">Smaller gaps</p>
<h2>Weights like 34.5 kg that no band covers</h2>
<p class="muted">Bands such as "25-34" then "35-49" leave out weights like 34.5 kg. This matters only where a weight is
not rounded to a whole kilogram before the table is used.</p>
__SMALL__
</section>

<section id="try">
<p class="kicker">Try it</p>
<h2>Drag a weight across a real table</h2>
<div class="toy">
<div class="toyhead"><b>Drag the red line to any weight</b><span class="muted" id="src"></span></div>
<label class="muted" for="pick">Table</label>
<select id="pick"></select>
<input type="range" id="w" min="0" step="100" aria-label="Weight in kilograms">
<div id="ruler"></div>
<p id="verdict" aria-live="polite"></p>
<p class="muted" style="margin:.4rem 0 0">A band lights up when the weight is in it. A filled dot is an end the band
includes, a hollow dot an end it leaves out.</p>
</div>
<h2 style="margin-top:3rem">Try to break its proof</h2>
<p>These are the facts Lean proves for the table you picked. Change one letter of a quote, or move a band edge, and see
whether the proof would still go through. The project runs this test on every proof.</p>
<div class="toy">
<div class="f"><div><div class="label">The quotes</div><div id="bq"></div></div>
<div><div class="label">The bands</div><div id="bb"></div></div></div>
<div id="bout" aria-live="polite"></div>
</div>
</section>

<section id="lookup">
<p class="kicker">Look up</p>
<h2>What the guidance says about a drug</h2>
<input id="q" type="search" placeholder="Type a drug, for example amoxicillin" autocomplete="off" aria-label="Drug name">
<p class="muted" id="n"></p>
<div class="tablewrap" id="tw" hidden><table id="t"></table></div>
</section>

<section id="check">
<p class="kicker">Check</p>
<h2>Check a dosing table</h2>
<p>Paste one weight band per line, such as <code>&lt;15 kg</code>, <code>16-34 kg</code>, <code>&gt;=75 kg</code>.
The check finds weights two bands share and weights no band covers, the same way the Lean engine does.</p>
<textarea id="bands" rows="6" aria-label="Weight bands, one per line">25-34 kg
35-49 kg
50-64 kg
65-75 kg
>=75 kg</textarea>
<p id="out" aria-live="polite"></p>
</section>

<section>
<p class="kicker">Method</p>
<h2>How it works</h2>
<ol>
<li><b>Fetch and pin.</b> Each source file is downloaded from the government site and fingerprinted, so any later change
shows.</li>
<li><b>Read twice.</b> Two different AI models read every dosing page on their own. A dose is kept only if both read it
the same way, its quote is on the page, and every number in it is in the quote.</li>
<li><b>Check.</b> Weight bands are checked in Lean: a weight two bands both claim, or a weight no band claims. Copies of
the same workflow are compared for different quantities.</li>
<li><b>Prove.</b> Each quote is a number (its bytes in base 256), and Lean checks it sits at that place in the page. Each
band fact is computed by Lean. This checks the quotes and the arithmetic, not the reading.</li>
<li><b>Try to break it.</b> Every proof is altered on purpose, by one byte, one place, or one band edge, and Lean must
reject each altered one. A separate engine in JavaScript re-checks every fact.</li>
</ol>
</section>

<section>
<p class="kicker">Limits</p>
<h2>What this does not show</h2>
<ul>
<li>Whether a dose is right. That is for doctors; no doctor has reviewed these findings.</li>
<li>That a table was read correctly. Lean proves the words are on the page, not that they were read into the right
table. A person checks each finding before it counts as checked, and none has been checked by a person yet.</li>
<li>Scanned pages (no OCR), and pages whose fonts extract as the wrong symbols.</li>
</ul>
</section>

<section>
<p class="kicker">Numbers</p>
<h2>The project in numbers</h2>
__STATS__
<p class="muted">Sources: ICMR standard treatment workflows and guidelines, NLEM 2022, the banned drug lists, the
facility-wise essential drug list, and the TB, malaria and IMNCI programme guidelines.</p>
</section>
</main>
<footer><div class="wrap"><a href="https://github.com/hitl-systems/charak-check">Code, data and every proof</a> ·
<a href="https://github.com/hitl-systems/charak-check/blob/main/docs/limits.md">Full limits</a> ·
Not medical advice. The official texts are on the ICMR, MoHFW and NHM websites.<br>
Part of <a href="https://hitl.systems/research/">HITL Systems Research</a>.</div></footer>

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
    # PDF title fields are often junk ("Microsoft Word - ...", "...cdr"): those documents get titles read off their covers
    named = json.loads((ROOT / "data/titles.json").read_text())
    title = lambda d: named.get(Path(d["path"]).name) or unquote(d["title"] or Path(d["urls"][0]).name)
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
        return f'<blockquote>"{html.escape(c)}"</blockquote>'

    # strongest first: copies that disagree, then one weight with two doses; edge-weight gaps get their own section
    order = ["copy_differs", "band_overlap", "documents_differ", "banned_recommended", "phc_not_stocked", "band_gap"]
    blocks, seen = [], set()
    for f in sorted((f for f in listed if f["kind"] in order), key=lambda f: (order.index(f["kind"]), f.get("w", 0))):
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
        pg = "the page" if len(pages) == 1 else "their pages"
        plain = {"band_gap": f'{f.get("w", 0) / 1000:g} kg is in none of the {len(f.get("bands", []))} weight bands of this table.',
                 "band_overlap": f'{f.get("w", 0) / 1000:g} kg is in two bands at once.'}.get(f["kind"], "")
        plain = f'<p>In plain words: {plain + " " if plain else ""}Each quote on the left is on {pg}, letter for letter.</p>'
        bands_read = "that AI and code read this table's bands, and their edges, correctly."
        assumed = {"band_gap": bands_read, "band_overlap": bands_read,
                   "copy_differs": "that these lines are the same row of the same workflow. Code, not Lean, found that they differ."
                   }.get(f["kind"], "that AI and code read these pages correctly. Code, not Lean, made the comparison.")
        plain += f'<p class="muted">What we assume: {assumed}</p>'
        proofs = [theorem(f"{f['id']}_band")] + [theorem(f"{f['id']}_quote{i}") for i in range(len(f["cites"]))]
        blocks.append((f["kind"], f'<div class="f"><h3>{html.escape(drug(f).capitalize())}: {html.escape(text)}</h3>'
                      f'<p class="doc">{where}</p>'
                      f'<div><div class="label">What the page says</div>{"".join(cite(q) for q in dict.fromkeys(c["quote"] for c in f["cites"]))}</div>'
                      f'<div><div class="label">What Lean checks</div>{plain}<details><summary>Show the Lean proof</summary><pre>{html.escape(chr(10).join(p for p in proofs if p))}</pre></details></div></div>'))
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
    small_html = ('<div class="tablewrap"><table><tr><th>Weight left out</th><th>Drug</th><th>Bands, as written</th><th>Source</th></tr>'
                  + "".join(rows) + "</table></div>") if rows else "<p>None.</p>"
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
    tiles = [(len(reg), "official documents, each fingerprinted"),
             (len(list((ROOT / "data/readings/a").glob("*.json"))), "pages with doses, each read by two AI models separately"),
             (f"{agree.get('agreed', 0):,}", "doses both models read the same way"),
             (len(blocks) + len(rows), "findings"),
             (len(re.findall(r"(?m)^theorem ", lean)), "quote and band facts checked by Lean"),
             (killed, f"of {mutants} proofs we broke on purpose were rejected by Lean")]
    kinds = [k for k, _ in blocks]
    main_blocks = [b for k, b in blocks if k != "band_gap"]
    topics = len({f["topic"] for f in listed if f["kind"] == "copy_differs"})
    headline = (f'{topics} workflow{"s" * (topics != 1)} whose official copies give different doses, and '
                f'{kinds.count("band_overlap")} tables that give one weight two doses')
    gaphead = f'{kinds.count("band_gap")} tables give no dose for one exact weight'
    stats = '<div class="stats">' + "".join(f"<div><b>{v}</b>{html.escape(t)}</div>" for v, t in tiles) + "</div>"
    # "</" inside the JSON would end the script tag early
    js = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    out = (PAGE.replace("__STATS__", stats).replace("__HEADLINE__", headline).replace("__FINDINGS__", "\n".join(main_blocks) or "<p>None yet.</p>")
           .replace("__GAPHEAD__", gaphead).replace("__GAPS__", "\n".join(b for k, b in blocks if k == "band_gap"))
           .replace("__SMALL__", small_html)
           .replace("__RECORDS__", js(records)).replace("__SOURCES__", js(sources)).replace("__TOYS__", js(toys))
           .replace("__PLAY__", (ROOT / "site/play.js").read_text().replace("</", "<\\/")))
    (ROOT / "site/dist").mkdir(parents=True, exist_ok=True)
    (ROOT / "site/dist/index.html").write_text(out)
    print(f"site/dist/index.html: {len(listed)} findings, {len(records)} records, {len(out) // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
