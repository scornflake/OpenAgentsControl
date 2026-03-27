#!/usr/bin/env bash
# Install NVIDIA CUDA toolkit (nvcc) on Ubuntu, including under WSL2.
#
# Use case: building Python CUDA extensions (e.g. causal-conv1d) that match
# PyTorch wheels built with CUDA 13.x (e.g. torch 2.11+cu130).
#
# Prerequisites:
#   - Ubuntu 20.04 / 22.04 / 24.04 (WSL2 or native)
#   - sudo
#   - For GPU *runtime*, the NVIDIA driver must be installed (on WSL2: Windows driver + WSL CUDA support).
#
# Usage:
#   chmod +x scripts/setup_cuda_nvcc_wsl2.sh
#   ./scripts/setup_cuda_nvcc_wsl2.sh
#
# Optional environment:
#   CUDA_TOOLKIT_META=cuda-toolkit-13-0   # default; full toolkit (~few GB)
#   CUDA_TOOLKIT_META=cuda-nvcc-13-0       # smaller: compiler only (may fail some pip builds)
#
set -euo pipefail

KEYRING_DEB_BASENAME="cuda-keyring_1.1-1_all.deb"
KEYRING_BASE="https://developer.download.nvidia.com/compute/cuda/repos"

if [[ -f /proc/version ]] && grep -qi microsoft /proc/version; then
  echo "Note: Microsoft WSL2 detected."
fi

if [[ "${EUID:-}" -eq 0 ]]; then
  echo "Run as a normal user; the script will use sudo where needed." >&2
  exit 1
fi

if [[ ! -r /etc/os-release ]]; then
  echo "Cannot read /etc/os-release; not a supported OS." >&2
  exit 1
fi
# shellcheck source=/dev/null
source /etc/os-release

if [[ "${ID:-}" != "ubuntu" ]]; then
  echo "This script targets Ubuntu only (found ID=${ID:-unknown})." >&2
  exit 1
fi

VER="${VERSION_ID:-}"
case "${VER}" in
  20.04) REPO="ubuntu2004" ;;
  22.04) REPO="ubuntu2204" ;;
  24.04) REPO="ubuntu2404" ;;
  *)
    echo "Unsupported Ubuntu VERSION_ID=${VER} (need 20.04, 22.04, or 24.04)." >&2
    exit 1
    ;;
esac

CUDA_TOOLKIT_META="${CUDA_TOOLKIT_META:-cuda-toolkit-13-0}"

KEYRING_URL="${KEYRING_BASE}/${REPO}/x86_64/${KEYRING_DEB_BASENAME}"
TMP_DEB="$(mktemp "/tmp/${KEYRING_DEB_BASENAME}.XXXXXX")"
cleanup() { rm -f "${TMP_DEB}"; }
trap cleanup EXIT

echo "Installing NVIDIA apt keyring and CUDA packages from:"
echo "  ${KEYRING_URL}"
echo "  meta package: ${CUDA_TOOLKIT_META}"
echo

if ! command -v wget >/dev/null 2>&1; then
  sudo apt-get update
  sudo apt-get install -y wget
fi

wget -qO "${TMP_DEB}" "${KEYRING_URL}"
sudo dpkg -i "${TMP_DEB}"

sudo apt-get update
sudo apt-get install -y "${CUDA_TOOLKIT_META}"

# nvcc is often under /usr/local/cuda-13.0/bin (not always on PATH for this shell).
if ! command -v nvcc &>/dev/null; then
  for d in /usr/local/cuda-13.0/bin /usr/local/cuda/bin; do
    if [[ -x "${d}/nvcc" ]]; then
      export PATH="${d}:${PATH}"
      break
    fi
  done
fi

if ! command -v nvcc &>/dev/null; then
  echo "nvcc not found after install. Try: ls /usr/local/cuda*/bin/nvcc" >&2
  exit 1
fi

NVCC_PATH="$(readlink -f "$(command -v nvcc)" 2>/dev/null || command -v nvcc)"
CUDA_ROOT="$(dirname "$(dirname "${NVCC_PATH}")")"
echo
echo "nvcc: $(command -v nvcc)"
nvcc --version
echo
echo "CUDA root (detected): ${CUDA_ROOT}"
echo
echo "Add this to ~/.bashrc or ~/.zshrc (adjust version if your path differs):"
echo "  export PATH=\"${CUDA_ROOT}/bin:\\\$PATH\""
echo "  export LD_LIBRARY_PATH=\"${CUDA_ROOT}/lib64:\\\${LD_LIBRARY_PATH:-}\""
echo
echo "Then: source ~/.bashrc  (or open a new shell) and retry:"
echo "  pip install causal-conv1d --no-cache-dir"
echo
