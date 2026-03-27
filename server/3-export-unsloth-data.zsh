#!/usr/bin/env zsh
# Stage 3 helper — export unsloth-data.jsonl from a processed dataset folder.
# Reads <dataset-dir>/answers.jsonl + frozen answer_selection.yaml input tickets path.
#
# Usage: ./3-export-unsloth-data.zsh <dataset-dir> [extra export-unsloth-data args...]
# Example: ./3-export-unsloth-data.zsh data/processed/openai-54mini
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ $# -lt 1 ]]; then
  echo "Usage: ${0:t} <dataset-dir> [export-unsloth-data args...]" >&2
  echo "Example: ${0:t} data/processed/openai-54mini" >&2
  exit 2
fi

ds_dir="$1"
shift

exec "$PY" -m training.data export-unsloth-data --dataset-dir "$ds_dir" --out "$ds_dir/unsloth-data.jsonl" "$@"
