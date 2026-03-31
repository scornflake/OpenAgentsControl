"""Dataset configuration loader for ``configuration.yaml`` (Phase 2 replacement for answer_selection.yaml).

``configuration.yaml`` extends the old answer-selection config with:
- ``approach``: required enum — ``multi-turn`` | ``summarize``
- ``drop_short_gold_min_chars``: optional int, default 50 (drop gold < N chars when enabled)
- Optional prompt file overrides for quality grading.

The ``schema_version`` field must be 2.

Frozen config contract (same as before, new filename):
    data/datasets/<experiment>/
        configuration.yaml          ← frozen snapshot (prompt paths are bare basenames)
        select_answer_system.txt
        select_answer_user.txt
        question_quality_system.txt
        question_quality_user.txt
        chatml.jsonl                ← primary output (replaces answers.jsonl as authoritative)
        stage_2_audit.jsonl         ← debug/audit artifact (LLM gold selection record)
"""

from __future__ import annotations

import copy
import sys
from pathlib import Path
from typing import Any, Literal

import yaml

# Approach enum values.
APPROACH_MULTI_TURN: Literal["multi-turn"] = "multi-turn"
APPROACH_SUMMARIZE: Literal["summarize"] = "summarize"
VALID_APPROACHES: frozenset[str] = frozenset({APPROACH_MULTI_TURN, APPROACH_SUMMARIZE})

# Required top-level keys for a valid configuration.yaml.
DATASET_CONFIG_REQUIRED_KEYS: frozenset[str] = frozenset({
    "schema_version",
    "approach",
    "experiment",
    "provider",
    "generation",
    "system_prompt_file",
    "user_prompt_file",
    "input",
    "agent_ids_config",
})

# Default values for optional fields.
DEFAULT_DROP_SHORT_GOLD_MIN_CHARS: int = 50

# Default prompt file paths (relative to server root), overridable in config.
DEFAULT_QUALITY_SYSTEM_PROMPT: str = "config/prompts/question_quality_system.txt"
DEFAULT_QUALITY_USER_PROMPT: str = "config/prompts/question_quality_user.txt"


class DatasetConfigError(ValueError):
    """Raised when a configuration.yaml is invalid."""


def validate_dataset_config(cfg: dict[str, Any], *, path: Path | None = None) -> None:
    """Raise ``DatasetConfigError`` if *cfg* is not a valid dataset configuration.

    Checks:
    - All required keys are present.
    - ``schema_version`` is 2.
    - ``approach`` is one of the valid enum values.
    """
    loc = f" in {path}" if path else ""
    missing = DATASET_CONFIG_REQUIRED_KEYS - cfg.keys()
    if missing:
        raise DatasetConfigError(
            f"configuration.yaml{loc} missing required keys: {', '.join(sorted(missing))}"
        )
    sv = cfg.get("schema_version")
    if sv != 2:
        raise DatasetConfigError(
            f"configuration.yaml{loc} schema_version must be 2, got {sv!r}"
        )
    approach = cfg.get("approach")
    if approach not in VALID_APPROACHES:
        raise DatasetConfigError(
            f"configuration.yaml{loc} approach must be one of "
            f"{sorted(VALID_APPROACHES)}, got {approach!r}"
        )


def load_dataset_config(path: Path) -> dict[str, Any]:
    """Load and validate a ``configuration.yaml`` file.

    Raises ``DatasetConfigError`` on validation failure.
    Raises ``SystemExit`` with a descriptive message on I/O errors (consistent
    with the old ``load_answer_selection_config`` behavior).
    """
    if not path.is_file():
        print(f"dataset-config: not found: {path}", file=sys.stderr)
        raise SystemExit(1)
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"dataset-config: failed to parse {path}: {e}", file=sys.stderr)
        raise SystemExit(1)
    if not isinstance(doc, dict):
        raise DatasetConfigError(f"configuration.yaml root must be a YAML mapping (got {type(doc).__name__})")
    validate_dataset_config(doc, path=path)
    return doc


def find_dataset_config(exp_dir: Path) -> Path:
    """Return the path of the frozen ``configuration.yaml`` inside *exp_dir*.

    Raises ``SystemExit`` with a descriptive message when no valid file is found.
    """
    preferred = exp_dir / "configuration.yaml"
    if preferred.is_file():
        try:
            doc = yaml.safe_load(preferred.read_text(encoding="utf-8"))
            if isinstance(doc, dict) and DATASET_CONFIG_REQUIRED_KEYS.issubset(doc.keys()):
                return preferred
        except Exception:
            pass

    print(
        f"dataset-config: no valid configuration.yaml found in {exp_dir}\n"
        f"  Expected configuration.yaml with keys: {', '.join(sorted(DATASET_CONFIG_REQUIRED_KEYS))}\n"
        "  Re-seed by deleting the experiment folder and running select-answers again.",
        file=sys.stderr,
    )
    raise SystemExit(1)


def resolve_prompt_paths_from_config(cfg: dict[str, Any], exp_dir: Path) -> tuple[Path, Path]:
    """Return ``(system_prompt_path, user_prompt_path)`` resolved inside *exp_dir*.

    Works with both frozen configs (bare basenames) and source configs (relative paths).
    """
    sys_name = Path(cfg["system_prompt_file"]).name
    usr_name = Path(cfg["user_prompt_file"]).name
    return exp_dir / sys_name, exp_dir / usr_name


def rewrite_prompt_paths_for_freeze(cfg: dict[str, Any]) -> dict[str, Any]:
    """Return a shallow copy of *cfg* with all ``*_file`` prompt paths replaced by bare basenames.

    Called before writing the frozen ``configuration.yaml`` snapshot.
    """
    result = copy.copy(cfg)
    for key in (
        "system_prompt_file",
        "user_prompt_file",
        "quality_system_prompt_file",
        "quality_user_prompt_file",
    ):
        if isinstance(result.get(key), str):
            result[key] = Path(result[key]).name
    return result


def get_drop_short_gold_min_chars(cfg: dict[str, Any]) -> int:
    """Return the ``drop_short_gold_min_chars`` threshold (default 50)."""
    v = cfg.get("drop_short_gold_min_chars", DEFAULT_DROP_SHORT_GOLD_MIN_CHARS)
    if not isinstance(v, int) or v < 0:
        return DEFAULT_DROP_SHORT_GOLD_MIN_CHARS
    return v
