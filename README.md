# Charak Check

Charak Check reads India's official clinical guidance and checks it against itself:
- ICMR standard treatment workflows and guidelines
- the National List of Essential Medicines
- the banned drug lists
- the facility-wise essential drug list
- national programme guidelines for TB, malaria and child illness

Each finding is a statement about the text, with the exact words and page, such as "a weight of 27 kg is in no band of this dosing table".

No doctor has reviewed the findings, and none of them says what a dose should be. Read [docs/limits.md](docs/limits.md) before using them.

- Try it in your browser: [hitl.systems/research/charak-check](https://hitl.systems/research/charak-check/)
- How it works, in plain words: [One ICMR workflow, two doses: how we found it and what Lean actually checks](https://hitl.systems/articles/how-we-check-indian-clinical-guidance-with-lean/)
- Findings: [docs/findings.md](docs/findings.md)
- Sources, each with its address and SHA-256: [docs/sources.md](docs/sources.md)

## What is checked

| Check | What it finds | Engine |
|---|---|---|
| Weight bands | a weight two bands both claim, or a weight no band claims | Lean (`Charak/Band.lean`) |
| Copies | a workflow published as a single PDF and inside a specialty or volume PDF, with different quantities | Python |
| Documents | two current documents with doses that do not overlap for one drug, route, band and condition | Python |
| Banned lists | a dose given for a combination banned by gazette notice | Python |
| Facility list | a drug given at sub centre or PHC level that the facility list does not stock there | Python |

## How a finding is made, and what backs it

1. `tools/fetch.py` downloads every source and pins it by SHA-256 in `data/MANIFEST.json`. `tools/extract.py` turns pages into text in one normal form (`pycharak/text.py`).
2. Two models read each dosing page on their own (`tools/read.py`, Sonnet and Haiku via `claude -p`). A record is kept only if its quote is on the page and every number in it is in the quote. Only records both readers made are used (`tools/agree.py`, `data/agree.json`).
3. `tools/check.py` runs the checks. The weight-band checks run in Lean (`lake exe charak`).
4. `tools/gen_proofs.py` writes a Lean theorem for every quote (`Charak.occurs`: these bytes are at this place on this page) and for every band fact. Each theorem is closed by the kernel's own computation (`decide`).
5. `tools/audit.sh` fails on any `sorry`, `native_decide` or extra axiom.
6. `tools/mutate.py` alters every theorem slightly and requires Lean to reject each altered one.
7. `tools/agree.mjs` re-checks every fact in JavaScript, written apart from the Lean engine.
8. A model pre-check (`tools/precheck.py`) orders the findings for a person. A finding counts as checked only when a person records it in `checks.json`. `tools/sample.py` draws records for a person to measure reading accuracy (`audit.json`).

Lean proves that the quotes are on their pages and that the arithmetic holds. It does not prove that a page was read into the right table; a person check would cover that, and none has been done yet.

## Run it

```sh
pip install -e .
curl -sSf https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none
bash tools/ci.sh            # fetch, extract, check, prove, audit, cross-check, mutation test
python3 site/build.py       # site/dist/index.html: findings, drug lookup, dosing-table checker
python3 tools/export.py     # dist/dataset: records and findings as JSON Lines
```

`pycharak.grade.grade(drug, answer)` scores a model's dose answer against the agreed records.

## Credit

The method of proving quotes in Lean, the audit script and the second engine come from [Leanvidhan](https://github.com/Kuberwastaken/leanvidhan) (Apache 2.0).

## Licence and notice

The code is Apache 2.0 ([LICENSE](LICENSE)). The source documents belong to their publishers and are not in this repository; see [NOTICE](NOTICE).
