#!/usr/bin/env zsh
# Stage 7b — Copy GGUF model(s) to LM Studio models directory.
# Reads GGUF file(s) from <experiment-dir>/artifacts/gguf/ and copies them into
# <dest>/<publisher>/<model-name>/ so LM Studio can discover them immediately.
#
# Configuration (in priority order):
#   1. Flags:     --dest <path>       Override destination models root
#                 --publisher <name>  Subdirectory under dest (default: swb)
#                 --model-name <name> Model subdirectory name (default: experiment dir basename)
#   2. Env var:   LMSTUDIO_MODELS_DIR — override default destination root
#   3. Default:   /mnt/c/Users/neil/.lmstudio/models
#
# Usage: ./7b-copy-to-lmstudio.zsh <experiment-dir> [--dest <path>] [--publisher <name>] [--model-name <name>]
# Example: ./7b-copy-to-lmstudio.zsh data/experiments/qwen35-c_4b
# Example: ./7b-copy-to-lmstudio.zsh data/experiments/qwen35-c_4b --model-name qwen35-support-v1
#
# Prerequisite: stage 7 (export-gguf) completed — artifacts/gguf/*.gguf must exist.
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"

if [[ $# -lt 1 ]]; then
  echo "Usage: ${0:t} <experiment-dir> [--dest <path>] [--publisher <name>] [--model-name <name>]" >&2
  echo "Example: ${0:t} data/experiments/qwen35-c_4b" >&2
  exit 2
fi

exp_or_art="$1"
shift
[[ "$exp_or_art" = /* ]] || exp_or_art="$HERE/$exp_or_art"

if [[ -d "$exp_or_art" && "${exp_or_art:t}" == "artifacts" ]]; then
  artifacts_dir="$exp_or_art"
  exp_name="${exp_or_art:h:t}"
else
  artifacts_dir="$exp_or_art/artifacts"
  exp_name="${exp_or_art:t}"
fi

# Parse optional flags.
dest_root="${LMSTUDIO_MODELS_DIR:-/mnt/c/Users/neil/.lmstudio/models}"
publisher="swb"
model_name="$exp_name"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dest)
      [[ $# -gt 1 ]] || { echo "${0:t}: --dest requires a value" >&2; exit 2; }
      dest_root="$2"; shift 2 ;;
    --dest=*)
      dest_root="${1#--dest=}"; shift ;;
    --publisher)
      [[ $# -gt 1 ]] || { echo "${0:t}: --publisher requires a value" >&2; exit 2; }
      publisher="$2"; shift 2 ;;
    --publisher=*)
      publisher="${1#--publisher=}"; shift ;;
    --model-name)
      [[ $# -gt 1 ]] || { echo "${0:t}: --model-name requires a value" >&2; exit 2; }
      model_name="$2"; shift 2 ;;
    --model-name=*)
      model_name="${1#--model-name=}"; shift ;;
    *)
      echo "${0:t}: unknown argument: $1" >&2; exit 2 ;;
  esac
done

gguf_dir="$artifacts_dir/gguf"
if [[ ! -d "$gguf_dir" ]]; then
  echo "${0:t}: gguf directory not found: $gguf_dir" >&2
  echo "  Run stage 7 first: ./7-export-gguf.zsh ${exp_or_art}" >&2
  exit 1
fi

# Collect GGUF files (fail clearly if none found).
gguf_files=("$gguf_dir"/*.gguf(N))
if [[ ${#gguf_files[@]} -eq 0 ]]; then
  echo "${0:t}: no .gguf files found in $gguf_dir" >&2
  echo "  Run stage 7 first: ./7-export-gguf.zsh ${exp_or_art}" >&2
  exit 1
fi

dest_dir="$dest_root/$publisher/$model_name"
echo "7b-copy-to-lmstudio: copying ${#gguf_files[@]} file(s) to $dest_dir" >&2

mkdir -p "$dest_dir"

for f in "${gguf_files[@]}"; do
  fname="${f:t}"
  dest_file="$dest_dir/$fname"
  if [[ -f "$dest_file" ]]; then
    src_size=$(stat -c '%s' "$f" 2>/dev/null || stat -f '%z' "$f")
    dst_size=$(stat -c '%s' "$dest_file" 2>/dev/null || stat -f '%z' "$dest_file")
    if [[ "$src_size" == "$dst_size" ]]; then
      echo "7b-copy-to-lmstudio: $fname already up to date, skipping" >&2
      continue
    fi
    echo "7b-copy-to-lmstudio: $fname exists but differs — overwriting" >&2
  fi
  echo "7b-copy-to-lmstudio: copying $fname ..." >&2
  cp "$f" "$dest_file"
  echo "7b-copy-to-lmstudio: done — $dest_file" >&2
done

echo "7b-copy-to-lmstudio: complete. Model available in LM Studio as ${publisher}/${model_name}" >&2
