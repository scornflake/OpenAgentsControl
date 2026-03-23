@echo off
REM =============================================================================
REM Stage 3 — split processed Zendesk NDJSON into train / val / test shards.
REM Pipeline order: 1-extract-*.cmd, 2-zendesk-to-ndjson.cmd, then this script;
REM optional: 4-grade-experiment-answers*.cmd (answer selection); optional: 4-visualize.cmd (HTML report).
REM
REM Prerequisite: run stage 2 first so this file exists:
REM   data\processed\tickets.ndjson   (e.g. 2-zendesk-to-ndjson.cmd)
REM
REM This script calls:  python -m training.data split
REM Docs: docs\features\zendesk.md  (Separating into datasets)
REM =============================================================================

cd /d "%~dp0"

REM ----- Defaults (edit here; ratios must sum to 1.0) -------------------------
REM Input: one JSON object per line from stage 2 projection.
set "SPLIT_INPUT=data/processed/tickets.ndjson"

REM Reproducible assignment: same seed + ratios => same ticket -> split bucket.
set "SPLIT_SEED=support-trainer"

REM Example split: 85%% train, 10%% validation, 5%% test (tune for your corpus).
set "TRAIN_RATIO=0.85"
set "VAL_RATIO=0.10"
set "TEST_RATIO=0.05"

REM Output NDJSON paths (same record shape as input; different files per split).
set "OUT_TRAIN=data/processed/train.ndjson"
set "OUT_VAL=data/processed/val.ndjson"
set "OUT_TEST=data/processed/test.ndjson"
REM ---------------------------------------------------------------------------

REM Prefer project venv when present (same pattern as 2-zendesk-to-ndjson.cmd).
set "PY=%~dp0.venv\Scripts\python.exe"

REM Extra arguments are forwarded (e.g. --help or overriding one flag at the end).
if exist "%PY%" (
  "%PY%" -m training.data split ^
    --input "%SPLIT_INPUT%" ^
    --out-train "%OUT_TRAIN%" ^
    --out-val "%OUT_VAL%" ^
    --out-test "%OUT_TEST%" ^
    --seed "%SPLIT_SEED%" ^
    --train-ratio %TRAIN_RATIO% ^
    --val-ratio %VAL_RATIO% ^
    --test-ratio %TEST_RATIO% ^
    %*
) else (
  python -m training.data split ^
    --input "%SPLIT_INPUT%" ^
    --out-train "%OUT_TRAIN%" ^
    --out-val "%OUT_VAL%" ^
    --out-test "%OUT_TEST%" ^
    --seed "%SPLIT_SEED%" ^
    --train-ratio %TRAIN_RATIO% ^
    --val-ratio %VAL_RATIO% ^
    --test-ratio %TEST_RATIO% ^
    %*
)
