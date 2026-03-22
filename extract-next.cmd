@echo off
REM Single-ticket sample from Zendesk incremental stream (see docs/features/zendesk.md)
cd /d "%~dp0"
set "PY=%~dp0.venv\Scripts\python.exe"
if exist "%PY%" (
  "%PY%" -m scripts.zendesk pull --next-one %*
) else (
  python -m scripts.zendesk pull --next-one %*
)
