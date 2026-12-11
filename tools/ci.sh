#!/usr/bin/env bash
# Every step, in order; stops at the first failure. Each phase adds its steps here.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/fetch.py
python3 tools/registry.py
python3 tools/sources_md.py
git diff --exit-code -- data/registry.json docs/sources.md || { echo "generated files are out of date: run tools/ci.sh and commit"; exit 1; }
lake build
bash tools/audit.sh
