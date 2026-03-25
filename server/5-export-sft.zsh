#!/usr/bin/env zsh
# Stage 5 — export SFT messages JSONL from a processed dataset (post–stage 3).
# Joins tickets NDJSON + answers.jsonl; writes train/val/test JSONL under <dataset-dir>/sft/.
#
# Prerequisite: stage 3 completed for the experiment (answers.jsonl).
# Calls: python -m training.data export-sft
# Docs: README.md, docs/features/zendesk.md
#
# Usage: ./5-export-sft.zsh <dataset-dir> [extra export-sft args...]
# Example: ./5-export-sft.zsh data/processed/baseline-qwen35-s --split temporal
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ $# -lt 1 ]]; then
  echo "Usage: ${0:t} <dataset-dir> [export-sft args...]" >&2
  echo "Example: ${0:t} data/processed/baseline-qwen35-s --split temporal" >&2
  exit 2
fi

ds_dir="$1"
shift

exec "$PY" -m training.data export-sft --dataset-dir "$ds_dir" --base-dir "$HERE" "$@"
