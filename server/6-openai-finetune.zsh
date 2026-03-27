#!/usr/bin/env zsh
# Stage 6b — OpenAI API supervised fine-tuning from an experiment folder.
# Reads `training_config.yaml` (dataset_dir + openai_finetune), strips sft/*.jsonl to
# messages-only JSONL, uploads, and creates a fine-tuning job.
# Prerequisite: stage 5 export-sft so train.jsonl exists under dataset_dir/sft/.
# Calls: python -m training.train openai-finetune
# Docs: https://developers.openai.com/api/docs/guides/supervised-fine-tuning
#
# Usage: ./6-openai-finetune.zsh <experiment-dir> [extra args for openai-finetune...]
# Example: ./6-openai-finetune.zsh data/experiments/my-exp --no-wait
# Auth: OPENAI_API_KEY from the environment or server/.env (loaded by openai_finetune.py).
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"

# ---------------------------------------------------------------------------
# HARD BLOCK — OpenAI supervised fine-tuning is not a toy. It bills real money
# at scale and you explicitly asked not to be able to run this by accident.
# To actually use it, delete this block and live with the consequences.
# ---------------------------------------------------------------------------
{
  echo "" >&2
  echo "══════════════════════════════════════════════════════════════════════════════" >&2
  echo "  REFUSED: ${0:t} is permanently disabled in this checkout." >&2
  echo "" >&2
  echo "  OpenAI API fine-tuning is obscenely expensive. One mistaken invocation can" >&2
  echo "  torch your budget. You said you wanted a hard stop — here it is." >&2
  echo "" >&2
  echo "  If you truly must run stage 6, edit this script and remove the HARD BLOCK" >&2
  echo "  section near the top. No environment variable will bypass this." >&2
  echo "══════════════════════════════════════════════════════════════════════════════" >&2
  echo "" >&2
} 
exit 1

PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ $# -lt 1 ]]; then
  echo "Usage: ${0:t} <experiment-dir> [python -m training.train openai-finetune args...]" >&2
  echo "Example: ${0:t} data/experiments/my-exp --no-wait" >&2
  exit 2
fi

exp_dir="$1"
shift
[[ "$exp_dir" = /* ]] || exp_dir="$HERE/$exp_dir"

exec "$PY" -m training.train openai-finetune "$exp_dir" "$@"
