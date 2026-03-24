#!/usr/bin/env zsh
# Stage 7 — Merge LoRA adapter into base model and export to GGUF (for LM Studio / llama.cpp).
# Reads adapter from <sft-dir>/adapter (written by stage 6). Writes GGUF to <sft-dir>/gguf/.
# Unsloth handles dequantisation, LoRA merge, and GGUF conversion — no separate llama.cpp needed.
#
# Usage: ./7-export-gguf.zsh <sft-dir> [--quant q4_k_m|q8_0|f16|...] [extra args...]
# Example: ./7-export-gguf.zsh experiments/baseline-qwen35-s-sft
# Example: ./7-export-gguf.zsh experiments/baseline-qwen35-s-sft --quant q4_k_m
#
# Prerequisite: stage 6 completed for the experiment (adapter/ directory).
# Calls: python -m training.train export-gguf
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ $# -lt 1 ]]; then
  echo "Usage: ${0:t} <sft-dir> [python -m training.train export-gguf args...]" >&2
  echo "Example: ${0:t} experiments/baseline-qwen35-s-sft" >&2
  echo "Example: ${0:t} experiments/baseline-qwen35-s-sft --quant q4_k_m" >&2
  exit 2
fi

sft_dir="$1"
shift
[[ "$sft_dir" = /* ]] || sft_dir="$HERE/$sft_dir"

adapter_dir="$sft_dir/adapter"
if [[ ! -f "$adapter_dir/adapter_config.json" ]]; then
  echo "${0:t}: adapter not found: $adapter_dir" >&2
  echo "  Run stage 6 first: ./6-train-sft.zsh <experiment-dir>" >&2
  exit 1
fi

output_dir="$sft_dir/gguf"

# Hugging Face login — base model may need re-downloading if not cached.
export HERE
"$PY" -c "
import os, sys
from pathlib import Path
here = Path(os.environ['HERE'])
env_path = here / '.env'
if env_path.is_file():
    from dotenv import load_dotenv
    load_dotenv(env_path)
token = (os.environ.get('HF_TOKEN') or '').strip()
if not token:
    print('7-export-gguf: HF_TOKEN not set in .env — gated models may fail to download', file=sys.stderr)
    sys.exit(0)
os.environ['HF_TOKEN'] = token
from huggingface_hub import login
login(token=token, add_to_git_credential=False)
print('7-export-gguf: Hugging Face hub login OK (HF_TOKEN from .env)', file=sys.stderr)
"

exec "$PY" -m training.train export-gguf \
  --adapter "$adapter_dir" \
  --output "$output_dir" \
  "$@"
