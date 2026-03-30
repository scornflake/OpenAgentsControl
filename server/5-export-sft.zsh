#!/usr/bin/env zsh
# Stage 5 — export SFT JSONL (HF chat messages) from a processed dataset (post–ingest).
# Reads sharegpt.jsonl + tickets NDJSON; filters/splits into train/val/test under <dataset-dir>/sft/.
#
# Prerequisite: sharegpt.jsonl present (e.g. after select-answers / ingest Phase 2).
# Calls: python -m training.data export-sft
# Docs: README.md, docs/training/DATA_FORMAT.md
#
# Usage: ./5-export-sft.zsh <dataset-dir> [extra export-sft args...]
# Example: ./5-export-sft.zsh data/datasets/baseline-qwen35-s --split temporal
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ $# -lt 1 ]]; then
  echo "Usage: ${0:t} <dataset-dir> [export-sft args...]" >&2
  echo "Example: ${0:t} data/datasets/baseline-qwen35-s --split temporal" >&2
  exit 2
fi

ds_dir="$1"
shift

has_trainable_only=0
for arg in "$@"; do
  if [[ "$arg" == "--trainable-only" ]]; then
    has_trainable_only=1
    break
  fi
done

if (( has_trainable_only == 0 )); then
  echo "${0:t}: defaulting to --trainable-only." >&2
  exec "$PY" -m training.data export-sft --dataset-dir "$ds_dir" --base-dir "$HERE" --trainable-only "$@"
fi

exec "$PY" -m training.data export-sft --dataset-dir "$ds_dir" --base-dir "$HERE" "$@"
