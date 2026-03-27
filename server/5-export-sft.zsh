#!/usr/bin/env zsh
# Stage 5 — export generic SFT JSONL from a processed dataset (post–stage 3).
# Joins tickets NDJSON + answers.jsonl; writes approach-neutral train/val/test JSONL under <dataset-dir>/sft/.
#
# Prerequisite: stage 3 completed for the experiment (answers.jsonl).
# Calls: python -m training.data export-sft
# Docs: README.md, docs/features/zendesk.md
#
# Usage: ./5-export-sft.zsh <dataset-dir> [extra export-sft args...]
# Example: ./5-export-sft.zsh data/processed/baseline-qwen35-s --answered-only --split temporal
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

has_answered_only=0
for arg in "$@"; do
  if [[ "$arg" == "--answered-only" ]]; then
    has_answered_only=1
    break
  fi
done

if (( has_answered_only == 0 )); then
  echo "${0:t}: --answered-only is NOT set." >&2
  echo "  This includes answered=false rows (escalation-style targets) in SFT export." >&2
  if [[ ! -t 0 ]]; then
    echo "  Non-interactive shell detected; aborting. Re-run with --answered-only to continue." >&2
    exit 2
  fi
  printf "Continue without --answered-only? [y/N]: " >&2
  read -r reply
  case "${reply:l}" in
    y|yes) ;;
    *)
      echo "Aborted. Re-run with --answered-only (recommended)." >&2
      exit 2
      ;;
  esac
fi

exec "$PY" -m training.data export-sft --dataset-dir "$ds_dir" --base-dir "$HERE" "$@"
