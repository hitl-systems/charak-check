# Phase 2: Text and Provenance

## Objective
Every page of every source as text, with a quote check that only passes when the exact words are on that page of that file.

## Tasks

### Task 1: Page text extraction
- **What**: Extract the text of each PDF page by page, in reading order.
- **Where**: `tools/extract.py`, `data/text/<sha256>.json`
- **How**: PyMuPDF text with the position of each block. STWs are one-page flowcharts (tested: about 1,200 to 1,500 words in each). So keep each block's position, because a dose in one flowchart box belongs to the condition in the box above it.
- **Source**: R4

**Subtasks:**
- 1.1: For each manifest entry, write the page number, block text, block position and font size.
- 1.2: Name the output by sha256, so a changed source gives a new file and never overwrites an old one.
- 1.3: Count pages with fewer than 20 words; those are scanned images and go to Task 2.

### Task 2: OCR fallback for image pages
- **What**: Read the pages that have no text layer.
- **Where**: `tools/ocr.py`
- **How**: Tesseract on those pages only (eng + hin). Mark these pages `ocr: true`. A quote from an OCR page gets a lower confidence and is always shown to a reviewer.
- **Source**: R4, R7

**Subtasks:**
- 2.1: Render each flagged page at 300 dpi.
- 2.2: Run OCR and store the result in the same format as Task 1, with the flag set.
- 2.3: Read 10 OCR pages by hand against the image and write down the character error rate.

### Task 3: Text normalisation
- **What**: One normal form for comparing text, without changing the stored original.
- **Where**: `pycharak/text.py`
- **How**: Unicode NFKC; join words broken at a line end; standardise the dash, multiplication and micro signs (µg vs mcg), and "mg/kg/day" spacing. Keep a map from each normalised position back to the original page, so every match points to the real words.
- **Source**: R4

**Subtasks:**
- 3.1: List the normalisation rules, each with one example from the corpus.
- 3.2: Write the function and the position map.
- 3.3: Check on 50 random blocks that each normalised position maps back to the same words.

### Task 4: Quote check in Lean
- **What**: A `cite` command that fails to compile unless the exact words are on that page of that file.
- **Where**: `Charak/Kernel/Text.lean`, `Charak/Kernel/Cite.lean`, `tools/gen_pages.py`, generated `Charak/Pages/<sha>.lean`
- **How**: As Leanvidhan's `cite`: page text becomes a Lean value, and a quote is checked by the kernel with `decide`. Leanvidhan reads text as one number in base 256 and proves once that cutting it is text editing; reuse that idea for "is this a substring". Page text is generated from the fetched PDFs at build time and never committed, which keeps the copyright stance in Phase 1 Task 5. Python keeps a quick exact-match filter only to throw out bad model readings early; Lean is the authority.
- **Source**: R2, R4

**Subtasks:**
- 4.1: Write `tools/gen_pages.py`, which turns `data/text/*.json` (normalised) into one Lean file per document, with the sha256 and page numbers.
- 4.2: Write the substring check, the proof that it means "these bytes occur here", and the `cite` command.
- 4.3: Test 20 true quotes (compile) and 20 near misses (one letter changed, wrong page, wrong file; each must fail), and time the build on all ~250 documents.

### Task 5: Copy comparison across the editions
- **What**: Compare each copy of a workflow with its other copies (topic PDF, specialty "All" PDF, volume PDF, mirror).
- **Where**: `tools/collate.py`, `data/collation.json`
- **How**: For each group in the registry, align the normalised text and record every difference in a number, unit, drug or dose. This is Leanvidhan's "the official edition has mistakes" check: two official copies that differ is a finding in itself.
- **Source**: R4, R5

**Subtasks:**
- 5.1: Align copies with a word-level diff.
- 5.2: Keep only differences that touch a number, unit or drug name.
- 5.3: Open each of the first 20 differences in both PDFs and confirm it is real and not an extraction error.

### Task 6: Document dates and supersession
- **What**: Know which document is current for each topic.
- **Where**: `data/registry.json` (adds `supersedes` and `current`)
- **How**: From the dates in Phase 1 Task 4, and file names marked "updated" or "-new". When two documents give different doses, the checks need to know which one a doctor would find today.
- **Source**: R4, R5

**Subtasks:**
- 6.1: List topics with more than one version, for example nephrology's "updated" PDFs.
- 6.2: Mark which version is current and the evidence for it.
- 6.3: Flag documents where the ICMR page still links an old version.

**Dropped (MoSCoW):** layout-aware table extraction with Camelot (Could: block positions cover the flowcharts); Hindi translations of the STWs (Won't: none in the sources).
