@echo off
REM Stage 1 — pull N tickets from Zendesk (order: 1-extract-next / 1-extract-n, then 2-, then 3-). See docs/features/zendesk.md
cd /d "%~dp0"
if "%~1"=="" (
  echo Usage: %~nx0 N [extra pull args...]
  echo Example: %~nx0 25
  exit /b 1
)
set "PY=%~dp0.venv\Scripts\python.exe"
if exist "%PY%" (
  "%PY%" -m training.zendesk pull --limit %~1 %2 %3 %4 %5 %6 %7 %8 %9
) else (
  python -m training.zendesk pull --limit %~1 %2 %3 %4 %5 %6 %7 %8 %9
)
