#!/usr/bin/env zsh
# Wrapper for: python -m training.zendesk ... (forwards all args; see docs/features/zendesk.md)
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
if [[ -x "$PY" ]]; then
  exec "$PY" -m training.zendesk "$@"
else
  exec python3 -m training.zendesk "$@"
fi
