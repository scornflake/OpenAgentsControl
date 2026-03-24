#!/usr/bin/env zsh
# Stage 6 — LoRA SFT using an experiment’s export-sft JSONL (post–stage 5).
# Wires --data / --eval-data to <experiment-dir>/sft/{train,val}.jsonl and a default --output.
# Loads HF_TOKEN from .env and runs huggingface_hub.login before training (gated models).
#
# Prerequisite: `5-export-sft.zsh` (or `python -m training.data export-sft`) so train/val.jsonl exist.
# Calls: python -m training.train sft
# Docs: README.md, docs/training/original_training_function.md
#
# Usage: ./6-train-sft.zsh <experiment-dir> [extra sft args...]
# Example: ./6-train-sft.zsh data/experiments/baseline-qwen35-s --epochs 2 --batch 2
# Extra args are appended after defaults; later flags override (e.g. --output experiments/my-run).
#
# Apple Silicon (MLX, Metal): 64GB unified RAM is plenty for many runs, but validation at
# long context can still OOM the GPU allocator before the rest of RAM is saturated. If you
# see kIOGPUCommandBufferCallbackErrorOutOfMemory after "Val took ...s", try first:
#   --eval-batch 1
# then if needed: --batch 2 --grad-accum 4  (same effective batch as batch 4 grad-accum 2)
# or shorten context: --max-seq 4096
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ $# -lt 1 ]]; then
  echo "Usage: ${0:t} <experiment-dir> [python -m training.train sft args...]" >&2
  echo "Example: ${0:t} data/experiments/baseline-qwen35-s --epochs 2" >&2
  exit 2
fi

exp_dir="$1"
shift
[[ "$exp_dir" = /* ]] || exp_dir="$HERE/$exp_dir"

train="$exp_dir/sft/train.jsonl"
val="$exp_dir/sft/val.jsonl"
name="$(basename "$exp_dir")"
default_out="${HERE}/experiments/${name}-sft"

if [[ ! -f "$train" ]]; then
  echo "${0:t}: training data not found: $train" >&2
  echo "  Run export-sft first (stage 5), e.g. ./5-export-sft.zsh <same experiment-dir>" >&2
  exit 1
fi

# Hugging Face: load HF_TOKEN from .env and log in so gated models can download (before loading weights).
export HERE
"$PY" -c "
import os
import sys
from pathlib import Path

here = Path(os.environ['HERE'])
env_path = here / '.env'
if env_path.is_file():
    from dotenv import load_dotenv
    load_dotenv(env_path)
token = (os.environ.get('HF_TOKEN') or '').strip()
if not token:
    print('6-train-sft: HF_TOKEN not set in .env — gated models may fail to download', file=sys.stderr)
    sys.exit(0)
os.environ['HF_TOKEN'] = token
from huggingface_hub import login
login(token=token, add_to_git_credential=False)
print('6-train-sft: Hugging Face hub login OK (HF_TOKEN from .env)', file=sys.stderr)
"

cmd_args=(--data "$train" --output "$default_out")
if [[ -f "$val" ]]; then
  cmd_args+=(--eval-data "$val")
fi

# Resolve report directory if user overrides --output (must match training output for training.html).
report_dir="$default_out"
args=("$@")
i=1
while (( i <= ${#args} )); do
  if [[ "${args[i]}" == --output ]]; then
    if (( i + 1 <= ${#args} )); then
      report_dir="${args[i+1]}"
      [[ "$report_dir" = /* ]] || report_dir="$HERE/$report_dir"
    fi
    break
  elif [[ "${args[i]}" == --output=* ]]; then
    report_dir="${args[i]#--output=}"
    [[ "$report_dir" = /* ]] || report_dir="$HERE/$report_dir"
    break
  fi
  (( i++ ))
done

# Capture full stdout/stderr for training.html if the run fails (traceback, OOM, etc.).
log_file="$(mktemp "${TMPDIR:-/tmp}/6-train-sft.XXXXXX")"
trap 'rm -f "$log_file"' EXIT

if "$PY" -m training.train sft "${cmd_args[@]}" "$@" 2>&1 | tee "$log_file"; then
  "$PY" -m training.train.training_report_html --run-dir "$report_dir"
else
  ec="${pipestatus[1]}"
  "$PY" -m training.train.training_report_html --run-dir "$report_dir" --fail-log "$log_file" --exit-code "$ec"
  exit "$ec"
fi
