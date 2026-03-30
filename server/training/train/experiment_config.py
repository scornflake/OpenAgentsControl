"""Shared parsing for experiment ``training_config.yaml`` files."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml

Approach = Literal["multi-turn", "summarize"]


@dataclass(frozen=True)
class ExperimentPromptConfig:
    cfg_path: Path
    dataset_dir: Path
    dataset_dir_rel: str
    base_model: str
    approach: Approach
    enable_thinking: bool
    chat_system_message_extra: str
    summarise_endpoint: str | None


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

    raw_approach = cfg.get("approach")
    if raw_approach in ("C", "multi-turn"):
        approach: Approach = "multi-turn"
    elif raw_approach in ("D", "summarize"):
        approach = "summarize"
    elif raw_approach in ("A", "B"):
        raise SystemExit(
            f"{label}: training_config.yaml approach A/B are retired; set approach: multi-turn or summarize "
            f"(see docs/plans/ingest_refactor_legacy_cleanup.md). Got {raw_approach!r}."
        )
    else:
        raise SystemExit(
            f"{label}: training_config.yaml must set approach: multi-turn | summarize "
            f"(legacy C→multi-turn, D→summarize accepted; got {raw_approach!r})"
        )

    raw_dataset_dir = cfg.get("dataset_dir")
    if not isinstance(raw_dataset_dir, str) or not raw_dataset_dir.strip():
        raise SystemExit(f"{label}: training_config.yaml missing dataset_dir: {cfg_path}")
    dataset_dir_rel = raw_dataset_dir.strip()
    dataset_path = (
        (here / dataset_dir_rel).resolve() if not Path(dataset_dir_rel).is_absolute() else Path(dataset_dir_rel).resolve()
    )

    raw_base_model = cfg.get("base_model")
    if not isinstance(raw_base_model, str) or not raw_base_model.strip():
        raise SystemExit(f"{label}: training_config.yaml missing or empty base_model: {cfg_path}")
    base_model = raw_base_model.strip()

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

    raw_summarise_endpoint = cfg.get("summarise_endpoint")
    if raw_summarise_endpoint is None:
        summarise_endpoint: str | None = None
    elif isinstance(raw_summarise_endpoint, str) and raw_summarise_endpoint.strip():
        summarise_endpoint = raw_summarise_endpoint.strip()
    else:
        raise SystemExit(
            f"{label}: training_config.yaml summarise_endpoint must be a non-empty string (got {raw_summarise_endpoint!r})"
        )

    return ExperimentPromptConfig(
        cfg_path=cfg_path,
        dataset_dir=dataset_path,
        dataset_dir_rel=dataset_dir_rel,
        base_model=base_model,
        approach=approach,
        enable_thinking=raw_enable_thinking,
        chat_system_message_extra=chat_system_message_extra,
        summarise_endpoint=summarise_endpoint,
    )
