# Phase 5: Review and Disclosure

## Objective
Every finding that will be published has been checked by a person against both source pages, stated as a fact about the text, and sent to the issuing body before release.

## Tasks

### Task 1: Person check of every published finding
- **What**: A person confirms each finding is true of the text: the words are there, and the check's reading of them is right.
- **Where**: `data/reviewed_findings.jsonl`, `docs/wording.md`
- **How**: Use the Phase 3 review page with both PDFs open. No clinical review and no claim of harm: each finding states only what the text says ("the 65 to 75 kg and 75 kg and above bands both include 75 kg"), never whether it matters to a patient. Leanvidhan makes the same choice in its Limits.
- **Source**: R7

**Subtasks:**
- 1.1: Write the wording rules: fact about the text only, both quotes, no words like "dangerous" or "wrong dose".
- 1.2: Check every finding that will be published against both source pages.
- 1.3: Check a 20% sample a second time on a later day, and publish how often the two passes agree.

### Task 2: Random audit of the readings
- **What**: Measure how accurate the structured records are, not just the findings.
- **Where**: `data/audit_sample.json`, `docs/accuracy.md`
- **How**: Pick 200 records at random, stratified by source. A person checks each field against the page. Publish the field-level error rate with a confidence interval.
- **Source**: R7

**Subtasks:**
- 2.1: Draw the sample with a fixed seed recorded in the file.
- 2.2: Check the sample in the review page.
- 2.3: Write the error rate per field and per source into `docs/accuracy.md`.

### Task 3: Findings write-up
- **What**: The list of findings in plain words, with counts and page references.
- **Where**: `docs/findings.md`, `data/findings.json`
- **How**: Group by kind: banned or dropped drugs still recommended, dose bands with gaps or overlaps, doses over the maximum, documents that disagree, official copies that differ. Each item gives both quotes, page numbers and the finding kind. Generated from the data, so the counts can never drift from it.
- **Source**: R5, R8

**Subtasks:**
- 3.1: Write `tools/report.py`, which builds the document from the reviewed findings.
- 3.2: Write the short opening for each kind of finding.
- 3.3: Re-count every number in the text from the data.

### Task 4: Responsible disclosure
- **What**: Send the findings to ICMR's STW team and the programme divisions before publishing.
- **Where**: `docs/disclosure.md` (log of what was sent and when)
- **How**: Email stw-hq@icmr.gov.in (from the STW site) and the relevant programme division with the findings for their documents. Wait 2 to 4 weeks. Publish their replies and any fixes. The user sends these emails, not the tool.
- **Source**: R8

**Subtasks:**
- 4.1: Draft one letter per body, listing only their documents' findings.
- 4.2: The user sends them; log the date sent.
- 4.3: Log each reply and update the findings that were fixed or disputed.

### Task 5: Legal check before release
- **What**: A lawyer confirms the quoting and naming are within the law.
- **Where**: `docs/legal.md`
- **How**: Show a lawyer the quote length cap, the fair dealing basis (s.52(1)(a)), that no PDFs are republished, and the wording of the findings. Record the advice and any changes.
- **Source**: R9

**Subtasks:**
- 5.1: Prepare a 1-page summary and 5 sample findings.
- 5.2: Get the review.
- 5.3: Apply the changes and record them.

### Task 6: Limits page
- **What**: State plainly what the project does and does not show.
- **Where**: `docs/limits.md`, README section
- **How**: As in Leanvidhan's Limits: readings are by models and checked by people only on a sample; a finding is about the text, not about clinical practice; not medical advice; the official text is the PDF at its URL.
- **Source**: R9

**Subtasks:**
- 6.1: List each limit, with its measured number where one exists (error rate, agreement).
- 6.2: Link each limit from the finding kinds it affects.
- 6.3: State plainly that no doctor has reviewed the findings.

**Dropped (MoSCoW):** a public comments board on each finding (Could: GitHub issues do this); an ethics committee submission (Won't: no patient data is used).
