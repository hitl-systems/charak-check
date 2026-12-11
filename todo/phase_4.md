# Phase 4: Checks Engine

## Objective
Programs that test every record against the other sources and against its own arithmetic, with a mutation test showing that the checks catch errors.

## Tasks

### Task 1: Check framework in Lean
- **What**: One shape for every check, written once in Lean: records in, findings out, each finding with its quotes.
- **Where**: `Charak/Check.lean`, `Charak/Main.lean`, `data/findings.json`
- **How**: A check is a Lean function from records to findings, so finding and proving use the same code. `lake exe charak findings` runs every check over every record and writes `findings.json`. Each published finding then becomes a theorem, generated into `Charak/Findings.lean` and proved by `decide`. Findings can only cite records, and records only compile with verified quotes, so a finding with a bad quote cannot exist.
- **Source**: R2, R6

**Subtasks:**
- 1.1: Define `Finding` and the check registry in Lean.
- 1.2: Write the `charak findings` executable, which writes JSON in a stable order.
- 1.3: Write `tools/gen_findings.py`, which turns reviewed findings into theorems, and confirm one known finding proves and a false one fails.

### Task 2: Regulatory list checks
- **What**: Flag guidance that recommends a banned combination, a drug dropped from NLEM, or a drug at a PHC that the PHC list does not stock.
- **Where**: `Charak/Checks/Lists.lean`, generated `Charak/Lists/*.lean`
- **How**: The banned lists, NLEM and the PHC list are generated into Lean with `cite`s like the records. Compare ingredient sets with the banned lists (as written: exact ingredients and, where the notice states them, strengths). Compare with NLEM 2022 (including its list of deleted medicines), and compare care level "PHC" against the AAM/PHC essential list. Each finding quotes both documents.
- **Source**: R5

**Subtasks:**
- 2.1: Extract the banned combinations with their notice number and date.
- 2.2: Write the three checks.
- 2.3: Read every hit by hand before keeping it, because a banned combination's strengths can differ from the recommended one.

### Task 3: Dose arithmetic checks
- **What**: Check each dosing table for gaps, overlaps and doses over the stated maximum.
- **Where**: `Charak/Checks/Doses.lean`
- **How**: With integer intervals, check that the bands cover the stated range with no gap and no overlap (the NTEP 75 kg case). For per-kg doses, check that the dose at the top of each band stays under the stated maximum and that tablet-count bands give a mg/kg dose inside the stated range. Like Leanvidhan's "proved for every income", each published result is a theorem over every weight in the range, not a test on samples. Where a table has no fault, generate a theorem saying so; those are as useful to a reader as the faults.
- **Source**: R5, R6

**Subtasks:**
- 3.1: Write the coverage check (gaps, overlaps, unclear ends).
- 3.2: Write the maximum-dose and mg/kg-range checks.
- 3.3: Hand-compute 5 tables and confirm the checks agree.

### Task 4: Cross-document conflict checks
- **What**: Find where two current documents give a different dose for the same drug, population and condition.
- **Where**: `Charak/Checks/Conflicts.lean`
- **How**: Group records by drug, condition and population interval, then compare dose, frequency and duration. Programme guidance against STW is the main pairing (NTEP vs the ICMR TB workflows, malaria drug policy vs the paediatric fever STW, IMNCI vs the paediatric STWs). Different care levels or different conditions are not conflicts.
- **Source**: R5

**Subtasks:**
- 4.1: Define when two records are about the same case.
- 4.2: Write the comparison, which reports both quotes side by side.
- 4.3: Hand-check the first 20 conflicts and tune the "same case" rule; record each change.

### Task 5: Copy and version drift checks
- **What**: Turn the Phase 2 collation into findings: the same workflow printed with a different number in two official copies, or an outdated version still linked.
- **Where**: `Charak/Checks/Drift.lean`
- **How**: Use `data/collation.json` and the `current` flags in the registry; each difference is a pair of `cite`s, one per copy, which Lean checks. Report only differences in a dose, unit, drug or threshold.
- **Source**: R4, R5

**Subtasks:**
- 5.1: Convert each collation difference into a finding with both quotes.
- 5.2: Add a finding for each outdated version that the ICMR page still links.
- 5.3: Confirm each finding by opening both PDFs.

### Task 6: Mutation test of the checks
- **What**: Show that the checks catch errors, by planting errors and counting how many are caught.
- **Where**: `Charak/Tests/Mutation.lean`, `data/mutation.json`
- **How**: As Leanvidhan's `Mutation.lean` (it broke each edit in up to 5 ways and proved which were rejected). Here, for each record: move a band edge, change a unit (mg to mcg), multiply a dose by 10, swap in a banned combination, drop a band, and change one letter of the quote. The quote mutation must fail to compile; the others must produce a finding. State the catch rate as a theorem and publish what got through.
- **Source**: R6

**Subtasks:**
- 6.1: Write the 6 mutation operators as Lean functions on records.
- 6.2: Run every check on every mutated record and prove the count caught.
- 6.3: Publish the catch rate and list the mutations that got through, with the reason.

**Dropped (MoSCoW):** drug interaction checks (Could: needs an interaction source not in scope); Mathlib (Won't: integer units keep the build small and fast).
