@echo off
REM =============================================================================
REM Stage 4 (sample) — processes only a small batch of unmapped tickets (default 5)
REM for manual testing. Forwards all extra arguments to select-answers.
REM
REM Examples:
REM   4-grade-experiment-answers-few.cmd
REM   4-grade-experiment-answers-few.cmd --dry-run
REM   4-grade-experiment-answers-few.cmd --config config\answer_selection.yaml
REM
REM Override how many tickets (unmapped queue) to process this run:
REM   set FEW_LIMIT=10
REM   4-grade-experiment-answers-few.cmd
REM Or use the full runner: 4-grade-experiment-answers.cmd --limit 10
REM =============================================================================

cd /d "%~dp0"

if not defined FEW_LIMIT set "FEW_LIMIT=5"

set "PY=%~dp0.venv\Scripts\python.exe"

if exist "%PY%" (
  "%PY%" -m training.data select-answers --limit %FEW_LIMIT% %*
) else (
  python -m training.data select-answers --limit %FEW_LIMIT% %*
)
