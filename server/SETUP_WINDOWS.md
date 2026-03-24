# Windows Setup (WSL2)

Training requires CUDA. On Windows that means WSL2. Follow the steps below once per
machine, then run the validation script to confirm everything is working.

## Prerequisites

- Windows 10/11 with WSL2 enabled
- NVIDIA GPU with drivers **525+** installed on the *Windows* side
- Ubuntu 22.04 / 24.04 distro with Python 3.9+
- Install two tools inside WSL2:

```zsh
sudo apt install direnv dos2unix
```

## Quick start

```zsh
# 1. Hook direnv into your shell (once per machine)
echo 'eval "$(direnv hook zsh)"' >> ~/.zshrc && source ~/.zshrc

# 2. Fix line endings on the .envrc files (see note below)
dos2unix /mnt/d/Development/ai/support-trainer/.envrc
dos2unix /mnt/d/Development/ai/support-trainer/server/.envrc

# 3. Allow direnv — sets VENV_DIR automatically for WSL2
cd /mnt/d/Development/ai/support-trainer
direnv allow
cd server
direnv allow

# 4. Confirm VENV_DIR is pointing at the native WSL2 filesystem
echo $VENV_DIR   # expected: /home/<you>/.venvs/support-trainer

# 5. Create the venv and install all dependencies
./setup-venv.zsh

# 6. Validate the environment
./validate-wsl.zsh
```

A green "All checks passed" means you're ready to train.

## Validation script

`validate-wsl.zsh` can be re-run at any time. It checks:

| Check | What it verifies |
|---|---|
| Running inside WSL2 | `/proc/version` contains "microsoft" |
| `VENV_DIR` is set | direnv loaded the root `.envrc` correctly |
| `VENV_DIR` is on native filesystem | Not under `/mnt/...` |
| `.envrc` line endings | Both files are LF, not CRLF |
| `server/.venv` is a symlink | Venv lives on native filesystem via symlink |
| Python works | Venv python runs and reports its version |
| `nvidia-smi` | GPU driver forwarding from Windows is active |
| PyTorch CUDA | `torch.cuda.is_available()` is True, reports GPU/VRAM/bf16 |

## Why the venv lives outside the project

The project files live on the Windows filesystem (`/mnt/d/...`). The WSL2↔Windows
filesystem bridge (Plan 9/9P) is fine for reading source files but is 10–20x slower than
native for the thousands of small writes that `pip install` does.

`setup-venv.zsh` respects a `VENV_DIR` environment variable: when set, it creates the
venv at that path and leaves a symlink at `server/.venv` so every script works unchanged.
`VENV_DIR` is set automatically by `.envrc` when WSL2 is detected.

## The CRLF problem

The `.envrc` files are edited on Windows (via Cursor) and saved with CRLF (`\r\n`) line
endings. WSL2/zsh cannot execute files with CRLF — you will see errors like:

```
./.envrc:4: $'\r': command not found
```

**Fix:** run `dos2unix` on both files (step 2 above). You need to repeat this any time
Cursor edits either `.envrc` file. The `.gitattributes` enforces `eol=lf` for these files
so `git checkout` produces correct line endings, but in-place edits via Cursor bypass git.

## direnv: common issues

**`VENV_DIR` is empty after `direnv allow`**  
The WSL2 auto-detection in `.envrc` failed. Set it manually:

```zsh
export VENV_DIR=~/.venvs/support-trainer
# Or add to ~/.zshrc for a permanent fallback:
echo 'export VENV_DIR=~/.venvs/support-trainer' >> ~/.zshrc
```

**Changes to `.envrc` are ignored**  
direnv blocks any modified `.envrc` until re-approved. Re-run `direnv allow` from the
relevant directory after every edit.

**`server/.envrc` doesn't inherit `VENV_DIR`**  
direnv loads only the nearest `.envrc`. `server/.envrc` calls `source_up_if_exists` to
pull in the parent environment. If `VENV_DIR` is still missing in `server/`, check that
the root `.envrc` has no CRLF errors and was allowed.

## Re-running setup

```zsh
# Make sure VENV_DIR is still set before rebuilding
echo $VENV_DIR   # must be non-empty
./setup-venv.zsh
```

## macOS / native Linux

Leave `VENV_DIR` unset. `setup-venv.zsh` creates the venv in-place at `server/.venv`.
Nothing else changes.
