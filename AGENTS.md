# Agent notes

## Commands

- Run tests from `server/` with `./test.zsh` (uses `.venv/bin/python` if present)
- Shell scripts in `server/*.zsh` assume working directory is `server/`
- Python entrypoints: `python -m training.train`, `python -m training.data`, `python -m training.zendesk`

## Architecture

- **Python package**: `training/` (ingest, data prep, export, train/eval)
- **Shell scripts**: numbered `*.zsh` files for pipeline stages; keep thin (paths/env only)
- **Data flow**: `data/datasets/<experiment>/chatml.jsonl` → stage 5 SFT JSONL → training
- **Training runs**: live in `data/experiments/<train_name>/` with `training_config.yaml` pointing to dataset dir

## Key conventions

- Prefer DRY: shared functions over duplicate logic across CLI/config
- No backwards compatibility for obsolete paths/flags; update scripts/docs together
- Tests use unittest, run from `server/` or with PYTHONPATH set
- Concise code: short functions, early returns, minimal abstraction until second use case

## WSL2 (critical)

- **All shell commands must run inside WSL2** — never PowerShell or cmd
- Path mapping: `d:\Development\ai\support-trainer` → `/mnt/d/Development/ai/support-trainer`
- VENV_DIR redirects venv to native ext4 filesystem for performance
- Run `./validate-wsl.zsh` if environment seems broken
