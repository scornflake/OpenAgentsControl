#!/usr/bin/env zsh
# Stage 10 — Evaluate an experiment against its val set (optionally test set too).
# val.jsonl / test.jsonl rows use HF chat messages (ChatML); generates model replies for each row,
# judges each reply against the gold assistant_target, then computes ROUGE and BERTScore. Writes evaluation.html + metrics.json.
# Judge disk cache: data/eval_cache/judge/ (disable with --no-judge-cache).
#
# Usage:
#   ./10-evaluate.zsh <experiment> --endpoint <generation-endpoint-name> [--judge-endpoint <judge-endpoint-name>] [extra evaluate args...]
# Example:
#   ./10-evaluate.zsh data/experiments/qwen35-c --endpoint local-qwen --judge-endpoint gpt-4.1-mini
# Also evaluate test.jsonl in the same run:
#   ./10-evaluate.zsh data/experiments/qwen35-c --endpoint local-qwen --include-test
# Non-interactive (skip preflight prompt; for scripts/CI):
#   ./10-evaluate.zsh data/experiments/MyExp --endpoint gen --yes
# Override BERTScore model (default: roberta-large):
#   ./10-evaluate.zsh data/experiments/MyExp --endpoint gen --bertscore-model distilbert-base-uncased
# Skip generation cache (force fresh API calls):
#   ./10-evaluate.zsh data/experiments/MyExp --endpoint gen --no-generation-cache
# Compare two existing eval runs:
#   python -m training.train compare-evals --left data/evaluations/MyExp-1 --right data/evaluations/MyExp-2 --judge-model gpt-4.1-mini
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
