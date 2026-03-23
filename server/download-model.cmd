@echo off
REM Download GGUF weights from a Hugging Face model page into models/<repo-name>/
REM Usage: download-model.cmd "https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF"
REM        download-model.cmd Qwen/Qwen2.5-7B-Instruct-GGUF --include "*q5_k_m*.gguf"
REM Extra args are forwarded to training\download_hf_gguf.py

cd /d "%~dp0"

set "PY=%~dp0.venv\Scripts\python.exe"

if exist "%PY%" (
  "%PY%" "%~dp0training\download_hf_gguf.py" %*
) else (
  python "%~dp0training\download_hf_gguf.py" %*
)
