#!/usr/bin/env zsh
# Stage 2 — raw per-ticket JSON under data/raw_zendesk -> NDJSON (see docs/features/zendesk.md)
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3
exec "$PY" -m training.zendesk to-ndjson "$@"
