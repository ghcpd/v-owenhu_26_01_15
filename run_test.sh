#!/usr/bin/env bash
set -euo pipefail

TARGET_FILE=${1:-input.py}

if [ ! -d ".venv" ]; then
  ./setup.sh
fi

# shellcheck disable=SC1091
source .venv/bin/activate
python "$TARGET_FILE"
