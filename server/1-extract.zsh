#!/usr/bin/env zsh
# Stage 1 — Zendesk pull: no args (or non-numeric first arg) = --next-one;
# first arg a positive integer = --limit N. Extra args are forwarded (e.g. --no-progress).
# Pipeline order: 1-extract → … → 5-export-sft → 6-train-sft → 7-export-gguf → 8-export-merged (optional) → 9-chat (optional). See docs/features/zendesk.md
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ -n "${1:-}" && "$1" == <-> ]]; then
  n="$1"
  shift
  exec "$PY" -m training.zendesk pull --limit "$n" "$@"
else
  exec "$PY" -m training.zendesk pull --next-one "$@"
fi
