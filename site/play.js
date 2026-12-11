// Everything the page does in the browser. RECORDS, SOURCES and TOYS are written in by site/build.py.
const $ = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
const kg = w => `${+(w / 1000).toFixed(3)} kg`;

// The band rules of Charak/Band.lean, in grams: a band is {lo, loClosed, hi, hiClosed}, a missing end is null.
const mem = (b, w) => (b.lo === null || (b.loClosed ? b.lo <= w : b.lo < w)) && (b.hi === null || (b.hiClosed ? w <= b.hi : w < b.hi));
const least = b => b.lo === null ? 0 : b.loClosed ? b.lo : b.lo + 1;
const unclaimed = (bands, w) => bands.every(b => !mem(b, w));

// ---- Drug lookup: fuzzy search (MiniSearch) when the library loaded, plain matching when it did not.
const search = (() => {
  if (typeof MiniSearch === "undefined")
    return s => RECORDS.filter(r => r.ingredients.some(i => i.includes(s)));
  const ms = new MiniSearch({fields: ["drug", "condition"]});
  ms.addAll(RECORDS.map((r, id) => ({id, drug: r.ingredients.join(" "), condition: r.condition || ""})));
  return s => ms.search(s, {prefix: true, fuzzy: 0.2, boost: {drug: 3}}).map(h => RECORDS[h.id]);
})();
$("q").oninput = () => {
  const s = $("q").value.trim().toLowerCase();
  const hits = s.length < 3 ? [] : search(s);
  $("n").textContent = s.length < 3 ? "" : `${hits.length} records${hits.length > 200 ? ", showing the first 200" : ""}`;
  $("tw").hidden = hits.length === 0;
  $("t").innerHTML = hits.slice(0, 200).map(r => {
    const src = SOURCES[r.sha256];
    return `<tr><td>${esc(r.ingredients.join(" + "))}<br><span class="muted">${esc(r.condition)}</span></td>
      <td>${esc(r.dose)} ${esc(r.frequency)}<br><span class="muted">${esc(r.weight_band || r.age || "")}</span></td>
      <td>"${esc(r.quote)}"<br><a href="${esc(src.url)}">${esc(src.title)}</a>, p${r.page}</td></tr>`;
  }).join("");
};

// ---- Drag a weight: one row per band of a real table, lit when the weight is in it.
// The ruler runs a little past the last written end, so an open-ended band still shows as open.
const rulerMax = t => Math.ceil((Math.max(...t.bands.flatMap(b => [b.lo, b.hi]).filter(x => x !== null)) * 1.15 + 1000) / 1000) * 1000;
function ruler(t, w) {
  // drawn at the box's real width, so text keeps its size; on a narrow screen each label sits above its bar
  const max = rulerMax(t), W = Math.max($("ruler").clientWidth, 280), narrow = W < 520;
  const L = narrow ? 6 : 170, R = 14, row = narrow ? 44 : 32, bar = narrow ? 20 : 6, x = g => L + (W - L - R) * g / max;
  const bars = t.bands.map((b, k) => {
    const y = 10 + k * row, on = mem(b, w), x0 = x(b.lo ?? 0), x1 = x(b.hi ?? max), cy = y + bar + 6;
    const dot = (g, closed) => g === null ? "" :
      `<circle cx="${x(g)}" cy="${cy}" r="4.5" fill="${closed ? (on ? "#16181d" : "#9a9890") : "#fff"}" stroke="${on ? "#16181d" : "#9a9890"}" stroke-width="1.5"/>`;
    return `<text x="0" y="${narrow ? y + 10 : cy + 4.5}" font-size="14" fill="${on ? "#16181d" : "#8a877f"}" font-weight="${on ? 600 : 400}">${esc(t.rows[k].label)}: ${esc(t.rows[k].dose)}</text>
      <rect x="${x0}" y="${cy - 6}" width="${Math.max(x1 - x0, 1)}" height="12" rx="6" fill="${on ? "#0e6b66" : "#ebe7dd"}"/>
      ${dot(b.lo, b.loClosed)}${dot(b.hi, b.hiClosed)}`;
  }).join("");
  const h = 22 + t.bands.length * row, ticks = [], step = max / (narrow ? 4 : 8) > 5000 ? 10000 : 5000;
  for (let g = 0; g <= max; g += step)
    ticks.push(`<text x="${x(g)}" y="${h + 12}" font-size="11" text-anchor="middle" fill="#8a877f">${g / 1000}</text>`);
  return `<svg viewBox="0 0 ${W} ${h + 18}" width="${W}" height="${h + 18}" role="img" aria-label="Weight bands of the table, with the chosen weight marked">${bars}${ticks.join("")}
    <line x1="${x(w)}" x2="${x(w)}" y1="0" y2="${h}" stroke="#b3261e" stroke-width="2.5"/></svg>`;
}
function slider() {
  const t = TOYS.tables[$("pick").value], w = +$("w").value;
  const lit = t.bands.map((b, k) => mem(b, w) ? k : -1).filter(k => k >= 0);
  $("ruler").innerHTML = ruler(t, w);
  $("verdict").innerHTML = `<b>${kg(w)}</b>: ` + (lit.length === 0 ? `<span class="bad">no band applies, so the table gives no dose.</span>`
    : lit.length > 1 ? `<span class="bad">${lit.length} bands apply, with doses ${lit.map(k => esc(t.rows[k].dose)).join(" and ")}.</span>`
    : `one band applies: ${esc(t.rows[lit[0]].dose)}.`);
}
function pickTable() {
  const t = TOYS.tables[$("pick").value];
  $("w").max = rulerMax(t);
  $("w").value = t.w;
  $("src").innerHTML = `<a href="${esc(t.url)}">${esc(t.source)}</a>, page ${t.page}`;
  slider();
  breakReset();
}
$("pick").innerHTML = TOYS.tables.map((t, k) => `<option value="${k}">${esc(t.drug)}: ${esc(t.source)}, p${t.page}</option>`).join("");
$("pick").onchange = pickTable;
$("w").oninput = slider;
addEventListener("resize", slider);

// ---- Try to break a proof: the same facts Lean proves, recomputed as you edit them.
// The page bytes at the proven place are fixed, so an edited quote is on the page there only if its bytes are unchanged.
const bytes = s => new TextEncoder().encode(s);
const hex = u => [...u.slice(0, 8)].map(b => b.toString(16).padStart(2, "0")).join("");
function breakReset() {
  const t = TOYS.tables[$("pick").value];
  $("bq").innerHTML = t.quotes.map((q, k) => `<textarea data-k="${k}" rows="2">${esc(q.text)}</textarea>`).join("");
  $("bb").innerHTML = t.bands.map((b, k) => `<div>${esc(t.rows[k].label)}: from
    <input type="number" step="0.5" data-k="${k}" data-end="lo" value="${b.lo === null ? "" : b.lo / 1000}" placeholder="none"> to
    <input type="number" step="0.5" data-k="${k}" data-end="hi" value="${b.hi === null ? "" : b.hi / 1000}" placeholder="none"> kg</div>`).join("");
  document.querySelectorAll("#bq textarea, #bb input").forEach(e => e.oninput = breakCheck);
  breakCheck();
}
function breakCheck() {
  const t = TOYS.tables[$("pick").value], out = [];
  document.querySelectorAll("#bq textarea").forEach(e => {
    const q = t.quotes[e.dataset.k], now = bytes(e.value), was = bytes(q.text);
    const at = [...was].findIndex((b, i) => now[i] !== b);
    const same = now.length === was.length && at < 0;
    out.push(`<pre>occurs page 0x${hex(now)}… ${now.length} ${q.after}</pre>` + (same
      ? `<span class="ok">Lean accepts: these ${was.length} bytes sit on the page, ${q.after} bytes from its end.</span>`
      : `<span class="bad">Lean rejects: ${now.length !== was.length ? `the quote is now ${now.length} bytes, not ${was.length}` : `byte ${at + 1} is not the byte on the page`}.</span>`));
  });
  const bands = t.bands.map((b, k) => {
    const v = end => { const e = document.querySelector(`#bb input[data-k="${k}"][data-end="${end}"]`).value;
                       return e === "" ? null : Math.round(parseFloat(e) * 1000); };
    return {...b, lo: v("lo"), hi: v("hi")};
  });
  const holds = t.kind === "band_overlap" ? mem(bands[t.i], t.w) && mem(bands[t.j], t.w) : unclaimed(bands, t.w);
  const claim = t.kind === "band_overlap" ? `${kg(t.w)} is in two bands` : `${kg(t.w)} is in no band`;
  out.push(holds ? `<span class="ok">Lean accepts: ${claim}.</span>`
                 : `<span class="bad">Lean rejects: with these edges it is no longer true that ${claim}.</span>`);
  $("bout").innerHTML = out.join("<br>");
}

// ---- Copy against copy: the two official versions of one workflow, with the quantities that differ marked.
function marked(text, quantities) {
  if (!quantities.length) return esc(text);
  // "100mg" in the comparison is "100 mg" or "100mg" on the page; match on the raw text, then escape each piece
  const re = new RegExp("(" + quantities.map(q => q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")
    .replace(/(\d)([a-z%])/i, "$1\\s*$2").replace(/\//g, "\\s*/\\s*")).join("|") + ")", "gi");
  return text.split(re).map((part, k) => k % 2 ? `<mark>${esc(part)}</mark>` : esc(part)).join("");
}
const workflows = {};  // one entry per workflow: its single PDF, then each larger book that repeats it
for (const c of TOYS.copies) {
  const w = workflows[c.topic] ??= {a: c.a, only_a: new Set(), books: []};
  w.books.push(c);
  c.only_a.forEach(q => w.only_a.add(q));
}
const column = (title, quotes, only) => `<div><div class="label">${esc(title)}</div>${quotes.map(q => `<blockquote>"${marked(q, only)}"</blockquote>`).join("")}</div>`;
$("copies").innerHTML = Object.values(workflows).map(w => `<div class="copies">
  ${column("The single PDF", w.a, [...w.only_a])}${w.books.map(c => column(c.copy, c.b, c.only_b)).join("")}</div>`).join("");

// ---- Check a dosing table you type: the same rules, on bands read from text.
function band(t) {
  t = t.toLowerCase().replace(/kgs?/g, "").trim(); let m;
  const g = x => Math.round(parseFloat(x) * 1000);
  if ((m = t.match(/^(\d+(?:\.\d+)?)\s*(?:-|to)\s*(<)?\s*(\d+(?:\.\d+)?)$/))) return {lo: g(m[1]), loClosed: true, hi: g(m[3]), hiClosed: !m[2]};
  if ((m = t.match(/^(>=|>|<=|<)\s*(\d+(?:\.\d+)?)$/))) {
    const v = g(m[2]);
    return {">=": {lo: v, loClosed: true, hi: null}, ">": {lo: v, loClosed: false, hi: null},
            "<=": {lo: null, hi: v, hiClosed: true}, "<": {lo: null, hi: v, hiClosed: false}}[m[1]];
  }
  if ((m = t.match(/^(\d+(?:\.\d+)?)\s*(?:and above|and more|or more|\+)$/))) return {lo: g(m[1]), loClosed: true, hi: null};
  return null;
}
function check() {
  const lines = $("bands").value.split("\n").map(s => s.trim()).filter(Boolean);
  const bs = lines.map(band), out = [];
  lines.forEach((l, i) => { if (!bs[i]) out.push(`Cannot read "${esc(l)}".`); });
  const ok = bs.map((b, i) => [b, lines[i]]).filter(x => x[0]);
  for (let i = 0; i < ok.length; i++) for (let j = i + 1; j < ok.length; j++) {
    const a = ok[i][0], b = ok[j][0];  // same weight as overlapAt in Charak/Band.lean
    const w = a.lo === null && b.lo === null && a.hi !== null && b.hi !== null
      ? Math.floor(Math.max(Math.min(a.hi, b.hi) - 1, 0) / 1000) * 1000 : Math.max(least(a), least(b));
    if (mem(a, w) && mem(b, w)) out.push(`<span class="bad">Overlap:</span> ${kg(w)} is in both "${esc(ok[i][1])}" and "${esc(ok[j][1])}".`);
  }
  const order = [...ok].sort((a, b) => least(a[0]) - least(b[0]));
  for (let k = 0; k + 1 < order.length; k++) {
    const a = order[k][0], b = order[k + 1][0];
    if (a.hi === null) continue;
    const first = a.hiClosed ? a.hi + 1 : a.hi, last = least(b);
    if (first >= last) continue;
    const whole = Math.ceil(first / 1000) * 1000, w = whole < last ? whole : Math.floor((first + last - 1) / 2);
    if (unclaimed(ok.map(x => x[0]), w)) out.push(`<span class="bad">Gap:</span> ${kg(w)} is in no band, between "${esc(order[k][1])}" and "${esc(order[k + 1][1])}"` + (w % 1000 ? " (only if weights are not rounded to whole kg)." : "."));
  }
  $("out").innerHTML = out.join("<br>") || "No overlap and no gap.";
}
$("bands").oninput = check;
check();
pickTable();
