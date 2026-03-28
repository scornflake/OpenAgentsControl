#!/usr/bin/env zsh
# Platinum evaluation editor (FastAPI + Tailwind UI).
# Curates rows in data/evaluations/platinum/platinum.jsonl (under this directory).
# Default URL: http://127.0.0.1:8765
#
# Usage (from server/): ./platinum-editor.zsh
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3
exec "$PY" -m training.eval.platinum_ui "$@"
