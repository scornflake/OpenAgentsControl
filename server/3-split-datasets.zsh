#!/usr/bin/env zsh
# Stage 3 — split processed Zendesk NDJSON into train / val / test shards (unlabeled shards).
# Pipeline order: 1-extract-*, 2-zendesk-to-ndjson, then this script;
# optional: 4-grade-experiment-answers* (answer selection); optional: 4-visualize (HTML report);
# optional: 5-export-sft* — **labeled** train/val/test messages JSONL for SFT (post–stage 4; does not use these NDJSON shards).
#
# Prerequisite: run stage 2 first so the input exists (e.g. data/processed/tickets.ndjson).
# Calls: python -m training.data split
# Docs: docs/features/zendesk.md (Separating into datasets)
#
# Defaults below (ratios must sum to 1.0). Extra arguments are forwarded (e.g. --help or overrides).
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HERE="$(pwd -P 2>/dev/null || pwd)"
PY="${HERE}/.venv/bin/python"
[[ -x "$PY" ]] || PY=python3

# ----- Defaults (edit here; ratios must sum to 1.0) -----
SPLIT_INPUT=data/processed/tickets.ndjson
SPLIT_SEED=support-trainer
TRAIN_RATIO=0.85
VAL_RATIO=0.10
TEST_RATIO=0.05
OUT_TRAIN=data/processed/train.ndjson
OUT_VAL=data/processed/val.ndjson
OUT_TEST=data/processed/test.ndjson
# --------------------------------------------------------

exec "$PY" -m training.data split \
  --input "$SPLIT_INPUT" \
  --out-train "$OUT_TRAIN" \
  --out-val "$OUT_VAL" \
  --out-test "$OUT_TEST" \
  --seed "$SPLIT_SEED" \
  --train-ratio "$TRAIN_RATIO" \
  --val-ratio "$VAL_RATIO" \
  --test-ratio "$TEST_RATIO" \
  "$@"
