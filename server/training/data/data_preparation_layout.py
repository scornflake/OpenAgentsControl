"""Layout helpers for dataset experiment folders (``configuration.yaml``).

Single source of truth for finding and loading the frozen config from an
experiment directory.  Both the writer (select-answers / stage 3) and
downstream readers (export-sft, visualize-experiment) import from here so
prompt-path resolution logic is never duplicated.

Frozen config layout
--------------------
    data/datasets/<name>/
        configuration.yaml             ← frozen; all prompt paths are basenames
        select_answer_system.txt
        select_answer_user.txt
        question_quality_system.txt
        question_quality_user.txt
        (summarize prompts if approach == summarize)
        sharegpt.jsonl                 ← primary output
        stage_2_audit.jsonl            ← audit artifact
"""

from __future__ import annotations

import copy
import sys
from pathlib import Path
from typing import Any

import yaml

from training.data.dataset_config import DatasetConfigError, validate_dataset_config

# Gold-selection audit log: Phase 2 name vs legacy on-disk name.
AUDIT_JSONL_PRIMARY_NAME = "stage_2_audit.jsonl"
AUDIT_JSONL_LEGACY_NAME = "answers.jsonl"


def resolve_audit_jsonl_path(exp_dir: Path, *, tool_name: str) -> Path:
    """Return the path to the dataset audit JSONL, preferring Phase 2 naming.

    Uses ``stage_2_audit.jsonl`` when present; otherwise ``answers.jsonl`` with a
    deprecation warning to stderr. Exits the process if neither file exists.
    """
    exp_dir = exp_dir.resolve()
    primary = exp_dir / AUDIT_JSONL_PRIMARY_NAME
    if primary.is_file():
        return primary
    legacy = exp_dir / AUDIT_JSONL_LEGACY_NAME
    if legacy.is_file():
        print(
            f"{tool_name}: using legacy {AUDIT_JSONL_LEGACY_NAME}; "
            f"rename to {AUDIT_JSONL_PRIMARY_NAME} when convenient.",
            file=sys.stderr,
        )
        return legacy
    print(
        f"{tool_name}: neither {AUDIT_JSONL_PRIMARY_NAME} nor {AUDIT_JSONL_LEGACY_NAME} "
        f"found under {exp_dir}",
        file=sys.stderr,
    )
    raise SystemExit(1)


# Keys shared with legacy tooling (e.g. compare-processed); frozen configs use
# ``configuration.yaml`` with ``schema_version: 2`` and additional Phase 2 keys.
ANSWER_SELECTION_REQUIRED_KEYS: frozenset[str] = frozenset({
    "experiment",
    "provider",
    "generation",
    "system_prompt_file",
    "user_prompt_file",
    "input",
    "agent_ids_config",
})


def find_answer_selection_config(exp_dir: Path) -> Path:
    """Return ``exp_dir / configuration.yaml`` if present and valid (schema v2).

    Raises ``SystemExit`` when the file is missing or fails validation.
    """
    path = exp_dir / "configuration.yaml"
    if not path.is_file():
        print(
            f"dataset config: no configuration.yaml in {exp_dir}\n"
            "  Run select-answers with a valid configuration.yaml (schema_version: 2).",
            file=sys.stderr,
        )
        raise SystemExit(1)
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(doc, dict):
            raise DatasetConfigError(f"{path} root must be a YAML mapping")
        validate_dataset_config(doc, path=path)
    except DatasetConfigError as e:
        print(f"dataset config: {e}", file=sys.stderr)
        raise SystemExit(1) from e
    except Exception as e:
        print(f"dataset config: failed to read {path}: {e}", file=sys.stderr)
        raise SystemExit(1) from e
    return path


def load_answer_selection_config(exp_dir: Path) -> dict[str, Any]:
    """Find and load the frozen answer-selection config from *exp_dir*.

    Equivalent to ``yaml.safe_load(find_answer_selection_config(exp_dir).read_text())``,
    with clear error messages on failure.
    """
    path = find_answer_selection_config(exp_dir)
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        print(f"select-answers: {path} root must be a YAML mapping", file=sys.stderr)
        raise SystemExit(1)
    return doc


def resolve_prompt_paths(cfg: dict[str, Any], exp_dir: Path) -> tuple[Path, Path]:
    """Return ``(system_prompt_path, user_prompt_path)`` resolved inside *exp_dir*.

    Works with both the frozen config (prompt paths are bare basenames) and the
    source config (prompt paths are relative repo paths like
    ``config/prompts/select_answer_system.txt``) — in either case, only the
    basename is used for resolution.
    """
    sys_name = Path(cfg["system_prompt_file"]).name
    usr_name = Path(cfg["user_prompt_file"]).name
    return exp_dir / sys_name, exp_dir / usr_name


def rewrite_prompt_paths(cfg: dict[str, Any]) -> dict[str, Any]:
    """Return a shallow copy of *cfg* with prompt paths replaced by bare basenames."""
    result = copy.copy(cfg)
    result["system_prompt_file"] = Path(cfg["system_prompt_file"]).name
    result["user_prompt_file"] = Path(cfg["user_prompt_file"]).name
    return result
