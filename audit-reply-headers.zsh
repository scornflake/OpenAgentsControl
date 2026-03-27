#!/usr/bin/env zsh
# Reply-header audit: tickets with ticket.created_at in 2020 or later (UTC).
# Writes HTML + plain-text tails under server/data/processed/.
#
#   ./audit-reply-headers.zsh
#   ./audit-reply-headers.zsh --patterns on_wrote_medium
#
# Pass-through: any extra args are forwarded to the Python script (later flags win).
#
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
SERVER="$ROOT/server"
PY="${SERVER}/.venv/bin/python"
exec "$PY" "$SERVER/scripts/audit_reply_headers.py" \
  --ticket-since 2020-01-01 \
  --output-html "$SERVER/data/processed/reply_header_audit_2020plus.html" \
  --output-text "$SERVER/data/processed/reply_header_matches_2020plus.txt" \
  "$@"
