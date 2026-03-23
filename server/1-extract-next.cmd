@echo off
REM Stage 1 — pull one sample ticket (order: 1-extract-next / 1-extract-n, then 2-, then 3-). See docs/features/zendesk.md
cd /d "%~dp0"
set "PY=%~dp0.venv\Scripts\python.exe"
if exist "%PY%" (
  "%PY%" -m training.zendesk pull --next-one %*
) else (
  python -m training.zendesk pull --next-one %*
)
