#!/usr/bin/env zsh
# Drop rows from <dataset-dir>/answers.jsonl whose ticket_id is missing from tickets NDJSON.
# Resolves tickets path from frozen answer_selection.yaml ``input`` (same as export-unsloth-data).
#
# Usage: ./3-strip-dropped-answers.zsh <dataset-dir> [extra strip-dropped-answers args...]
# Example: ./3-strip-dropped-answers.zsh data/processed/openai-54mini
# Example (dry run): ./3-strip-dropped-answers.zsh data/processed/openai-54mini --dry-run
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ $# -lt 1 ]]; then
  echo "Usage: ${0:t} <dataset-dir> [strip-dropped-answers args...]" >&2
  echo "Example: ${0:t} data/processed/openai-54mini" >&2
  exit 2
fi

ds_dir="$1"
shift

exec "$PY" -m training.data strip-dropped-answers --dataset-dir "$ds_dir" "$@"
