@echo off
REM Stage 2 — raw per-ticket JSON under data/raw_zendesk -> NDJSON (see docs/features/zendesk.md)
cd /d "%~dp0"
set "PY=%~dp0.venv\Scripts\python.exe"
if exist "%PY%" (
  "%PY%" -m scripts.zendesk to-ndjson %*
) else (
  python -m scripts.zendesk to-ndjson %*
)
