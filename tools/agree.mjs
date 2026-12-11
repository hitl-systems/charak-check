// A second engine, written apart from the Lean one: it re-checks every finding's quotes and band facts in JavaScript
// and fails if any answer differs from the theorems in Charak/Gen/Findings.lean. Idea from Leanvidhan's agree.mjs.
import { readFileSync } from "node:fs";

const root = new URL("..", import.meta.url).pathname;
const findings = JSON.parse(readFileSync(root + "data/findings.json", "utf8"));
const lean = readFileSync(root + "Charak/Gen/Findings.lean", "utf8");
const pages = {};
const pageText = (sha, n) => {
  pages[sha] ??= Object.fromEntries(JSON.parse(readFileSync(`${root}data/text/${sha}.json`, "utf8")).pages.map((p) => [p.n, p.text]));
  return pages[sha][n];
};
// The same normal form as pycharak/text.py, written again here.
const SAME = { "‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "―": "-", "−": "-", "‘": "'", "’": "'", "‛": "'", "′": "'",
  "“": '"', "”": '"', "‟": '"', "″": '"', "×": "x", "µ": "μ", "≥": ">=", "≤": "<=", "•": " ", "": " ", "●": " ", "▪": " ", "­": "" };
const normalize = (s) => [...s.normalize("NFKC")].map((c) => SAME[c] ?? c).join("").replace(/\s+/g, " ").trim();

const mem = (b, w) => (b.lo === null || (b.loClosed ? b.lo <= w : b.lo < w)) && (b.hi === null || (b.hiClosed ? w <= b.hi : w < b.hi));

let checked = 0, bad = 0;
const fail = (msg) => { bad++; console.log("DISAGREE", msg); };
for (const f of findings) {
  f.cites.forEach((c, i) => {
    if (!c.quote) return;
    const page = Buffer.from(pageText(c.sha256, c.page)), q = Buffer.from(normalize(c.quote));
    const at = page.indexOf(q);
    const m = lean.match(new RegExp(`theorem ${f.id}_quote${i} :\\n\\s+occurs \\S+ 0x([0-9a-f]+) (\\d+) (\\d+)`));
    checked++;
    if (at < 0) return fail(`${f.id} quote ${i} not on page`);
    if (!m) return fail(`${f.id} quote ${i} has no theorem`);
    if (m[1] !== q.toString("hex") || +m[2] !== q.length || +m[3] !== page.length - at - q.length)
      fail(`${f.id} quote ${i}: Lean says length ${m[2]} after ${m[3]}, JS says ${q.length} after ${page.length - at - q.length}`);
  });
  if (f.kind.startsWith("band_")) {
    checked++;
    const inside = f.bands.filter((b) => mem(b, f.w)).length;
    if (f.kind === "band_overlap" ? !(mem(f.bands[f.i], f.w) && mem(f.bands[f.j], f.w)) : inside !== 0)
      fail(`${f.id}: ${f.kind} at ${f.w} g does not hold in JS`);
  }
}
console.log(`${checked} facts re-checked in JavaScript; ${bad} disagree`);
process.exit(bad ? 1 : 0);
