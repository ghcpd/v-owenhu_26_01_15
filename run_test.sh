#!/usr/bin/env bash
set -euo pipefail
VENV_DIR=${VENV_DIR:-.venv}
REQS=${REQS:-requirements.txt}
# shellcheck disable=SC1091
if [[ -d "$VENV_DIR" ]]; then
  source "$VENV_DIR"/bin/activate
else
  python3 -m venv "$VENV_DIR"
  source "$VENV_DIR"/bin/activate
fi
pip install --no-cache-dir -r "$REQS"
mkdir -p local_data logs
if [[ -z "${SETUP_ONLY:-}" ]]; then
  python input.py
fi
