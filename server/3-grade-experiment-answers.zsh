#!/usr/bin/env zsh
# Stage 3 — LLM-assisted selection of the best agent answer per ticket.
# Runs after stage 2 (tickets.ndjson). See README and config/answer_selection.yaml.
#
# Usage:
#   ./3-grade-experiment-answers.zsh
#       Full run; forwards all args (same as 4-grade-experiment-answers.cmd).
#   ./3-grade-experiment-answers.zsh few [extra select-answers args...]
#       Small batch only (same as 4-grade-experiment-answers-few.cmd): adds
#       --limit N first, default N=5. Override: FEW_LIMIT=10 ./3-grade-experiment-answers.zsh few
#   Or full runner with explicit cap: ./3-grade-experiment-answers.zsh --limit 10
#
# Prerequisite: data/processed/tickets.ndjson (e.g. 2-zendesk-to-ndjson).
# Calls: python -m training.data select-answers
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ "${1:-}" == few ]]; then
  shift
  exec "$PY" -m training.data select-answers --limit "${FEW_LIMIT:-5}" "$@"
else
  exec "$PY" -m training.data select-answers "$@"
fi
