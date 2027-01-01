#!/usr/bin/env bash
# Local gate. Optional: DATA_BOAR_REPO=/path/to/data-boar also runs the real end-to-end check.
set -euo pipefail
cd "$(dirname "$0")/.."
unset BOAR_BASE_URL BOAR_API_KEY BOAR_ALLOWED_SESSIONS
export PYTHONPATH=.
py="${PYTHON:-.venv/bin/python}"
"$py" -m pytest -q
"$py" test_protocol.py
"$py" evals/run_evals.py
"$py" evals/behaviour_evals.py
"$py" evals/policy_evals.py
if [[ -n "${DATA_BOAR_REPO:-}" ]]; then
  "$py" lab/e2e_real_boar.py "$DATA_BOAR_REPO"
else
  echo "SKIPPED: real Data Boar check (set DATA_BOAR_REPO)"
fi
echo "CHECK_ALL_EXIT=0"
