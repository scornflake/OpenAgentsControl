"""Resolve `skills/.env` and load dotenv regardless of cwd."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

_SKILLS_ROOT = Path(__file__).resolve().parent.parent


def skills_root() -> Path:
    """Directory containing `pyproject.toml` and `.env` for this package."""
    return _SKILLS_ROOT


def default_env_file() -> Path:
    return _SKILLS_ROOT / ".env"


def load_swb_env(env_file: Path | None = None) -> Path:
    """
    Load key=value pairs into the process environment (does not override existing vars).

    Returns the path that was loaded (whether or not the file existed).
    """
    path = env_file if env_file is not None else default_env_file()
    load_dotenv(path, override=False)
    return path
