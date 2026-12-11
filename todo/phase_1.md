# Phase 1: Project Setup and Sources

## Objective
A runnable repo that downloads every source again from its official address and records a fingerprint for each file.

## Tasks

### Task 1: Repo layout, Lean and Python
- **What**: Create the folder layout, the Lean 4 project and the Python dependencies.
- **Where**: `lean-toolchain`, `lakefile.toml`, `Charak.lean`, `Charak/`, `pyproject.toml`, `tools/`, `data/`, `site/`, `docs/`
- **How**: Lean 4 with no Mathlib, as Leanvidhan does, so a full build takes minutes. Lean is the one engine for quotes and checks. Python only fetches, extracts text, runs the model readings, generates Lean from `data/`, and builds the site. Python 3.11+ with `pymupdf`.
- **Source**: R1, R2

**Subtasks:**
- 1.1: Pin the Lean version in `lean-toolchain` and set up `lakefile.toml` with `Charak` as the library and `charak` as an executable.
- 1.2: Write `pyproject.toml` (`pymupdf` pinned), `.gitignore` (`data/raw/`, `data/text/` and the generated page-text Lean are not committed), and the folders.
- 1.3: Confirm `lake build` and `pip install -e .` both work from a clean clone.

### Task 2: Move the source lists and fetcher into the repo
- **What**: Bring `sources/*_urls.txt` and `tools/fetch.py` over from `/home/takes/Code/26/hsys/guideline-audit`.
- **Where**: `sources/`, `tools/fetch.py`
- **How**: Copy, don't move: the old folder holds 255 URLs and the download in progress. Keep the fetcher's behaviour: skip what is already fetched, record url, path, sha256, bytes, content type and whether the file starts with `%PDF-`.
- **Source**: R3

**Subtasks:**
- 2.1: Copy the 4 URL lists and `fetch.py`, and point `ROOT` at the repo.
- 2.2: Add a retry with backoff for `IncompleteRead` (the hemodialysis PDF failed this way), and print progress as it goes (stdout is currently buffered).
- 2.3: Run it and confirm all 255 URLs are in `data/MANIFEST.json`, with every failure listed.

### Task 3: Complete the source set
- **What**: Add the sources the checks need that are not queued yet.
- **Where**: `sources/national_lists_urls.txt`, `sources/programmes_urls.txt`
- **How**: Use TinySearch to find the official URL of each. Add: the Jun 2026 notice banning 16 combination drugs (PIB PRID 2275595 names it), the 2023 notice banning 14, the NTEP DS-TB adult and paediatric dosing tables (ntep.in node 770), and the NPPA therapeutic-category ceiling-price lists (nppa.gov.in/therapeuticcategorywiseceilingpricelist). Leave out MoHFW STGs 2017, NSQ alerts and Jan Aushadhi prices (see dropped list).
- **Source**: R3, R5

**Subtasks:**
- 3.1: Find each official PDF URL by search; never take a URL from a third-party mirror.
- 3.2: Append them to the lists and re-run `fetch.py`.
- 3.3: Check that each new file is a PDF and open its first page to confirm it is the right document.

### Task 4: Source registry
- **What**: One record per document: title, publisher, specialty, volume, date or version, and the URLs that serve the same document.
- **Where**: `data/registry.json`, `tools/registry.py`
- **How**: Build it from the URL lists and the first page of each PDF. Group the copies of one workflow: the single-topic PDF, the specialty "All" PDF, the volume PDF and the stw.icmr.org.in mirror. Phase 4 compares these copies.
- **Source**: R3, R4

**Subtasks:**
- 4.1: Define the record fields in `pycharak/registry.py`.
- 4.2: Fill title and specialty from the ICMR page's tables (already fetched), and the date from the PDF metadata or footer.
- 4.3: List every document with no date or no group, and fix them by hand.

### Task 5: Copyright stance and licence
- **What**: State what the repo republishes and why it may.
- **Where**: `NOTICE`, `LICENSE`, `docs/sources.md`
- **How**: STW PDFs say no part may be reproduced without permission. So: do not commit the PDFs or their page text (only URL plus sha256; the page-text Lean is generated at build time from the fetched PDFs); publish short quotes with page references for criticism and review under Copyright Act 1957 s.52(1)(a). Code under Apache 2.0. A lawyer checks this before launch (Phase 5).
- **Source**: R9

**Subtasks:**
- 5.1: Write `NOTICE`: the guidance belongs to DHR/ICMR/MoHFW, and this is not an official text or medical advice.
- 5.2: Set a maximum quote length in `pycharak/quote.py` and have the build fail if any published quote is longer.
- 5.3: Generate `docs/sources.md` from the manifest: each file's address and fingerprint.

### Task 6: Continuous checks
- **What**: CI that fetches the sources, generates the Lean, builds it, and fails on any broken quote, failed theorem or banned shortcut.
- **Where**: `.github/workflows/check.yml`, `tools/audit.sh`, `tools/ci.sh`
- **How**: GitHub Actions on push. Restore `data/raw/` from a cache keyed on the manifest hash, run extraction and generation, then `lake build`. `tools/audit.sh` fails on any `sorry` or `native_decide` and on any axiom beyond Lean's standard three, the same audit as Leanvidhan's.
- **Source**: R2, R6

**Subtasks:**
- 6.1: Write the workflow: install elan and Python, restore the cache, run `tools/ci.sh`.
- 6.2: Write `tools/audit.sh` using `#print axioms` on the top-level theorems.
- 6.3: Push a deliberately wrong quote on a branch and confirm the Lean build fails.

**Dropped (MoSCoW):** MoHFW 2017 STGs from the Clinical Establishments site (Could: older and superseded in many topics); a Docker image (Won't: pip is enough).
