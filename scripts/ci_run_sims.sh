#!/usr/bin/env bash
# Canonical simulation-test runner — used by CI (.github/workflows/sim-tests.yml) and locally.
# Pure stdlib Python (>=3.8): NO third-party dependencies, NO network access required.
# Runs the round-2 evidence chain in dependency order; sim9 is the verification gate
# (exits non-zero if any check FAILs).
set -euo pipefail
cd "$(dirname "$0")/.."

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
export AERO_SIM_OUT="$WORK/sim" AERO_FIG_OUT="$WORK/fig"
mkdir -p "$AERO_SIM_OUT" "$AERO_FIG_OUT"

PY="${PYTHON:-python3}"
echo "== python: $($PY --version)"
for s in sim5_packing sim6_tunnel_psychrometrics sim7_shape_optimization sim8_energy_ledger sim9_verification; do
  echo "== running $s"
  "$PY" "sim/$s.py" > "$WORK/$s.log" 2>&1 || { echo "FAILED: $s"; cat "$WORK/$s.log"; exit 1; }
done

# Gate assertions on the verification suite itself
grep -q "^TOTAL:" "$WORK/sim9_verification.log" || { echo "FAILED: sim9 did not print TOTAL"; exit 1; }
if grep -q "\*\*FAIL\*\*" "$WORK/sim9_verification.log"; then
  echo "FAILED: verification checks failed"; cat "$WORK/sim9_verification.log"; exit 1
fi
grep "^TOTAL:" "$WORK/sim9_verification.log"
grep "^FAILED:" "$WORK/sim9_verification.log"
echo "ALL SIMULATION TESTS PASSED"
