@echo off
REM Wrapper for: python -m training.zendesk ... (forwards all args; see docs/features/zendesk.md)
cd /d "%~dp0"
set "PY=%~dp0.venv\Scripts\python.exe"
if exist "%PY%" (
  "%PY%" -m training.zendesk %*
) else (
  python -m training.zendesk %*
)
