#!/usr/bin/env zsh
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

# Prefer Miniconda / active conda (versioned binaries first: base "python3" is often 3.8 while
# python3.12 lives next to it), then python3.12 … python3.9, then python3.
# Training deps (e.g. unsloth-mlx) require Python >= 3.9.
_py_meets_min() {
  local p="$1"
  if [[ "$p" != /* ]]; then
    p=$(command -v "$p" 2>/dev/null) || return 1
  fi
  [[ -x "$p" ]] && "$p" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null
}

# Append e.g. .../bin/python3.12 before .../bin/python3 (conda often keeps older python3).
_add_conda_root_candidates() {
  local root="$1"
  [[ -z "$root" || ! -d "$root/bin" ]] && return
  local v
  for v in 3.12 3.11 3.10 3.9; do
    [[ -x "$root/bin/python${v}" ]] && candidates+=( "$root/bin/python${v}" )
  done
  [[ -x "$root/bin/python3" ]] && candidates+=( "$root/bin/python3" )
}

candidates=()
_add_conda_root_candidates /opt/miniconda3
if [[ -n "${CONDA_PREFIX:-}" && "${CONDA_PREFIX}" != "/opt/miniconda3" ]]; then
  _add_conda_root_candidates "${CONDA_PREFIX}"
fi
candidates+=( python3.12 python3.11 python3.10 python3.9 python3 )

VENV_PY_BASE=""
for c in $candidates; do
  if _py_meets_min "$c"; then
    VENV_PY_BASE="$c"
    break
  fi
done

if [[ -z "$VENV_PY_BASE" ]]; then
  echo "ERROR: No Python 3.9+ interpreter found." >&2
  echo "Checked: /opt/miniconda3/bin/python3.12 … python3.9 and python3, \$CONDA_PREFIX (if set)," >&2
  echo "  then python3.12 … python3.9 and python3 on PATH." >&2
  echo "Install Python 3.9+ (e.g. \`conda install python=3.12\`, Homebrew python@3.12) or fix PATH." >&2
  exit 1
fi

# Resolve to absolute path for clearer logs and stable re-exec
if [[ "$VENV_PY_BASE" != /* ]]; then
  VENV_PY_BASE=$(command -v "$VENV_PY_BASE")
fi

# If VENV_DIR is set, create the venv there and symlink .venv -> VENV_DIR.
# This is useful on WSL2 where the project lives on /mnt/... (Windows filesystem)
# but the venv should live on the native Linux filesystem for I/O performance.
# On macOS/native Linux leave VENV_DIR unset and the venv is created in-place as .venv.
if [[ -n "${VENV_DIR:-}" ]]; then
  VENV_REAL="${VENV_DIR}"
  mkdir -p "$(dirname "$VENV_REAL")"
  echo "VENV_DIR is set: creating venv at $VENV_REAL"
else
  VENV_REAL="$HERE/.venv"
fi

echo "Creating venv with: $VENV_PY_BASE -m venv --clear $VENV_REAL"
"$VENV_PY_BASE" -m venv --clear "$VENV_REAL"

if [[ -n "${VENV_DIR:-}" ]]; then
  echo "Linking $HERE/.venv -> $VENV_REAL"
  rm -rf "$HERE/.venv"
  ln -sfn "$VENV_REAL" "$HERE/.venv"
fi

VENV_PY="$HERE/.venv/bin/python"
if [[ ! -x "$VENV_PY" ]]; then
  echo "ERROR: .venv was not created successfully." >&2
  exit 1
fi

if ! "$VENV_PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then
  echo "ERROR: .venv uses Python < 3.9 (found $("$VENV_PY" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")'))." >&2
  echo "Remove server/.venv (and \$VENV_DIR if set) then install a 3.9+ interpreter." >&2
  exit 1
fi

echo "Upgrading pip..."
"$VENV_PY" -m pip install --upgrade pip
echo "Installing requirements.txt..."
if ! "$VENV_PY" -m pip install -r requirements.txt; then
  echo "" >&2
  echo "ERROR: pip install failed." >&2
  exit 1
fi

echo
echo "Requirements installed."
if [[ -n "${VENV_DIR:-}" ]]; then
  echo "Venv created at: $VENV_REAL  (symlinked from $HERE/.venv)"
fi
echo
echo "Activate:  source ./activate-venv.zsh"
echo "After activation, python and pip use the project venv (no path prefix needed)."
