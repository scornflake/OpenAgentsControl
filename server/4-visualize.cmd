@echo off
REM =============================================================================
REM Optional HTML report after stage 4 (not a substitute for 4-grade-*.cmd).
REM Reads answers.jsonl and joins ticket text via the experiment's config.yaml.
REM Run after 4-grade-experiment-answers*.cmd when you want report.html.
REM
REM Usage: %~nx0 ^<experiment-dir^> [optional args for visualize-experiment...]
REM Example: %~nx0 data\experiments\baseline-llama3
REM Example: %~nx0 data\experiments\baseline-llama3 --no-metadata
REM
REM This script calls:  python -m training.data visualize-experiment --experiment-dir ...
REM Run from repo: double-click or run from any cwd; script cd's to server\.
REM =============================================================================

cd /d "%~dp0"

set "PY=%~dp0.venv\Scripts\python.exe"

if "%~1"=="" (
  echo Usage: %~nx0 ^<experiment-dir^> [optional args...]
  echo Example: %~nx0 data\experiments\baseline-llama3
  exit /b 1
)

if exist "%PY%" (
  "%PY%" -m training.data visualize-experiment --experiment-dir "%~1" %2 %3 %4 %5 %6 %7 %8 %9
) else (
  python -m training.data visualize-experiment --experiment-dir "%~1" %2 %3 %4 %5 %6 %7 %8 %9
)
