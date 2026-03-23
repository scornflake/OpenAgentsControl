@echo off
REM =============================================================================
REM Stage 3 — LLM-assisted selection of the best agent answer per ticket.
REM Runs after stage 2 (tickets.ndjson). See README and config/answer_selection.yaml.
REM
REM Prerequisite: data\processed\tickets.ndjson (e.g. 2-zendesk-to-ndjson.cmd)
REM This script calls:  python -m training.data select-answers
REM For a small test run, use 3-grade-experiment-answers-few.cmd instead.
REM =============================================================================

cd /d "%~dp0"

set "PY=%~dp0.venv\Scripts\python.exe"

if exist "%PY%" (
  "%PY%" -m training.data select-answers %*
) else (
  python -m training.data select-answers %*
)
