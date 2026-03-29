"""Shared parsing for experiment ``training_config.yaml`` files."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml

Approach = Literal["A", "B", "C", "D"]


@dataclass(frozen=True)
class ExperimentPromptConfig:
    cfg_path: Path
    dataset_dir: Path
    approach: Approach
    enable_thinking: bool
    chat_system_message_extra: str


def load_experiment_prompt_config(
    experiment_dir: Path,
    *,
    here: Path,
    label: str,
) -> ExperimentPromptConfig:
    cfg_path = experiment_dir / "training_config.yaml"
    if not cfg_path.is_file():
        raise SystemExit(f"{label}: missing {cfg_path}. Expected stage-6 experiment dir config.")

    cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    if not isinstance(cfg, dict):
        raise SystemExit(f"{label}: invalid training_config.yaml (not a YAML mapping): {cfg_path}")

    approach = cfg.get("approach")
    if approach not in ("A", "B", "C", "D"):
        raise SystemExit(f"{label}: training_config.yaml must set approach: A|B|C|D (got {approach!r})")

    raw_dataset_dir = cfg.get("dataset_dir")
    if not isinstance(raw_dataset_dir, str) or not raw_dataset_dir.strip():
        raise SystemExit(f"{label}: training_config.yaml missing dataset_dir: {cfg_path}")
    dataset_dir = raw_dataset_dir.strip()
    dataset_path = (here / dataset_dir).resolve() if not Path(dataset_dir).is_absolute() else Path(dataset_dir).resolve()

    raw_enable_thinking = cfg.get("enable_thinking", False)
    if not isinstance(raw_enable_thinking, bool):
        raise SystemExit(
            f"{label}: training_config.yaml enable_thinking must be true/false (got {raw_enable_thinking!r})"
        )

    raw_chat_extra = cfg.get("chat_system_message_extra")
    if raw_chat_extra is None:
        chat_system_message_extra = ""
    elif isinstance(raw_chat_extra, str):
        chat_system_message_extra = raw_chat_extra.strip()
    else:
        raise SystemExit(
            f"{label}: training_config.yaml chat_system_message_extra must be a string (got {raw_chat_extra!r})"
        )

    return ExperimentPromptConfig(
        cfg_path=cfg_path,
        dataset_dir=dataset_path,
        approach=approach,
        enable_thinking=raw_enable_thinking,
        chat_system_message_extra=chat_system_message_extra,
    )
