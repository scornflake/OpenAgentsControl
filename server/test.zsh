#!/usr/bin/env zsh
# Run training unit/integration tests without typing long python -m unittest paths.
#
# Usage (from server/):
#   ./test.zsh
#       → unittest discover training/tests (all test_*.py)
#   ./test.zsh training.tests.test_body_strip_tickets_ndjson
#   ./test.zsh training.tests.test_body_strip_tickets_ndjson -v
#   ./test.zsh discover -s training/tests -p 'test_*.py' -v
#
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ $# -eq 0 ]]; then
  exec "$PY" -m unittest discover -s training/tests -p 'test_*.py'
else
  exec "$PY" -m unittest "$@"
fi
