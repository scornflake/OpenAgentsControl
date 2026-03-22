# Dot-source into the current session:  . .\activate-venv.ps1
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$activate = Join-Path $PSScriptRoot '.venv\Scripts\Activate.ps1'
if (-not (Test-Path -LiteralPath $activate)) {
    Write-Error 'No .venv found. Run .\setup-venv.cmd or ./setup-venv.zsh first.'
    exit 1
}
. $activate
Write-Host 'Virtual environment active in this PowerShell session.'
