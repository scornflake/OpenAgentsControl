#!/usr/bin/env zsh
# Stage 3 helper — export unsloth-data.jsonl from a processed dataset folder.
# Reads dataset labels + tickets per export-unsloth-data (legacy answers.jsonl in older trees; prefer sharegpt-centric flows).
#
# Usage: ./3-export-unsloth-data.zsh <dataset-dir> (--answered|--unanswered) [extra export-unsloth-data args...]
# Example: ./3-export-unsloth-data.zsh data/datasets/openai-54mini --answered
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ $# -lt 1 ]]; then
  echo "Usage: ${0:t} <dataset-dir> (--answered|--unanswered) [export-unsloth-data args...]" >&2
  echo "Example: ${0:t} data/datasets/openai-54mini --answered" >&2
  exit 2
fi

ds_dir="$1"
shift

has_filter=0
for arg in "$@"; do
  [[ "$arg" == "--answered" || "$arg" == "--unanswered" ]] && has_filter=1
done
if [[ $has_filter -eq 0 ]]; then
  echo "${0:t}: specify --answered or --unanswered" >&2
  exit 2
fi

exec "$PY" -m training.data export-unsloth-data --dataset-dir "$ds_dir" --out "$ds_dir/unsloth-data.jsonl" "$@"
