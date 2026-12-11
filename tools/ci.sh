#!/usr/bin/env bash
# Every step, in order; stops at the first failure. The model readings (tools/read.py) and the model pre-check
# (tools/precheck.py) need `claude` and are not rerun here: their outputs are committed and everything after them is.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/fetch.py
python3 tools/registry.py
python3 tools/sources_md.py
python3 tools/extract.py
python3 tools/collate.py
python3 tools/lists.py
python3 tools/agree.py
lake build Charak charak
python3 tools/check.py
python3 tools/report.py
git diff --exit-code -- data/registry.json docs/sources.md data/lists data/records.jsonl data/findings.json docs/findings.md \
  || { echo "generated files are out of date: run tools/ci.sh and commit"; exit 1; }
python3 tools/gen_proofs.py
lake build Charak.Gen.Findings
bash tools/audit.sh
node tools/agree.mjs
python3 tools/mutate.py
