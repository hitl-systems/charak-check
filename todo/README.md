# charak-check plan

## Requirements (from the request and the earlier agreed plan)

- R1: Build the project in github.com/hitl-systems/charak-check (public, empty at the start).
- R2: Follow Leanvidhan's method: sources with fingerprints, replay and checks in code, CI.
- R3: Use the sources already listed (255 URLs: ICMR STWs and guidelines, NLEM, banned combinations, PHC list, IMNCI, malaria, TB).
- R4: Check every quote exactly against the source page.
- R5: Extract drug, dose, unit, route, band and care level, then check: banned combinations, NLEM-deleted drugs, PHC stock, conflicts across documents, band gaps and overlaps, doses over the maximum.
- R6: Mutation-test the checker.
- R7: No doctors available; make no clinical claim. A person checks each published finding against the source pages.
- R8: Notify ICMR/MoHFW 2 to 4 weeks before publishing; then publish an article, site and dataset.
- R9: Respect the copyright notice on the STWs: short quotes with page references, lawyer check before launch.
- R10: Add a dose grader to the benchmark.
- R11: Beat Leanvidhan on value to users, fairly.
- R12: Full Lean, as Leanvidhan: quotes and every check proved in Lean 4 for all documents.

## Phases

1. Project Setup and Sources: a repo that re-downloads every source and fingerprints it.
2. Text and Provenance: page text, and a quote check that only passes on exact words.
3. Structured Reading: every dose statement as a verified record.
4. Checks Engine: list checks, dose arithmetic, conflicts, copy drift, mutation test.
5. Review and Disclosure: person check of findings, accuracy audit, letters to ICMR, legal check.
6. Publish and Use: site, drug pages, draft checker, dataset, dose grader, README and article.

## Where this beats Leanvidhan (R11)

| | Leanvidhan | charak-check |
|---|---|---|
| Who acts on a finding | researchers, journalists | prescribers, pharmacists, guideline authors |
| Sources compared | one text and its amendments | STWs vs programme guidance vs NLEM vs banned lists vs PHC list |
| Accuracy of readings | quotes only | quotes, plus a measured field error rate and two-model agreement |
| Daily use | explore and write a bill | a drug page with every official source, and a draft-table checker |
| Before publishing | none stated | findings sent to ICMR/MoHFW first |
| For AI builders | none | open dataset and a dose grader tied to an existing benchmark |
| Proofs | Lean 4: quotes, replay, models | Lean 4: quotes, every dose check, and the mutation catch rate |

What neither proves: that a model read the text correctly. That is measured instead (two-model agreement and a random audit), and stated in the limits.
