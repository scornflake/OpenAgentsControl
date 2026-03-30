#!/usr/bin/env zsh
# Stage 4 — compare two processed datasets (sharegpt / audit metrics; see compare-processed --help).
#
# Usage:
#   ./4-compare-processed.zsh <left-dataset-dir> <right-dataset-dir> [optional compare-processed args...]
# Example:
#   ./4-compare-processed.zsh data/datasets/openai-4o data/datasets/openai-54mini
#
# Calls:
#   python -m training.data compare-processed --left-dir ... --right-dir ...
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ -z "${1:-}" || -z "${2:-}" ]]; then
  echo "Usage: ${0:t} <left-dataset-dir> <right-dataset-dir> [optional args...]" >&2
  echo "Example: ${0:t} data/datasets/openai-4o data/datasets/openai-54mini" >&2
  exit 1
fi

left_dir="$1"
right_dir="$2"
shift 2

exec "$PY" -m training.data compare-processed --left-dir "$left_dir" --right-dir "$right_dir" "$@"
