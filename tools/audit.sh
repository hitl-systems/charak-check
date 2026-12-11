#!/usr/bin/env bash
# Nothing assumed: no sorry, no native code in proofs, no new axioms. Adapted from Leanvidhan's tools/audit.sh (Apache 2.0).
set -euo pipefail
cd "$(dirname "$0")/.."
bad=$(grep -rnE '\bsorry\b|native_decide|^axiom |@\[extern' Charak.lean $(ls -d Charak 2>/dev/null) || true)
[ -z "$bad" ] || { echo "$bad"; exit 1; }
out=$(lake env lean Audit.lean; [ ! -f Charak/Gen/Axioms.lean ] || lake env lean Charak/Gen/Axioms.lean)
echo "$out"
extra=$(echo "$out" | tr '\n' ' ' | grep -oE '\[[^]]*\]' | tr -d '[] ' | tr ',' '\n' | sort -u | grep -vE '^(propext|Classical.choice|Quot.sound|)$' || true)
[ -z "$extra" ] || { echo "unexpected axioms: $extra"; exit 1; }
echo "audit passed"
