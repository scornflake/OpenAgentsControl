@echo off
REM EnableDelayedExpansion: paths under "Program Files (x86)" contain ")" which breaks FOR /F and FOR %%A if expanded with %%VAR%% at parse time.
setlocal EnableDelayedExpansion
cd /d "%~dp0"

set "VENV_PY=%~dp0.venv\Scripts\python.exe"

where py >nul 2>&1
if not errorlevel 1 (
  echo Creating venv with: py -3 -m venv .venv
  py -3 -m venv .venv
  goto :have_venv
)
where python >nul 2>&1
if not errorlevel 1 (
  echo Creating venv with: python -m venv .venv
  python -m venv .venv
  goto :have_venv
)
echo ERROR: Neither "py" nor "python" found on PATH.
exit /b 1

:have_venv
if not exist "%VENV_PY%" (
  echo ERROR: .venv was not created successfully.
  exit /b 1
)

call :require_windows_build_env
if errorlevel 1 exit /b 1

echo Upgrading pip...
"%VENV_PY%" -m pip install --upgrade pip
if errorlevel 1 exit /b 1

echo Installing requirements.txt...
"%VENV_PY%" -m pip install -r requirements.txt
if errorlevel 1 (
  echo.
  echo ERROR: pip install failed.
  exit /b 1
)

echo.
echo Requirements installed.
echo.
echo Activate this venv in your current shell:
echo   CMD:          call activate-venv.cmd
echo   PowerShell:   . .\activate-venv.ps1
echo   zsh:          source ./activate-venv.zsh
echo.
echo After activation, "python" and "pip" use the project venv ^(no path prefix needed^).
exit /b 0

:require_windows_build_env
set "VSWHERE_LONG=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
if not exist "!VSWHERE_LONG!" (
  echo ERROR: vswhere.exe not found at:
  echo   !VSWHERE_LONG!
  echo Install Visual Studio or Build Tools with the C++ workload, or use a machine where vswhere is present.
  exit /b 1
)
for %%A in ("!VSWHERE_LONG!") do set "VSWHERE=%%~sA"
set "VSINSTALL="
for /f "usebackq delims=" %%i in (`"!VSWHERE!" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "VSINSTALL=%%i"
if not defined VSINSTALL (
  echo ERROR: No Visual Studio installation with VC++ build tools found ^(component Microsoft.VisualStudio.Component.VC.Tools.x86.x64^).
  echo Install "Desktop development with C++" or the MSVC v143 toolset via Visual Studio Installer.
  exit /b 1
)
set "VSDEVCMD=%VSINSTALL%\Common7\Tools\VsDevCmd.bat"
if not exist "%VSDEVCMD%" (
  echo ERROR: VsDevCmd.bat not found:
  echo   %VSDEVCMD%
  exit /b 1
)
echo Initializing Visual Studio environment ^(VsDevCmd, amd64^)...
call "%VSDEVCMD%" -arch=amd64 -host_arch=amd64
if errorlevel 1 (
  echo ERROR: VsDevCmd.bat failed.
  exit /b 1
)
where cmake >nul 2>&1
if errorlevel 1 (
  echo ERROR: cmake not found on PATH. Native builds ^(e.g. llama-cpp-python^) need CMake.
  echo Install CMake from https://cmake.org/download/ and add it to PATH, then run this script again.
  exit /b 1
)
exit /b 0
