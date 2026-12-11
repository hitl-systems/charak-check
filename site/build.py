#!/usr/bin/env python3
"""Build site/dist/index.html: one static page with the findings, a drug lookup and a dosing-table checker.

Everything is in the page (no server). The data is the agreed records and the listed findings, quotes only.
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from report import load

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Charak Check: Indian clinical guidance, checked</title>
<style>
body{font:16px/1.55 system-ui,sans-serif;max-width:860px;margin:2rem auto;padding:0 1rem;color:#1d1d1f}
h1{font-size:1.6rem;margin-bottom:.2rem} h2{margin-top:2.5rem;border-bottom:1px solid #ddd;padding-bottom:.3rem}
.muted{color:#666;font-size:.9rem} blockquote{margin:.4rem 0;padding:.2rem .8rem;border-left:3px solid #b0b0b0;color:#333}
.f{margin:1.2rem 0} input,textarea{width:100%;font:inherit;padding:.5rem;box-sizing:border-box}
table{border-collapse:collapse;width:100%;font-size:.92rem} td,th{border-bottom:1px solid #eee;padding:.35rem;text-align:left;vertical-align:top}
.bad{color:#a40000} code{font-size:.85rem}
</style></head><body>
<h1>Charak Check</h1>
<p>Indian clinical guidance (ICMR treatment workflows and guidelines, national lists, programme guidelines) read into
dose records and checked. Each finding is a statement about the text, with the exact words and page. Lean proves each
quote is on its page and each weight fact holds. No doctor has reviewed these findings and none says what a dose
should be. <a href="https://github.com/hitl-systems/charak-check/blob/main/docs/limits.md">What this does not show.</a></p>
<p class="muted">__STATS__</p>

<h2>Findings</h2>
__FINDINGS__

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

<script>
const RECORDS = __RECORDS__;
const SOURCES = __SOURCES__;
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const q = document.getElementById("q");
q.oninput = () => {
  const s = q.value.trim().toLowerCase();
  const hits = s.length < 3 ? [] : RECORDS.filter(r => r.ingredients.some(i => i.includes(s)));
  document.getElementById("n").textContent = s.length < 3 ? "" : `${hits.length} records`;
  document.getElementById("t").innerHTML = hits.slice(0, 200).map(r => {
    const src = SOURCES[r.sha256];
    return `<tr><td>${esc(r.ingredients.join(" + "))}<br><span class="muted">${esc(r.condition)}</span></td>
      <td>${esc(r.dose)} ${esc(r.frequency)}<br><span class="muted">${esc(r.weight_band || r.age || "")}</span></td>
      <td>"${esc(r.quote)}"<br><a href="${esc(src.url)}">${esc(src.title)}</a>, p${r.page}</td></tr>`;
  }).join("");
};
// The band rules of Charak/Band.lean, in grams. An end the words leave unclear is reported, not guessed.
function band(t) {
  t = t.toLowerCase().replace(/kgs?/g, "").trim(); let m;
  const g = x => Math.round(parseFloat(x) * 1000);
  if ((m = t.match(/^(\\d+(?:\\.\\d+)?)\\s*(?:-|to)\\s*(<)?\\s*(\\d+(?:\\.\\d+)?)$/))) return {lo: g(m[1]), lc: true, hi: g(m[3]), hc: !m[2]};
  if ((m = t.match(/^(>=|>|<=|<)\\s*(\\d+(?:\\.\\d+)?)$/))) {
    const v = g(m[2]);
    return {">=": {lo: v, lc: true, hi: null}, ">": {lo: v, lc: false, hi: null}, "<=": {lo: null, hi: v, hc: true}, "<": {lo: null, hi: v, hc: false}}[m[1]];
  }
  if ((m = t.match(/^(\\d+(?:\\.\\d+)?)\\s*(?:and above|and more|or more|\\+)$/))) return {lo: g(m[1]), lc: true, hi: null};
  return null;
}
const mem = (b, w) => (b.lo === null || (b.lc ? b.lo <= w : b.lo < w)) && (b.hi === null || (b.hc ? w <= b.hi : w < b.hi));
const least = b => b.lo === null ? 0 : b.lc ? b.lo : b.lo + 1;
const kg = w => `${w / 1000} kg`;
function check() {
  const lines = document.getElementById("bands").value.split("\\n").map(s => s.trim()).filter(Boolean);
  const bs = lines.map(band), out = [];
  lines.forEach((l, i) => { if (!bs[i]) out.push(`Cannot read "${esc(l)}".`); });
  const ok = bs.map((b, i) => [b, lines[i]]).filter(x => x[0]);
  for (let i = 0; i < ok.length; i++) for (let j = i + 1; j < ok.length; j++) {
    const w = Math.max(least(ok[i][0]), least(ok[j][0]));
    if (mem(ok[i][0], w) && mem(ok[j][0], w)) out.push(`<span class="bad">Overlap:</span> ${kg(w)} is in both "${esc(ok[i][1])}" and "${esc(ok[j][1])}".`);
  }
  const order = [...ok].sort((a, b) => least(a[0]) - least(b[0]));
  for (let k = 0; k + 1 < order.length; k++) {
    const a = order[k][0], b = order[k + 1][0];
    if (a.hi === null) continue;
    const first = a.hc ? a.hi + 1 : a.hi, last = least(b);
    if (first >= last) continue;
    const whole = Math.ceil(first / 1000) * 1000, w = whole < last ? whole : Math.floor((first + last - 1) / 2);
    if (ok.every(x => !mem(x[0], w))) out.push(`<span class="bad">Gap:</span> ${kg(w)} is in no band, between "${esc(order[k][1])}" and "${esc(order[k + 1][1])}"` + (w % 1000 ? " (only if weights are not rounded to whole kg)." : "."));
  }
  document.getElementById("out").innerHTML = out.join("<br>") || "No overlap and no gap.";
}
document.getElementById("bands").oninput = check; check();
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
    blocks = []
    for f in listed:
        cites = "".join(f'<blockquote>"{html.escape(c["quote"])}"<br><span class="muted"><a href="{html.escape(reg[c["sha256"]]["urls"][0])}">'
                        f'{html.escape(title(reg[c["sha256"]]))}</a>, page {c["page"]}</span></blockquote>' for c in f["cites"])
        status = (f"Checked by {html.escape(person[f['id']]['by'])}." if f["id"] in person
                  else "Not yet checked by a person; a model pre-check found it true of the text.")
        blocks.append(f'<div class="f"><strong>{html.escape(f["text"])}</strong>{cites}'
                      f'<span class="muted">{status} Lean: <code>Charak.{f["id"]}_*</code></span></div>')
    recs = [json.loads(l) for l in (ROOT / "data/records.jsonl").open()]
    keep = ("sha256", "page", "ingredients", "dose", "frequency", "weight_band", "age", "condition", "quote")
    records = [{k: r.get(k) for k in keep} for r in recs]
    sources = {s: {"url": reg[s]["urls"][0], "title": title(reg[s])} for s in {r["sha256"] for r in recs}}
    agree = load("data/agree.json")
    stats = (f"{len(reg)} source files; {agree.get('agreed', 0)} dose records that two independent readings agreed on; "
             f"{len(listed)} findings listed.")
    # "</" inside the JSON would end the script tag early
    js = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    out = (PAGE.replace("__STATS__", html.escape(stats)).replace("__FINDINGS__", "\n".join(blocks) or "<p>None yet.</p>")
           .replace("__RECORDS__", js(records)).replace("__SOURCES__", js(sources)))
    (ROOT / "site/dist").mkdir(parents=True, exist_ok=True)
    (ROOT / "site/dist/index.html").write_text(out)
    print(f"site/dist/index.html: {len(listed)} findings, {len(records)} records, {len(out) // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
