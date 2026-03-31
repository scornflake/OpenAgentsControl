#!/usr/bin/env zsh
# Stage 3 — LLM-assisted selection of the best agent answer per ticket (Phase 2).
# Runs after stage 2 (tickets.ndjson). See README and configuration.yaml.
#
# Usage (from server/):
#   ./3-grade-experiment-answers.zsh <configuration.yaml> [select-answers args...]
#       First argument is required: path to dataset config (passed as --config).
#   ./3-grade-experiment-answers.zsh few <configuration.yaml> [extra args...]
#       Small batch: inserts --limit after --config (default N=5).
#       Override: FEW_LIMIT=10 ./3-grade-experiment-answers.zsh few config/configuration.yaml
#   ./3-grade-experiment-answers.zsh --clean [--yes] <configuration.yaml> [extra args...]
#       Deletes prior stage-3 outputs then runs select-answers (see --help).
#   ./3-grade-experiment-answers.zsh --clean-only [--yes] <configuration.yaml> [extra args...]
#       Deletes prior stage-3 outputs only (no LLM). Use --yes to skip confirmation.
#
# With no arguments the script exits with status 1 (config is mandatory).
#
# Prerequisite: data/datasets/tickets.ndjson (e.g. 2-zendesk-to-ndjson).
# Primary output: chatml.jsonl (+ stage_2_audit.jsonl) under the experiment dir (see DATA_FORMAT.md).
# Calls: python -m training.data select-answers --config <yaml> ...
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3
PROG="$0"

usage() {
  echo "usage: $PROG <configuration.yaml> [select-answers args...]" >&2
  echo "       $PROG few <configuration.yaml> [select-answers args...]" >&2
  echo "       $PROG --clean [--yes] <configuration.yaml> [select-answers args...]" >&2
  echo "       $PROG --clean-only [--yes] <configuration.yaml> [select-answers args...]" >&2
  echo "example: $PROG config/configuration.yaml" >&2
  echo "example: $PROG data/datasets/qwen3.5/configuration.yaml --dry-run" >&2
  echo "example: FEW_LIMIT=10 $PROG few config/configuration.yaml" >&2
  echo "example: $PROG --clean --yes config/configuration.yaml" >&2
  exit 1
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  exec "$PY" -m training.data select-answers --help
fi

if [[ $# -eq 0 ]]; then
  echo "$PROG: missing required configuration.yaml path." >&2
  usage
fi

CLEAN=false
CLEAN_ONLY=false
YES=false
FILTERED_ARGS=()
for arg in "$@"; do
  case "$arg" in
    --clean) CLEAN=true ;;
    --clean-only) CLEAN_ONLY=true ;;
    --yes) YES=true ;;
    *) FILTERED_ARGS+=("$arg") ;;
  esac
done
set -- "${FILTERED_ARGS[@]}"

FEW_MODE=false
if [[ "${1:-}" == few ]]; then
  shift
  if [[ $# -eq 0 ]]; then
    echo "$PROG: few mode requires <configuration.yaml> after 'few'." >&2
    usage
  fi
  CONFIG="$1"
  shift
  FEW_MODE=true
else
  CONFIG="$1"
  shift
fi

if [[ ! -f "$CONFIG" ]]; then
  echo "$PROG: config file not found: $CONFIG" >&2
  exit 1
fi

CMD=( "$PY" -m training.data select-answers )
if $CLEAN_ONLY; then
  CMD+=( --clean-only )
elif $CLEAN; then
  CMD+=( --clean )
fi
if $YES; then
  CMD+=( --yes )
fi
CMD+=( --config "$CONFIG" )
if $FEW_MODE; then
  CMD+=( --limit "${FEW_LIMIT:-5}" )
fi
CMD+=( "$@" )

exec "${CMD[@]}"
