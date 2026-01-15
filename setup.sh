#!/usr/bin/env bash
set -euo pipefail
PYTHON_BIN=${PYTHON_BIN:-python3}
VENV_DIR=${VENV_DIR:-.venv}
REQS=${REQS:-requirements.txt}
$PYTHON_BIN -m venv "$VENV_DIR"
# shellcheck disable=SC1091
source "$VENV_DIR"/bin/activate
pip install --no-cache-dir -r "$REQS"
mkdir -p logs local_data
printf '\nSetup complete (venv=%s, reqs=%s).\n' "$VENV_DIR" "$REQS"
