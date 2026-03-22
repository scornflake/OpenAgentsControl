#!/usr/bin/env zsh
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

if ! command -v python3 >/dev/null 2>&1; then
  echo "ERROR: python3 not found on PATH." >&2
  exit 1
fi

echo "Creating venv with: python3 -m venv .venv"
python3 -m venv .venv

VENV_PY="$HERE/.venv/bin/python"
if [[ ! -x "$VENV_PY" ]]; then
  echo "ERROR: .venv was not created successfully." >&2
  exit 1
fi

echo "Upgrading pip..."
"$VENV_PY" -m pip install --upgrade pip
echo "Installing requirements.txt..."
if ! "$VENV_PY" -m pip install -r requirements.txt; then
  echo "" >&2
  echo "ERROR: pip install failed." >&2
  exit 1
fi

echo
echo "Requirements installed."
echo
echo "Activate:  source ./activate-venv.zsh"
echo "After activation, python and pip use the project venv (no path prefix needed)."
