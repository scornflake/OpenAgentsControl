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
#   ./3-grade-experiment-answers.zsh --clean <answer_selection_config.yaml> [extra args...]
#       Delete answers.jsonl and the sft/ folder for the experiment (prompts for confirmation),
#       then proceed with grading. Combine with few: --clean few <config>.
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
  echo "       $PROG --clean <answer_selection_config.yaml> [select-answers args...]" >&2
  echo "example: $PROG config/answer_selection.yaml" >&2
  echo "example: $PROG data/processed/qwen3.5/answer_selection.yaml --dry-run" >&2
  echo "example: FEW_LIMIT=10 $PROG few config/answer_selection.yaml" >&2
  echo "example: $PROG --clean config/answer_selection.yaml" >&2
  exit 1
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  exec "$PY" -m training.data select-answers --help
fi

if [[ $# -eq 0 ]]; then
  echo "$PROG: missing required answer-selection config path (first argument)." >&2
  usage
fi

# Strip --clean from the argument list; handle it before exec-ing Python.
CLEAN=false
FILTERED_ARGS=()
for arg in "$@"; do
  if [[ "$arg" == "--clean" ]]; then
    CLEAN=true
  else
    FILTERED_ARGS+=("$arg")
  fi
done
set -- "${FILTERED_ARGS[@]}"

FEW_MODE=false
if [[ "${1:-}" == few ]]; then
  shift
  if [[ $# -eq 0 ]]; then
    echo "$PROG: few mode requires <answer_selection_config.yaml> after 'few'." >&2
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

if $CLEAN; then
  EXP_NAME=$("$PY" -c "
import yaml, sys
try:
    cfg = yaml.safe_load(open('$CONFIG', encoding='utf-8'))
    print(cfg.get('experiment', ''))
except Exception as e:
    print('', end='')
" 2>/dev/null) || true

  if [[ -z "$EXP_NAME" ]]; then
    echo "$PROG: --clean: could not read 'experiment' key from $CONFIG" >&2
    exit 1
  fi

  DATASET_DIR="data/processed/$EXP_NAME"
  ANSWERS_FILE="$DATASET_DIR/answers.jsonl"
  SFT_DIR="$DATASET_DIR/sft"

  TO_DELETE=()
  [[ -f "$ANSWERS_FILE" ]] && TO_DELETE+=("$ANSWERS_FILE")
  [[ -d "$SFT_DIR" ]] && TO_DELETE+=("$SFT_DIR/")

  if [[ ${#TO_DELETE[@]} -eq 0 ]]; then
    echo "$PROG: nothing to clean for experiment '$EXP_NAME' (answers.jsonl and sft/ not found)."
  else
    echo "The following will be permanently deleted for experiment '$EXP_NAME':"
    for item in "${TO_DELETE[@]}"; do
      echo "  $item"
    done
    printf "Proceed? [y/N] "
    read -r CONFIRM
    if [[ "${CONFIRM:-}" != [Yy] ]]; then
      echo "Aborted."
      exit 0
    fi
    [[ -f "$ANSWERS_FILE" ]] && { rm "$ANSWERS_FILE"; echo "  Deleted: $ANSWERS_FILE"; }
    [[ -d "$SFT_DIR" ]] && { rm -rf "$SFT_DIR"; echo "  Deleted: $SFT_DIR/"; }
    echo "$PROG: clean complete."
  fi
fi

if $FEW_MODE; then
  exec "$PY" -m training.data select-answers --config "$CONFIG" --limit "${FEW_LIMIT:-5}" "$@"
else
  exec "$PY" -m training.data select-answers --config "$CONFIG" "$@"
fi
