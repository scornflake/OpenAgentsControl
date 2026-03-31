#!/usr/bin/env zsh
# Stage 10 — Evaluate an experiment against its val set (optionally test set too).
# Loads the merged fine-tuned model from <experiment>/artifacts/merged-hf/ (run 8-export-merged first).
# val.jsonl / test.jsonl rows use HF chat messages (ChatML); generates replies locally, then judges with
# an OpenAI-compatible endpoint (--judge), then computes ROUGE and BERTScore. Writes evaluation.html + metrics.json.
# Judge disk cache: data/eval_cache/judge/ (disable with --no-judge-cache).
#
# Usage:
#   ./10-evaluate.zsh <experiment> --judge <judge-endpoint-name> [extra evaluate args...]
# Example:
#   ./10-evaluate.zsh data/experiments/qwen35-c --judge openai-4o-mini
# Also evaluate test.jsonl in the same run:
#   ./10-evaluate.zsh data/experiments/qwen35-c --judge openai-4o-mini --include-test
# Non-interactive (skip preflight prompt; for scripts/CI):
#   ./10-evaluate.zsh data/experiments/MyExp --judge openai-4o-mini --yes
# Override BERTScore model (default: roberta-large):
#   ./10-evaluate.zsh data/experiments/MyExp --judge openai-4o-mini --bertscore-model distilbert-base-uncased
# Skip generation cache (force re-run local inference):
#   ./10-evaluate.zsh data/experiments/MyExp --judge openai-4o-mini --no-generation-cache
# Compare two existing eval runs:
#   python -m training.train compare-evals --left data/evaluations/MyExp-1 --right data/evaluations/MyExp-2 --judge-model gpt-4.1-mini
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ $# -lt 1 ]]; then
  echo "Usage: ${0:t} <experiment> --judge <name> [python -m training.train evaluate args...]" >&2
  echo "Example: ${0:t} data/experiments/Llama-3.1-8B-a --judge openai-4o-mini" >&2
  exit 2
fi

exp="$1"
shift

exec "$PY" -m training.train evaluate --experiment "$exp" "$@"
