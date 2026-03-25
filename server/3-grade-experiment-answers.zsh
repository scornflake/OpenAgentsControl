#!/usr/bin/env zsh
# Stage 3 — LLM-assisted selection of the best agent answer per ticket.
# Runs after stage 2 (tickets.ndjson). See README and config/answer_selection.yaml.
#
# Usage (from server/):
#   ./3-grade-experiment-answers.zsh <answer_selection_config.yaml> [select-answers args...]
#       First argument is required: path to answer-selection YAML (passed as --config).
#   ./3-grade-experiment-answers.zsh few <answer_selection_config.yaml> [extra args...]
#       Small batch: inserts --limit after --config (default N=5).
#       Override: FEW_LIMIT=10 ./3-grade-experiment-answers.zsh few config/answer_selection.yaml
#
# With no arguments the script exits with status 1 (config is mandatory).
#
# Prerequisite: data/processed/tickets.ndjson (e.g. 2-zendesk-to-ndjson).
# Calls: python -m training.data select-answers --config <yaml> ...
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3
# zsh: $0 inside a function is the function name; keep the script path for messages.
PROG="$0"

usage() {
  echo "usage: $PROG <answer_selection_config.yaml> [select-answers args...]" >&2
  echo "       $PROG few <answer_selection_config.yaml> [select-answers args...]" >&2
  echo "example: $PROG config/answer_selection.yaml" >&2
  echo "example: $PROG data/processed/qwen3.5/answer_selection.yaml --dry-run" >&2
  echo "example: FEW_LIMIT=10 $PROG few config/answer_selection.yaml" >&2
  exit 1
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  exec "$PY" -m training.data select-answers --help
fi

if [[ $# -eq 0 ]]; then
  echo "$PROG: missing required answer-selection config path (first argument)." >&2
  usage
fi

if [[ "${1:-}" == few ]]; then
  shift
  if [[ $# -eq 0 ]]; then
    echo "$PROG: few mode requires <answer_selection_config.yaml> after 'few'." >&2
    usage
  fi
  CONFIG="$1"
  shift
  if [[ ! -f "$CONFIG" ]]; then
    echo "$PROG: config file not found: $CONFIG" >&2
    exit 1
  fi
  exec "$PY" -m training.data select-answers --config "$CONFIG" --limit "${FEW_LIMIT:-5}" "$@"
else
  CONFIG="$1"
  shift
  if [[ ! -f "$CONFIG" ]]; then
    echo "$PROG: config file not found: $CONFIG" >&2
    exit 1
  fi
  exec "$PY" -m training.data select-answers --config "$CONFIG" "$@"
fi
