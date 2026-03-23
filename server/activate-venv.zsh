#!/usr/bin/env zsh
# Must be sourced:  source ./activate-venv.zsh
emulate -L zsh
local _root="${0:A:h}"
if [[ ! -f "$_root/.venv/bin/activate" ]]; then
  echo "No .venv found. Run ./setup-venv.zsh first." >&2
  return 1 2>/dev/null || exit 1
fi
source "$_root/.venv/bin/activate"
unset _root
echo "Virtual environment active in this shell."
