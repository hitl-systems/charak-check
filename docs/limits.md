# What this project does and does not show

## What it shows

- Every quote in a finding is on the cited page of the cited file. Lean checks this byte by byte (`Charak.occurs`), and
  the file is pinned by its SHA-256 in `data/MANIFEST.json`.
- Within one dosing table, the weight arithmetic is right: an overlap is a weight two bands both claim, and a gap is a
  weight no band claims. Lean computes both (`Charak.Band`), with no assumed axioms (`tools/audit.sh`).
- The proofs are not empty: each one, slightly altered, is rejected (`tools/mutate.py`, `data/mutation.json`).

## What it does not show

- **Whether a dose is clinically right.** No doctor has reviewed the findings. A finding says what the text says, for
  example that two copies of one workflow give different doses. It never says which one is correct.
- **That the text was read correctly.** Two language models (`claude -p`, Sonnet and Haiku) turned pages into dose
  records independently. Only records both made are used, and each record's numbers must appear in its quote. That
  lowers reading errors but does not remove them. A person checks each finding before it counts as checked
  (`checks.json`); a third model's pre-check only orders that work and is always labelled as a model's.
- **Anything about pages the tools could not read.** Pages with under 20 words of text (scans, images) are listed in
  `data/thin_pages.txt` and are not read; there is no OCR.
- **Copy differences on pages with broken fonts.** Some PDFs, Volume IV most of all, extract symbols such as ">" as
  unrelated letters. Those pages are not compared (`tools/collate.py` prints how many).
- **Whether a drug is in stock.** The facility-wise list used is the 2016 National Health Mission list on
  aam.mohfw.gov.in, fetched without TLS verification (its certificate is self-signed; see `tls_unverified` in the
  manifest). States keep their own lists.
- **Matching of banned combinations to classes.** Old ban entries that describe a class ("fixed dose combination of X
  with any other drug") are kept as text and are not matched automatically.

## What is not in this repository

No PDFs and no page text. They are fetched from the government sites listed in `docs/sources.md` and checked against
their SHA-256. Quotes are at most 40 words (`pycharak/quote.py`).
