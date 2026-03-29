#!/usr/bin/env zsh
# Stage 7 — Merge LoRA adapter into base model and export to GGUF (for LM Studio / llama.cpp).
# Reads adapter from <experiment-dir>/artifacts/adapter (written by stage 6). Writes to .../artifacts/gguf/
# (or renames to hf-sharded/ if the runtime produced HF sharded weights only — see export_gguf.py).
#
# Usage: ./7-export-gguf.zsh <experiment-dir> [--quant q4_k_m|q8_0|f16|...] [extra args...]
# Example: ./7-export-gguf.zsh data/experiments/baseline-qwen35-s
# Example: ./7-export-gguf.zsh data/experiments/baseline-qwen35-s --quant q4_k_m
# (Passing .../<experiment>/artifacts directly still works.)
#
# Optional: pass --copy-to-lmstudio to run stage 7b after a successful export.
# Stage 7b flags --dest, --publisher, --model-name are forwarded when present.
# Example: ./7-export-gguf.zsh data/experiments/baseline-qwen35-s --copy-to-lmstudio
# Example: ./7-export-gguf.zsh data/experiments/baseline-qwen35-s --copy-to-lmstudio --model-name my-model
#
# Prerequisite: stage 6 completed for the experiment (adapter/ directory).
# Calls: python -m training.train export-gguf
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ $# -lt 1 ]]; then
  echo "Usage: ${0:t} <experiment-dir> [--copy-to-lmstudio] [--dest <path>] [--publisher <name>] [--model-name <name>] [python -m training.train export-gguf args...]" >&2
  echo "Example: ${0:t} data/experiments/baseline-qwen35-s" >&2
  echo "Example: ${0:t} data/experiments/baseline-qwen35-s --quant q4_k_m" >&2
  echo "Example: ${0:t} data/experiments/baseline-qwen35-s --copy-to-lmstudio" >&2
  exit 2
fi

exp_or_art="$1"
shift
[[ "$exp_or_art" = /* ]] || exp_or_art="$HERE/$exp_or_art"

# Strip --copy-to-lmstudio and its companion flags from the remaining args before
# passing the rest through to export-gguf. Captured values are forwarded to stage 7b.
copy_to_lmstudio=0
lmstudio_extra_args=()
gguf_args=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --copy-to-lmstudio)
      copy_to_lmstudio=1; shift ;;
    --dest|--publisher|--model-name)
      [[ $# -gt 1 ]] || { echo "${0:t}: $1 requires a value" >&2; exit 2; }
      lmstudio_extra_args+=("$1" "$2"); shift 2 ;;
    --dest=*|--publisher=*|--model-name=*)
      lmstudio_extra_args+=("$1"); shift ;;
    *)
      gguf_args+=("$1"); shift ;;
  esac
done

if [[ -d "$exp_or_art" && "${exp_or_art:t}" == "artifacts" ]]; then
  artifacts_dir="$exp_or_art"
else
  artifacts_dir="$exp_or_art/artifacts"
fi

if [[ ! -d "$artifacts_dir" ]]; then
  echo "${0:t}: artifacts directory not found: $artifacts_dir" >&2
  echo "  Run stage 6 first: ./6-train-sft.zsh <experiment-dir>" >&2
  exit 1
fi

adapter_dir="$artifacts_dir/adapter"
if [[ ! -f "$adapter_dir/adapter_config.json" ]]; then
  echo "${0:t}: adapter not found: $adapter_dir" >&2
  echo "  Run stage 6 first: ./6-train-sft.zsh <experiment-dir>" >&2
  exit 1
fi

output_dir="$artifacts_dir/gguf"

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

"$PY" -m training.train export-gguf \
  --adapter "$adapter_dir" \
  --output "$output_dir" \
  "${gguf_args[@]}"

if (( copy_to_lmstudio )); then
  "${HERE}/7b-copy-to-lmstudio.zsh" "$exp_or_art" "${lmstudio_extra_args[@]}"
fi
