#!/usr/bin/env zsh
# Stage 10 — Evaluate an experiment into data/evaluations/<experiment>-N with HTML output.
# Runs dual temporal+hash datasets, generation, judge scoring, and writes evaluation.html.
# Frozen hash benchmark: data/evaluations/hash_benchmarks/<answers_sha256>.json (from dataset sft/export_manifest.json).
# Judge disk cache: data/eval_cache/judge/ (disable with --no-judge-cache).
#
# Usage:
#   ./10-evaluate.zsh <experiment> --endpoint <generation-endpoint-name> [--judge-endpoint <judge-endpoint-name>] [extra evaluate args...]
# Example:
#   ./10-evaluate.zsh data/experiments/Llama-3.1-8B-a --endpoint windows-qwen3.5-9 --judge-endpoint windows-qwen3.5-9
# Non-interactive (skip Stage 10 preflight prompt; for scripts/CI):
#   ./10-evaluate.zsh data/experiments/MyExp --endpoint gen --yes
# Compare two existing eval runs:
#   python -m training.train compare-evals --left data/evaluations/Llama-3.1-8B-a-1 --right data/evaluations/Llama-3.1-8B-a-2 --judge-model gpt-4.1-mini
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ $# -lt 1 ]]; then
  echo "Usage: ${0:t} <experiment> --endpoint <name> [--judge-endpoint <name>] [python -m training.train evaluate args...]" >&2
  echo "Example: ${0:t} data/experiments/Llama-3.1-8B-a --endpoint windows-qwen3.5-9" >&2
  exit 2
fi

exp="$1"
shift

exec "$PY" -m training.train evaluate --experiment "$exp" "$@"
