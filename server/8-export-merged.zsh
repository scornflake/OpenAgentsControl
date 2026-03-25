#!/usr/bin/env zsh
# Stage 8 — Merge LoRA adapter into full Hugging Face weights (no GGUF).
# Reads adapter from <experiment-dir>/artifacts/adapter (written by stage 6). Writes to .../artifacts/merged-hf/.
#
# Usage: ./8-export-merged.zsh <experiment-dir> [python -m training.train export-merged-hf args...]
# Example: ./8-export-merged.zsh data/experiments/baseline-qwen35-s
# (Passing .../<experiment>/artifacts directly still works.)
#
# Prerequisite: stage 6 completed (adapter/). Optional Ollama snippets live in artifacts/ollama/ (see Modelfile).
# Calls: python -m training.train export-merged-hf
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ $# -lt 1 ]]; then
  echo "Usage: ${0:t} <experiment-dir> [python -m training.train export-merged-hf args...]" >&2
  echo "Example: ${0:t} data/experiments/baseline-qwen35-s" >&2
  exit 2
fi

exp_or_art="$1"
shift
[[ "$exp_or_art" = /* ]] || exp_or_art="$HERE/$exp_or_art"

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

output_dir="$artifacts_dir/merged-hf"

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
    print('8-export-merged: HF_TOKEN not set in .env — gated models may fail to download', file=sys.stderr)
    sys.exit(0)
os.environ['HF_TOKEN'] = token
from huggingface_hub import login
login(token=token, add_to_git_credential=False)
print('8-export-merged: Hugging Face hub login OK (HF_TOKEN from .env)', file=sys.stderr)
"

exec "$PY" -m training.train export-merged-hf \
  --adapter "$adapter_dir" \
  --output "$output_dir" \
  "$@"
