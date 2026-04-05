#!/usr/bin/env zsh
# Noise analysis for SFT/ChatML datasets.
# Analyzes token stats, quoted content, pattern hits, and duplicate agent replies.
#
# Usage: ./noise_analysis.zsh <dataset-dir> [--input path/to/input.jsonl]
# Example: ./noise_analysis.zsh data/datasets/openai-4o
# Example: ./noise_analysis.zsh data/datasets/openai-4o --input data/datasets/openai-4o/sft/train.jsonl
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

if [[ $# -lt 1 ]]; then
  echo "Usage: ${0:t} <dataset-dir> [--input path/to/input.jsonl]" >&2
  echo "  <dataset-dir>     : dataset folder containing chatml.jsonl or sft/*.jsonl" >&2
  echo "  --input (optional): override input file (default: <dataset-dir>/chatml.jsonl)" >&2
  echo "" >&2
  echo "Output: <dataset-dir>/noise_analysis.json" >&2
  exit 2
fi

ds_dir="$1"
shift

# Parse optional --input flag
input_path=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --input)
      input_path="$2"
      shift 2
      ;;
    *)
      echo "Unknown arg: $1" >&2
      exit 2
      ;;
  esac
done

# Resolve dataset dir
ds_abs="${ds_dir}"
if [[ "$ds_abs" != /* ]]; then
  ds_abs="${HERE}/${ds_abs}"
fi

# Default input: chatml.jsonl in dataset dir
if [[ -z "$input_path" ]]; then
  input_path="${ds_abs}/chatml.jsonl"
fi

# Resolve input path
if [[ "$input_path" != /* ]]; then
  input_path="${HERE}/${input_path}"
fi

if [[ ! -f "$input_path" ]]; then
  echo "${0:t}: input not found: $input_path" >&2
  exit 1
fi

# Output to dataset folder
output_path="${ds_abs}/noise_analysis.json"

echo "${0:t}: analyzing $input_path ..."
"$PY" -m training.data analyze-sft-noise \
  --input "$input_path" \
  --output "$output_path" \
  --per-row-limit 20

echo ""
echo "${0:t}: report written to $output_path"
