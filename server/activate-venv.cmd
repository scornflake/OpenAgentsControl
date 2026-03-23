@echo off
REM Must run with:  call activate-venv.cmd   (so CMD keeps the activated environment)
cd /d "%~dp0"
if not exist "%~dp0.venv\Scripts\activate.bat" (
  echo No .venv found. Run setup-venv.cmd first.
  exit /b 1
)
call "%~dp0.venv\Scripts\activate.bat"
echo Virtual environment active in this CMD session.
