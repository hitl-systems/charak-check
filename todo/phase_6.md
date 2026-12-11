# Phase 6: Publish and Use

## Objective
People can use the work: a doctor or pharmacist can look up a drug, a guideline author can check a draft table, and an AI builder can test a model against the guidance.

## Tasks

### Task 1: Static site build
- **What**: A static site built from `data/`, with no server.
- **Where**: `site/build.py`, `site/dist/`
- **How**: Python writes HTML from templates, as Leanvidhan does with `site/build.py`. Pages: home (the findings), one page per finding, one page per drug, one page per source document, sources, limits. Host on GitHub Pages.
- **Source**: R8

**Subtasks:**
- 1.1: Write the page templates and the build script.
- 1.2: Build the finding and document pages.
- 1.3: Check every quote link points to the right PDF page (`#page=N`).

### Task 2: Drug page
- **What**: For each drug, everything the government guidance says about it in one place.
- **Where**: `site/build.py` (drug template), `site/dist/drug/<name>/`
- **How**: Every recommendation with dose, population, care level and quote; NLEM status; banned-combination status; whether the PHC list has it; NPPA ceiling price where listed; and any finding. This is the daily-use part Leanvidhan does not have: a prescriber's question answered from all the official sources at once, with the page to check.
- **Source**: R5, R8

**Subtasks:**
- 2.1: Build the per-drug index from records, lists and findings.
- 2.2: Write the template and a search box over drug names (a static JSON index).
- 2.3: Check 10 drug pages for common drugs (paracetamol, amoxicillin, rifampicin and others) against their source pages.

### Task 3: Guideline draft checker
- **What**: Paste a dosing table and see what it breaks, in the browser.
- **Where**: `site/check/`, `site/check/checks.js`
- **How**: The same idea as Leanvidhan's "write a bill". It runs the Phase 4 dose and list checks in JavaScript, and can download the table as a Lean file that stock Lean checks, as Leanvidhan's editor does for bills. The JavaScript is a second engine, so it must agree with Lean: `tools/agree.mjs` runs both on every record and every mutation and fails on any difference.
- **Source**: R6, R8

**Subtasks:**
- 3.1: Port the coverage, maximum-dose and banned-list checks to JavaScript.
- 3.2: Build the page: a table input, the results, and an example table preloaded (NTEP adult DS-TB).
- 3.3: Write `tools/agree.mjs` and the Lean download, and run the agreement check in CI.

### Task 4: Open dataset
- **What**: The records, findings and checks as a dataset others can use.
- **Where**: Hugging Face `hitl-systems/charak-check`, `tools/export.py`
- **How**: Export records (quotes only, within the length cap), findings and the mutation set as JSONL with a dataset card. The card states the licence, the source URLs with sha256, the accuracy numbers and the limits.
- **Source**: R8, R9

**Subtasks:**
- 4.1: Write the export and the dataset card.
- 4.2: Validate the files load with `datasets`.
- 4.3: Upload only after the user approves.

### Task 5: Dose grader for the benchmark
- **What**: A grader that scores a model's dose answer against the guidance records.
- **Where**: `pycharak/grade.py`, link from `hitl-systems/indian-clinical-rubric-dev`
- **How**: Given a case (drug, condition, weight, age) and a model's answer, find the matching records, parse the answer's dose with the same unit code, and score it: within the range, outside it, or banned. This connects to the published benchmark, which has no dose grader yet.
- **Source**: R8, R10

**Subtasks:**
- 5.1: Build 50 cases from the records, keeping cases with findings in a separate set.
- 5.2: Write the grader and test it on hand-written answers.
- 5.3: Run 2 open models and publish the scores with the dataset.

### Task 6: README and launch article
- **What**: The README and a hitl.systems article that present the findings.
- **Where**: `README.md`, `/home/takes/Code/26/sites/hitland/content/articles/`
- **How**: README in Leanvidhan's order (what we found, how it works, use the Lean, what is in the repo, limits, sources). "Use the Lean" shows how to `cite` a guideline and check a dosing table with `lake build`. Say exactly what the theorems cover: the quotes and the arithmetic, not whether a model read a dose correctly or whether a dose is clinically right. The article follows the hitland AGENTS.md rules and the readability check. Publish only after disclosure (Phase 5 Task 4) and the user's go-ahead.
- **Source**: R8

**Subtasks:**
- 6.1: Write the README from the generated findings and numbers.
- 6.2: Write the article with /content:writer and /content:editor.
- 6.3: The user approves; then push the repo and publish the article.

**Dropped (MoSCoW):** a mobile app (Won't: the static site works on phones); Hindi site (Could: after launch, once the English pages are checked).
