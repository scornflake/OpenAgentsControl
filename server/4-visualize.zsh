#!/usr/bin/env zsh
# Optional HTML report after stage 3 (not a substitute for 4-grade-*.cmd).
# Reads dataset JSONL + tickets (see visualize-experiment --help; legacy answers.jsonl paths still used in code).
# Run after 3-grade-experiment-answers when you want report.html.
#
# Usage: ./4-visualize.zsh <dataset-dir> [optional args for visualize-experiment...]
# Example: ./4-visualize.zsh data/datasets/baseline-qwen35
# Example: ./4-visualize.zsh data/datasets/baseline-qwen35 --no-metadata
#
# Calls: python -m training.data visualize-experiment --dataset-dir ...
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ -z "${1:-}" ]]; then
  echo "Usage: ${0:t} <dataset-dir> [optional args...]" >&2
  echo "Example: ${0:t} data/datasets/baseline-qwen35" >&2
  exit 1
fi

ds_dir="$1"
shift
exec "$PY" -m training.data visualize-experiment --dataset-dir "$ds_dir" "$@"
