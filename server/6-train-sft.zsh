#!/usr/bin/env zsh
# Stage 6 — LoRA SFT using export-sft JSONL from a prepared dataset (post–stage 5).
# Reads `training_config.yaml` from <experiment-dir>/ to locate `dataset_dir/sft/{train,val}.jsonl`
# (rows with prebuilt HF `messages` from chatml.jsonl), then runs `training.train sft`.
# Loads HF_TOKEN from .env and runs huggingface_hub.login before training (gated models).
#
# Prerequisite: `5-export-sft.zsh` (or `python -m training.data export-sft`) so train/val.jsonl exist.
# Calls: python -m training.train sft
# Docs: README.md, docs/training/DATA_FORMAT.md, docs/training/ticket_answering_methodology.md, docs/training/qwen_models.md, docs/training/terms.md
#
# Usage: ./6-train-sft.zsh <experiment-dir> [extra sft args...]
# Example: ./6-train-sft.zsh data/experiments/baseline-qwen35-s --epochs 2 --batch 2
# Extra args are appended after defaults; later flags override (e.g. --output other/path/artifacts).
#
# CUDA VRAM: validation at long context can OOM before training does. If eval fails with OOM:
#   --eval-batch 1
# then if needed: --batch 2 --grad-accum 4  (same effective batch as batch 4 grad-accum 2)
# or shorten context: --max-seq 4096
# Unsloth: if training dies with "No or negligible GPU memory available for fused cross entropy",
# sft.py sets UNSLOTH_CE_LOSS_TARGET_GB=0.5 when unset; override in the environment if needed.
#
# Long examples: rows longer than --max-seq are dropped. If that removes >8% of training
# rows, you get an interactive prompt; in CI or scripts set SFT_CONTINUE_LARGE_DROP=1 to proceed.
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

train_cfg="$exp_dir/training_config.yaml"
[[ -f "$train_cfg" ]] || {
  echo "${0:t}: missing training config: $train_cfg" >&2
  echo "  Expected: $train_cfg" >&2
  exit 1
}

"$PY" -c "
import sys
import yaml
from pathlib import Path
p = Path(sys.argv[1])
cfg = yaml.safe_load(p.read_text(encoding='utf-8'))
if cfg.get('precision') is not None:
    print(
        '6-train-sft.zsh: training_config.yaml uses obsolete key \"precision\"; use \"base_load\" (4bit|non_quantized).',
        file=sys.stderr,
    )
    sys.exit(1)
" "$train_cfg"

# training_config.yaml fields (minimal):
# - dataset_dir: path to data/datasets/<dataset_id> (relative to server/ is ok)
# - base_model: Hugging Face model id passed to `training.train sft --model`
# - approach: multi-turn | summarize (legacy C/D accepted as aliases) — materializes messages from generic SFT rows when needed
# - write_chatml_audit: optional true|false — pass --write-chatml-audit / --no-write-chatml-audit (omit for approach defaults: C/D write audit JSONL)
# Audit files: chatml-audit-train.jsonl / chatml-audit-eval.jsonl (written by default for multi-turn and summarize)
# Optional knobs (passed through when present):
# - epochs, batch, grad_accum, base_load (base load: 4bit|non_quantized — see docs/training/terms.md), rank, max_seq, eval_batch, eval_steps
# - enable_thinking: optional true|false — pass --enable-thinking / --no-enable-thinking
dataset_dir="$("$PY" -c "import yaml,sys; from pathlib import Path; p=Path(sys.argv[1]); cfg=yaml.safe_load(p.read_text(encoding='utf-8')); print(cfg.get('dataset_dir',''))" "$train_cfg")"
base_model="$("$PY" -c "import yaml,sys; from pathlib import Path; p=Path(sys.argv[1]); cfg=yaml.safe_load(p.read_text(encoding='utf-8')); print(cfg.get('base_model',''))" "$train_cfg")"
approach="$("$PY" -c "import yaml,sys; from pathlib import Path; p=Path(sys.argv[1]); cfg=yaml.safe_load(p.read_text(encoding='utf-8')); print(cfg.get('approach',''))" "$train_cfg")"

[[ -n "$dataset_dir" ]] || { echo "${0:t}: training_config.yaml missing dataset_dir" >&2; exit 1; }
[[ -n "$base_model" ]] || { echo "${0:t}: training_config.yaml missing base_model" >&2; exit 1; }
if [[ "$approach" != "multi-turn" && "$approach" != "summarize" && "$approach" != "C" && "$approach" != "D" ]]; then
  echo "${0:t}: training_config.yaml must set approach: multi-turn | summarize (legacy C/D accepted as aliases — got: ${approach:-<missing>})" >&2
  exit 1
fi

if [[ "$dataset_dir" != /* ]]; then
  dataset_dir="$HERE/$dataset_dir"
fi

train="$dataset_dir/sft/train.jsonl"
val="$dataset_dir/sft/val.jsonl"
default_out="${exp_dir}/artifacts"

if [[ ! -f "$train" ]]; then
  echo "${0:t}: training data not found: $train" >&2
  echo "  Run export-sft first (stage 5), e.g. ./5-export-sft.zsh ${dataset_dir}" >&2
  exit 1
fi

# Reduce allocator fragmentation on long runs (safe no-op if already set).
export PYTORCH_CUDA_ALLOC_CONF="${PYTORCH_CUDA_ALLOC_CONF:-expandable_segments:True}"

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

cmd_args=(--data "$train" --model "$base_model" --approach "$approach" --output "$default_out")

# Optional config defaults (only pass when present/non-empty).
eval "$("$PY" -c "import yaml,sys,shlex; from pathlib import Path; p=Path(sys.argv[1]); cfg=yaml.safe_load(p.read_text(encoding='utf-8')); 
def pr(k,v):
  if v is None:
    print(f'{k}=\"\"')
  else:
    print(f'{k}=' + shlex.quote(str(v)))
pr('epochs', cfg.get('epochs'))
pr('batch', cfg.get('batch'))
pr('grad_accum', cfg.get('grad_accum'))
pr('rank', cfg.get('rank'))
pr('max_seq', cfg.get('max_seq'))
pr('eval_batch', cfg.get('eval_batch'))
pr('eval_steps', cfg.get('eval_steps'))
pr('base_load', cfg.get('base_load'))
pr('enable_thinking', cfg.get('enable_thinking'))
pr('write_chatml_audit', cfg.get('write_chatml_audit'))" "$train_cfg")"

if [[ -n "$epochs" ]]; then cmd_args+=(--epochs "$epochs"); fi
if [[ -n "$batch" ]]; then cmd_args+=(--batch "$batch"); fi
if [[ -n "$grad_accum" ]]; then cmd_args+=(--grad-accum "$grad_accum"); fi
if [[ -n "$rank" ]]; then cmd_args+=(--rank "$rank"); fi
if [[ -n "$max_seq" ]]; then cmd_args+=(--max-seq "$max_seq"); fi
if [[ -n "$eval_batch" ]]; then cmd_args+=(--eval-batch "$eval_batch"); fi
if [[ -n "$eval_steps" ]]; then cmd_args+=(--eval-steps "$eval_steps"); fi
if [[ -n "$base_load" ]]; then cmd_args+=(--base-load "$base_load"); fi
if [[ -n "$enable_thinking" ]]; then
  if [[ "$enable_thinking" == "True" ]]; then
    cmd_args+=(--enable-thinking)
  elif [[ "$enable_thinking" == "False" ]]; then
    cmd_args+=(--no-enable-thinking)
  fi
fi
if [[ -n "$write_chatml_audit" ]]; then
  if [[ "$write_chatml_audit" == "True" ]]; then
    cmd_args+=(--write-chatml-audit)
  elif [[ "$write_chatml_audit" == "False" ]]; then
    cmd_args+=(--no-write-chatml-audit)
  fi
fi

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
