#!/usr/bin/env zsh
# Run from the server/ directory to check that the WSL2 environment is ready for training.
# Each check prints PASS or FAIL with a short explanation.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"

_pass() { printf '\033[32mPASS\033[0m  %s\n' "$1" }
_fail() { printf '\033[31mFAIL\033[0m  %s\n' "$1"; FAILED=1 }
_info() { printf '      %s\n' "$1" }

FAILED=0

echo
echo "=== WSL2 environment validation ==="
echo

# ── 1. Running inside WSL2 ────────────────────────────────────────────────────
if grep -qi microsoft /proc/version 2>/dev/null; then
  _pass "Running inside WSL2"
else
  _fail "Not running inside WSL2 — this script is only needed on Windows/WSL2"
fi

# ── 2. VENV_DIR is set and points to a native WSL2 path ──────────────────────
if [[ -z "${VENV_DIR:-}" ]]; then
  _fail "VENV_DIR is not set"
  _info "Run: cd repo root && direnv allow && cd server && direnv allow"
  _info "Or:  export VENV_DIR=~/.venvs/support-trainer"
elif [[ "$VENV_DIR" == /mnt/* ]]; then
  _fail "VENV_DIR points to the Windows filesystem ($VENV_DIR)"
  _info "It must be a native WSL2 path such as ~/.venvs/support-trainer"
else
  _pass "VENV_DIR is set to a native WSL2 path: $VENV_DIR"
fi

# ── 3. .envrc files have LF line endings ─────────────────────────────────────
_check_lf() {
  local f="$1" label="$2"
  if [[ ! -f "$f" ]]; then
    _fail "$label not found: $f"
    return
  fi
  if file "$f" | grep -q CRLF; then
    _fail "$label has CRLF line endings — run: dos2unix $f"
  else
    _pass "$label has LF line endings"
  fi
}
_check_lf "$(dirname "$HERE")/.envrc"        "repo .envrc"
_check_lf "$HERE/.envrc"                     "server/.envrc"

# ── 4. server/.venv exists and is a symlink ───────────────────────────────────
VENV_LINK="$HERE/.venv"
if [[ -L "$VENV_LINK" ]]; then
  TARGET="$(readlink -f "$VENV_LINK")"
  _pass "server/.venv is a symlink → $TARGET"
  if [[ "$TARGET" == /mnt/* ]]; then
    _fail "Symlink target is on the Windows filesystem — re-run setup-venv.zsh with VENV_DIR set correctly"
  fi
elif [[ -d "$VENV_LINK" ]]; then
  _fail "server/.venv is a real directory (not a symlink) — venv is on the slow Windows filesystem"
  _info "Set VENV_DIR and re-run ./setup-venv.zsh to move it"
else
  _fail "server/.venv does not exist — run ./setup-venv.zsh"
fi

# ── 5. Python in the venv works ───────────────────────────────────────────────
VENV_PY="$HERE/.venv/bin/python"
if [[ ! -x "$VENV_PY" ]]; then
  _fail "No executable python at $VENV_PY"
else
  if PY_VER="$("$VENV_PY" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"; then
    _pass "Python $PY_VER found in venv"
  else
    _fail "Python in venv failed to run"
  fi
fi

# ── 6. nvidia-smi (GPU driver forwarding) ─────────────────────────────────────
if command -v nvidia-smi &>/dev/null && nvidia-smi &>/dev/null; then
  GPU_NAME="$(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null | head -1)"
  _pass "nvidia-smi OK — GPU: ${GPU_NAME:-unknown}"
else
  _fail "nvidia-smi failed — NVIDIA Windows driver 525+ required, or GPU not present"
fi

# ── 7. PyTorch CUDA ───────────────────────────────────────────────────────────
if [[ -x "$VENV_PY" ]]; then
  CUDA_CHECK="$("$VENV_PY" -c "
import torch, sys
avail = torch.cuda.is_available()
if not avail:
    print('FAIL')
    sys.exit(1)
name  = torch.cuda.get_device_name(0)
vram  = round(torch.cuda.get_device_properties(0).total_memory / 1e9, 1)
bf16  = torch.cuda.is_bf16_supported()
print(f'OK|{name}|{vram}|{bf16}')
" 2>/dev/null)"
  if [[ "$CUDA_CHECK" == OK* ]]; then
    IFS='|' read -r _ gpu_name vram bf16 <<< "$CUDA_CHECK"
    _pass "torch.cuda.is_available() = True"
    _info "GPU:   $gpu_name"
    _info "VRAM:  ${vram} GB"
    _info "bf16:  $bf16"
  else
    _fail "torch.cuda.is_available() = False"
    _info "PyTorch cannot see the GPU — check nvidia-smi and CUDA installation"
  fi
else
  _info "Skipping PyTorch CUDA check (python not available)"
fi

# ── Summary ───────────────────────────────────────────────────────────────────
echo
if [[ $FAILED -eq 0 ]]; then
  printf '\033[32mAll checks passed — environment is ready.\033[0m\n'
else
  printf '\033[31mOne or more checks failed — see above.\033[0m\n'
fi
echo
