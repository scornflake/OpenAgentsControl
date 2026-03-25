#!/usr/bin/env zsh
# Stage 9 — Interactive chat in WSL2 (or any local shell) with a model under an experiment’s artifacts/.
# Loads `sft/export_manifest.json` from the prepared dataset (stage 5) so system + user prompts match training (Approach A or B).
# The <experiment> argument is passed to Python: short name (e.g. baseline-qwen35-s), path to
# data/experiments/<name>, path to the experiment directory, or an explicit .../artifacts path.
# Picks merged-hf/, hf-sharded/, or gguf/*.gguf under that artifacts directory.
#
# HF (merged-hf / hf-sharded): Transformers REPL in Python (4-bit load when possible).
# GGUF: exec llama-cli -m <file> -cnv — manifest-aligned prompts are HF-only; see chat_local.py.
#
# Usage: ./9-chat.zsh <experiment> [python -m training.train chat args...]
# Example: ./9-chat.zsh baseline-qwen35-s
# Example: ./9-chat.zsh data/experiments/baseline-qwen35-s
# Example: ./9-chat.zsh baseline-qwen35-s --max-new-tokens 256
# Example: ./9-chat.zsh baseline-qwen35-s -- --ngl 99
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ $# -lt 1 ]]; then
  echo "Usage: ${0:t} <experiment> [python -m training.train chat args...]" >&2
  echo "Example: ${0:t} baseline-qwen35-s  or  ${0:t} data/experiments/baseline-qwen35-s" >&2
  exit 2
fi

exp="$1"
shift
exec "$PY" -m training.train chat --experiment "$exp" "$@"
