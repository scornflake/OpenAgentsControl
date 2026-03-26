#!/usr/bin/env zsh
# Convenience wrapper: same as server/test.zsh (run from repo root).
#
#   ./test.zsh
#   ./test.zsh training.tests.test_body_strip_tickets_ndjson -v
#
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
exec "$ROOT/server/test.zsh" "$@"
