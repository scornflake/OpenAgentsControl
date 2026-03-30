"""Layout helpers for answer-selection / dataset-config experiment folders.

Single source of truth for finding and loading the frozen config from an
experiment directory.  Both the writer (select-answers / stage 3) and all
downstream readers (export-sft, visualize-experiment) import from here so
prompt-path resolution logic is never duplicated.

**Phase 2 note:** New experiments use ``configuration.yaml`` (schema v2) and
are created by ``init_prepared_dataset_v2`` in ``select_answers.py``.  The
helpers below support BOTH the legacy ``answer_selection.yaml`` (schema v1)
**and** the new ``configuration.yaml`` (schema v2) so downstream tools
(export-sft, visualize-experiment) work with either folder layout during the
transition.

Frozen config contract (legacy)
--------------------------------
    data/datasets/<name>/
        answer_selection.yaml          ← frozen; prompt paths are basenames
        select_answer_system.txt       ← frozen copy
        select_answer_user.txt         ← frozen copy
        answers.jsonl

Frozen config contract (Phase 2)
---------------------------------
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

# Keys that every answer-selection config (source or frozen) must contain.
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
    """Return the path of the frozen config YAML inside *exp_dir*.

    Prefers ``configuration.yaml`` (Phase 2 / schema v2) over
    ``answer_selection.yaml`` (legacy / schema v1).  Falls back to scanning
    all ``*.yaml`` files for any that satisfy :data:`ANSWER_SELECTION_REQUIRED_KEYS`.

    Raises ``SystemExit`` with a descriptive message when no valid file is found.
    """
    # Phase 2: try configuration.yaml first
    phase2 = exp_dir / "configuration.yaml"
    if phase2.is_file():
        try:
            doc = yaml.safe_load(phase2.read_text(encoding="utf-8"))
            if isinstance(doc, dict) and ANSWER_SELECTION_REQUIRED_KEYS.issubset(doc.keys()):
                return phase2
        except Exception:
            pass

    # Legacy: prefer answer_selection.yaml, then scan
    candidates = sorted(exp_dir.glob("*.yaml"))
    preferred = exp_dir / "answer_selection.yaml"
    if preferred in candidates:
        candidates = [preferred] + [c for c in candidates if c != preferred]

    for path in candidates:
        if path == phase2:
            continue  # already tried above
        try:
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(doc, dict) and ANSWER_SELECTION_REQUIRED_KEYS.issubset(doc.keys()):
            return path

    print(
        f"select-answers: no valid config found in {exp_dir}\n"
        f"  Expected configuration.yaml or answer_selection.yaml with keys: "
        f"{', '.join(sorted(ANSWER_SELECTION_REQUIRED_KEYS))}\n"
        "  Re-seed by deleting the experiment folder and running select-answers again.",
        file=sys.stderr,
    )
    raise SystemExit(1)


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
    """Return a shallow copy of *cfg* with prompt paths replaced by bare basenames.

    Used by ``init_prepared_dataset`` before writing the frozen config snapshot so the
    YAML only references files that sit alongside it in the experiment folder.
    """
    result = copy.copy(cfg)
    result["system_prompt_file"] = Path(cfg["system_prompt_file"]).name
    result["user_prompt_file"] = Path(cfg["user_prompt_file"]).name
    return result
