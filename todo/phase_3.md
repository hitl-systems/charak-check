# Phase 3: Structured Reading

## Objective
Every drug recommendation in the sources as a record: drug, dose, unit, route, frequency, who it is for, care level, and an exact quote that passes the Phase 2 verifier.

## Tasks

### Task 1: Recommendation schema
- **What**: Define the record that a dose statement becomes.
- **Where**: `pycharak/schema.py`, `docs/schema.md`
- **How**: Fields: drug (normalised), salt and strength, dose as an exact number or range with its unit, per-kg flag, maximum dose, route, frequency, duration, population (age, weight band, pregnancy), condition, care level (PHC/CHC/district/tertiary), and quote. No floats anywhere; Task 6 turns every number into a whole number of a base unit for Lean.
- **Source**: R5

**Subtasks:**
- 1.1: Write the schema as dataclasses with validation.
- 1.2: Write 10 records by hand from 3 STWs to test that the schema fits real text.
- 1.3: Change the schema where those 10 did not fit, then freeze it.

### Task 2: Drug dictionary
- **What**: One name per medicine, with its synonyms, salts and combinations.
- **Where**: `data/drugs.json`, `tools/drugs.py`
- **How**: Start from the NLEM 2022 names, then add the names in the banned-combination lists and the AAM/PHC list. Map brand-like and spelling variants found in the STWs (paracetamol/acetaminophen, amoxycillin/amoxicillin). A combination is a set of ingredients, so "A + B" equals "B + A".
- **Source**: R5

**Subtasks:**
- 2.1: Extract the names from NLEM, the banned lists and the PHC list.
- 2.2: Add the variants found in STW text, each with the quote where it appears.
- 2.3: List any STW drug word not in the dictionary, and resolve each one by hand.

### Task 3: Model reading of dose statements
- **What**: Use a language model to turn each page into schema records.
- **Where**: `tools/read.py`, `prompts/read_dose.md`, `data/readings/`
- **How**: One call per page block group, with the block positions passed in. Leanvidhan's rule: the reading is not trusted. A record is kept only if its quote verifies and its numbers appear inside its quote. Store the model name and prompt hash with each record.
- **Source**: R5, R6

**Subtasks:**
- 3.1: Write the prompt with 3 worked examples from Task 1.2.
- 3.2: Run it on all pages and keep the raw output.
- 3.3: Reject records whose quote fails or whose numbers are not in the quote; count the rejects per document.

### Task 4: Second independent reading
- **What**: Read every page a second time with a different model and compare.
- **Where**: `tools/read.py --reader b`, `data/agree.json`
- **How**: Same as Leanvidhan's two-engine check. Where the two readings disagree on drug, dose, unit or population, the record goes to a person. Report the agreement rate.
- **Source**: R6, R7

**Subtasks:**
- 4.1: Run reader B with the same prompt and schema.
- 4.2: Match records across readers by quote location and compare field by field.
- 4.3: Write the disagreements to the review queue (Task 5) and publish the agreement rate.

### Task 5: Review queue
- **What**: A way for a person to accept, fix or reject a record while seeing its page.
- **Where**: `tools/review.py`, `data/reviewed.jsonl`
- **How**: A local HTML page from the static build: the page image with the quote highlighted, the record beside it, and three buttons. Decisions go to an append-only file with reviewer and date. No server.
- **Source**: R7

**Subtasks:**
- 5.1: Render each queued record with its page image and highlight.
- 5.2: Save decisions as JSON lines; a fix must still pass the quote verifier.
- 5.3: Review the first 50 queued records and time how long each takes, to plan the review hours.

### Task 6: Units, populations and Lean records
- **What**: Every dose in one integer unit, every population as exact intervals, and every record as a Lean value with its `cite`.
- **Where**: `pycharak/units.py`, `tools/gen_records.py`, generated `Charak/Records/<doc>.lean`
- **How**: Use whole numbers so Lean needs no Mathlib: doses in micrograms, weights in grams, ages in days, durations in days. Weight and age bands become intervals with closed or open ends taken from the words ("≥", "<", "to", "upto"). If the words do not say whether an end is closed, record that as unclear instead of guessing; that is itself a Phase 4 check. Each generated record carries the `cite` of its quote, so a record whose words are not on the page does not compile.
- **Source**: R2, R5

**Subtasks:**
- 6.1: List every band and unit pattern in the readings, and write the converters and interval parser.
- 6.2: Write `tools/gen_records.py`: one Lean `Record` per reviewed record, each with its `cite`.
- 6.3: Generate the NTEP adult DS-TB table and confirm the known 75 kg overlap comes out as two closed ends that both contain 75,000 g.

**Dropped (MoSCoW):** reading non-drug advice such as referral criteria (Could: later scope); a fine-tuned reader model (Won't: two general models plus a person are enough).
