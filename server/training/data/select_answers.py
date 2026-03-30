"""Stage 3 / Phase 2 ingest pipeline: normalize, select gold, grade quality, produce ShareGPT.

**Phase 2 entry point:** ``run_select_answers`` auto-detects ``configuration.yaml``
(contains an ``approach`` field) and routes to the new Phase 2 pipeline which:

1. Normalizes each comment through the Phase 1 ``training.ingest`` pipeline
   (HTML strip → Talon → body strip → PII → subject merge).
2. Sends normalized comments to the LLM to select the gold reply.
3. Grades the quality of the normalized ``comment[0]`` via a second LLM call.
4. Builds and writes a ShareGPT row to ``sharegpt.jsonl`` (primary artifact).
   For ``approach=summarize``, turns use ``ticket_summary`` / ``comments_summary``
   from the gold-selection JSON (no extra summarization LLM).
5. Also writes to ``stage_2_audit.jsonl`` for audit / backward-compat debugging.

``configuration.yaml`` must have ``schema_version: 2`` and an ``approach`` field
(``multi-turn`` | ``summarize``).  Old ``answer_selection.yaml`` files (schema v1)
continue to work via the legacy path.
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml
from tqdm import tqdm

from training.data.date_window import (
    DateWindowBounds,
    filter_tickets_by_date_window,
    format_date_window_header,
    parse_date_window_from_config,
)
from training.data.data_preparation_layout import (
    ANSWER_SELECTION_REQUIRED_KEYS,
    resolve_prompt_paths,
    rewrite_prompt_paths,
)
from training.data.dataset_config import (
    APPROACH_MULTI_TURN,
    APPROACH_SUMMARIZE,
    DEFAULT_QUALITY_SYSTEM_PROMPT,
    DEFAULT_QUALITY_USER_PROMPT,
    DatasetConfigError,
    get_drop_short_gold_min_chars,
    load_dataset_config,
    rewrite_prompt_paths_for_freeze,
)
from training.data.providers import get_provider
from training.data.select_answer_schema import parse_select_answer_json
from training.ingest.llm_steps import run_quality_grading
from training.ingest.sharegpt import build_multi_turn_row, build_summarize_row
from training.zendesk.authors_config import load_author_map

_NON_AGENT_FALLBACK_REASON_RE = re.compile(
    r"LLM chose non-agent comment\s+\d+\s*;\s*fell back to first agent comment\s+\d+",
    re.IGNORECASE,
)

# ---------------------------------------------------------------------------
# Config loading
# ---------------------------------------------------------------------------


def load_config(path: Path) -> dict[str, Any]:
    """Load a source config YAML.  Accepts both ``configuration.yaml`` (schema v2)
    and legacy ``answer_selection.yaml`` (schema v1) formats."""
    text = path.read_text(encoding="utf-8")
    cfg = yaml.safe_load(text)
    if not isinstance(cfg, dict):
        raise SystemExit(f"select-answers: config {path} root must be a YAML mapping")
    if cfg.get("schema_version") == 2 or "approach" in cfg:
        try:
            from training.data.dataset_config import validate_dataset_config
            validate_dataset_config(cfg, path=path)
        except DatasetConfigError as e:
            raise SystemExit(f"select-answers: {e}") from e
        return cfg
    # Legacy format (schema_version: 1 or missing)
    missing = ANSWER_SELECTION_REQUIRED_KEYS - cfg.keys()
    if missing:
        raise SystemExit(f"select-answers: config {path} missing keys: {', '.join(sorted(missing))}")
    return cfg


def _is_phase2_config(cfg: dict[str, Any]) -> bool:
    """True when the config contains an ``approach`` field (Phase 2 format)."""
    return "approach" in cfg


# ---------------------------------------------------------------------------
# Experiment folder initialisation (snapshots)
# ---------------------------------------------------------------------------

def init_prepared_dataset(cfg: dict[str, Any], cfg_path: Path) -> Path:
    """Create or resume a prepared dataset folder, returning its path.

    On first run, copies prompt files with their original basenames and writes
    a frozen config snapshot with ``system_prompt_file`` / ``user_prompt_file``
    rewritten to those bare basenames — making the folder self-contained.
    On resume, the existing frozen config (and its sibling prompt files) are used
    as-is.

    Source → destination:
        <cfg_path>                          → <exp_dir>/<cfg_path.name>
        cfg["system_prompt_file"]           → <exp_dir>/<basename>
        cfg["user_prompt_file"]             → <exp_dir>/<basename>
    """
    exp_name: str = cfg["experiment"]
    out_dir = Path("data/datasets") / exp_name
    out_dir.mkdir(parents=True, exist_ok=True)

    frozen_cfg_path = out_dir / cfg_path.name

    if not frozen_cfg_path.exists():
        src_system = Path(cfg["system_prompt_file"])
        src_user = Path(cfg["user_prompt_file"])

        if not src_system.is_file():
            raise SystemExit(
                f"select-answers: system_prompt_file not found: {src_system}\n"
                "  Create it or update system_prompt_file in the config."
            )
        if not src_user.is_file():
            raise SystemExit(
                f"select-answers: user_prompt_file not found: {src_user}\n"
                "  Create it or update user_prompt_file in the config."
            )
        if src_system.name == src_user.name:
            raise SystemExit(
                f"select-answers: system_prompt_file and user_prompt_file share the same "
                f"basename ({src_system.name}); they would overwrite each other in the "
                "experiment folder. Use distinct filenames."
            )

        shutil.copy2(src_system, out_dir / src_system.name)
        shutil.copy2(src_user, out_dir / src_user.name)
        frozen = rewrite_prompt_paths(cfg)
        frozen_cfg_path.write_text(
            yaml.dump(frozen, allow_unicode=True, sort_keys=False), encoding="utf-8"
        )
        print(f"  Created prepared dataset '{exp_name}'")
        print(f"    Config:        {frozen_cfg_path.name}")
        print(f"    System prompt: {src_system.name}")
        print(f"    User prompt:   {src_user.name}")
    else:
        print(f"  Resuming prepared dataset '{exp_name}' (using existing config snapshot)")

    return out_dir


# ---------------------------------------------------------------------------
# Phase 2: experiment folder initialisation (configuration.yaml snapshot)
# ---------------------------------------------------------------------------

_PHASE2_PROMPT_KEYS = [
    "system_prompt_file",
    "user_prompt_file",
    "training_system_prompt_file",
    "quality_system_prompt_file",
    "quality_user_prompt_file",
]

DEFAULT_TRAINING_SYSTEM_PROMPT: str = "config/prompts/sharegpt_system_prompt.txt"


def _resolve_prompt_key(cfg: dict[str, Any], key: str, default: str) -> str:
    """Return the prompt path from cfg[key] or *default* if absent."""
    v = cfg.get(key)
    return str(v) if isinstance(v, str) and v.strip() else default


def _find_prompt_source(name: str) -> Path | None:
    """Search for a prompt file by basename, returning its path or None.

    Search order (relative to CWD / server root):
    1. ``config/prompts/<name>``   — standard project location
    2. ``<name>``                  — bare basename relative to CWD (unusual)
    """
    for candidate in (Path("config/prompts") / name, Path(name)):
        if candidate.is_file():
            return candidate
    return None


def _build_prompt_map(cfg: dict[str, Any]) -> dict[str, Path]:
    """Build {config_key: source_path} for every prompt needed by *cfg*.

    When a config value is a bare basename (no directory separator), the file
    is located by :func:`_find_prompt_source`.  When it is a relative/absolute
    path, that path is used directly.
    """
    keys_and_defaults: list[tuple[str, str]] = [
        ("system_prompt_file", ""),
        ("user_prompt_file", ""),
        ("training_system_prompt_file", DEFAULT_TRAINING_SYSTEM_PROMPT),
        ("quality_system_prompt_file", DEFAULT_QUALITY_SYSTEM_PROMPT),
        ("quality_user_prompt_file", DEFAULT_QUALITY_USER_PROMPT),
    ]

    result: dict[str, Path] = {}
    for key, default in keys_and_defaults:
        raw = _resolve_prompt_key(cfg, key, default)
        if not raw:
            continue
        p = Path(raw)
        if p.parent == Path("."):
            # Bare basename — search in known locations
            found = _find_prompt_source(p.name)
            if found is not None:
                result[key] = found
            # If not found, leave out; caller will warn
        else:
            result[key] = p
    return result


def _copy_missing_prompts(exp_dir: Path, cfg: dict[str, Any], *, required_keys: tuple[str, ...] = ("system_prompt_file", "user_prompt_file")) -> list[str]:
    """Ensure all needed prompt files exist in *exp_dir*, copying missing ones.

    Copies from the source paths resolved by :func:`_build_prompt_map`.
    Returns list of filenames that were copied (empty if all already present).
    Raises ``SystemExit`` if a required prompt cannot be found.
    """
    prompt_map = _build_prompt_map(cfg)
    copied: list[str] = []
    for key, src in prompt_map.items():
        dest = exp_dir / src.name
        if dest.is_file():
            continue  # already present
        if not src.is_file():
            if key in required_keys:
                raise SystemExit(
                    f"select-answers: required prompt '{key}' not found at {src}\n"
                    f"  Cannot locate '{src.name}' — check config or add the file to config/prompts/."
                )
            print(
                f"  WARNING: optional prompt {key} not found: {src}; skipping",
                file=sys.stderr,
            )
            continue
        shutil.copy2(src, dest)
        copied.append(src.name)
    return copied


def init_prepared_dataset_v2(cfg: dict[str, Any], cfg_path: Path) -> Path:
    """Create or resume a prepared dataset folder for Phase 2 (configuration.yaml).

    **First run:** copies ALL configured prompt files and writes a frozen
    ``configuration.yaml`` snapshot with prompt paths rewritten to bare basenames.

    **Resume:** copies any prompt files that are missing from the folder (e.g.
    when the folder was manually migrated or prompt files were added after the
    first run).  The existing frozen ``configuration.yaml`` is left unchanged.

    Returns the experiment directory path.
    """
    exp_name: str = cfg["experiment"]
    out_dir = Path("data/datasets") / exp_name
    out_dir.mkdir(parents=True, exist_ok=True)

    frozen_cfg_path = out_dir / "configuration.yaml"

    if not frozen_cfg_path.exists():
        # --- First run ---
        # Validate required prompts
        prompt_map = _build_prompt_map(cfg)
        for key in ("system_prompt_file", "user_prompt_file"):
            p = prompt_map.get(key)
            if p is None or not p.is_file():
                raise SystemExit(f"select-answers: required {key} not found: {prompt_map.get(key)}")

        # Copy prompts into the experiment folder
        copied = _copy_missing_prompts(out_dir, cfg)

        # Write frozen config (prompt paths → bare basenames)
        frozen = rewrite_prompt_paths_for_freeze(dict(cfg))
        for key in list(frozen.keys()):
            if (
                key.endswith("_file")
                and key not in cfg
                and key not in ("system_prompt_file", "user_prompt_file")
            ):
                frozen.pop(key, None)
        frozen_cfg_path.write_text(
            yaml.dump(frozen, allow_unicode=True, sort_keys=False), encoding="utf-8"
        )
        print(f"  Created prepared dataset '{exp_name}' (Phase 2)")
        print(f"    Config:  {frozen_cfg_path.name}")
        for name in copied:
            print(f"    Prompt:  {name}")
    else:
        # --- Resume ---
        # Load the frozen config so we know which prompt files are expected.
        try:
            frozen_cfg = yaml.safe_load(frozen_cfg_path.read_text(encoding="utf-8")) or {}
        except Exception:
            frozen_cfg = {}
        # Merge: use frozen_cfg for bare basenames; caller's cfg may have full paths for new keys.
        merged_cfg = dict(frozen_cfg)
        for k, v in cfg.items():
            if k not in merged_cfg:
                merged_cfg[k] = v

        copied = _copy_missing_prompts(out_dir, merged_cfg)
        if copied:
            print(
                f"  Resuming prepared dataset '{exp_name}' "
                f"(copied {len(copied)} missing prompt file(s): {', '.join(copied)})"
            )
        else:
            print(f"  Resuming prepared dataset '{exp_name}' (using existing configuration.yaml snapshot)")

    return out_dir


# ---------------------------------------------------------------------------
# Phase 2: per-ticket pipeline
# ---------------------------------------------------------------------------


def process_ticket_phase2(
    ticket_rec: dict[str, Any],
    *,
    approach: str,
    agent_ids: set[int],
    system_template: str,
    user_template: str,
    training_system_prompt: str,
    quality_system_template: str,
    quality_user_template: str,
    gen_cfg: dict[str, Any],
    provider: Any,
    model_name: str | None,
    normalizer_cfg: Any,
    drop_short_gold_min_chars: int,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None, str, list[str], dict[str, Any] | None]:
    """Run the Phase 2 per-ticket ingest pipeline.

    Returns ``(answers_record, sharegpt_row, outcome, stderr_msgs, parse_failure_record)``.

    ``outcome`` is one of: ``skip``, ``llm``, ``parse_fail``, ``api_fail``.
    ``answers_record`` is the audit row (written to stage_2_audit.jsonl).
    ``sharegpt_row`` is the new primary output (written to sharegpt.jsonl).
    Both may be ``None`` when ``outcome`` is ``skip``.
    """
    from training.ingest.normalize import NormalizerConfig, normalize_ticket

    stderr_msgs: list[str] = []
    ticket = ticket_rec["ticket"]
    tid = ticket["id"]
    raw_comments = ticket_rec.get("comments", [])
    requester_id = ticket.get("requester_id")
    roles = classify_comments(raw_comments, agent_ids, requester_id)
    agent_indices = [j for j, r in enumerate(roles) if r == "Agent"]

    if not agent_indices:
        stderr_msgs.append(f"  SKIP ticket {tid}: no agent comments")
        return None, None, "skip", stderr_msgs, None

    if provider is None:
        raise RuntimeError(f"ticket {tid}: LLM required but provider is None")

    # Step 1: Normalize all comments via Phase 1 pipeline
    norm_ticket = normalize_ticket(ticket_rec, normalizer_cfg)
    normalized_comments = norm_ticket.comments

    # Build a synthetic ticket_rec from normalized comment bodies for prompting
    norm_bodies = [nc.text for nc in normalized_comments]
    norm_comments_for_prompt = [
        dict(c, body=norm_bodies[i] if i < len(norm_bodies) else (c.get("body") or ""))
        for i, c in enumerate(raw_comments)
    ]

    # Step 2: Gold selection LLM call (using normalized comment bodies)
    formatted = format_comments_for_prompt(norm_comments_for_prompt, roles)
    allow = ", ".join(str(i) for i in agent_indices)
    system = build_system_prompt(system_template, allow)
    user = build_user_prompt(user_template, ticket, formatted)

    try:
        raw_response = provider.query(system, user, gen_cfg)
    except Exception as e:
        error_type = getattr(e, "error_type", type(e).__name__)
        http_status = getattr(e, "http_status", None)
        retry_attempts = getattr(e, "retry_attempts", 0)
        final_reason = getattr(e, "final_reason", str(e))
        stderr_msgs.append(
            f"  API FAIL ticket {tid}: {error_type} (status={http_status}, retries={retry_attempts}) - {final_reason}"
        )
        stub = {
            "ticket_id": tid, "comment_id": None, "comment_idx": None,
            "answered": None, "parse_failed": False, "api_failed": True,
            "llm_response": None, "confidence": None, "source": "llm_api_fail",
            "model": model_name, "reasoning": None, "ticket_summary": None,
            "comments_summary": None, "error_type": error_type,
            "http_status": http_status, "retry_attempts": retry_attempts,
            "final_reason": final_reason,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        return stub, None, "api_fail", stderr_msgs, None

    parsed = parse_llm_response(raw_response)
    idx_val = parsed.get("comment_idx") if parsed else None
    index_invalid = (
        parsed is None
        or not isinstance(idx_val, int)
        or idx_val not in range(len(raw_comments))
    )
    if index_invalid:
        reason = _validation_failure_reason(parsed, num_comments=len(raw_comments))
        stderr_msgs.append(
            f"  PARSE FAIL ticket {tid}: could not extract valid answer from LLM output:\n"
            f"    {raw_response!r}"
        )
        fail_record = {
            "ticket_id": tid, "reason": reason, "system_prompt": system,
            "user_prompt": user, "llm_response": raw_response,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        stub = {
            "ticket_id": tid, "comment_id": None, "comment_idx": None,
            "answered": None, "parse_failed": True,
            "parse_failure_reason": reason, "llm_response": raw_response,
            "confidence": None, "source": "llm_parse_fail", "model": model_name,
            "reasoning": None, "ticket_summary": None, "comments_summary": None,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        return stub, None, "parse_fail", stderr_msgs, fail_record

    chosen_idx = idx_val
    if roles[chosen_idx] != "Agent":
        stderr_msgs.append(
            f"  WARN ticket {tid}: LLM chose comment {chosen_idx} which is {roles[chosen_idx]}, "
            f"not Agent. Falling back to first agent comment."
        )
        chosen_idx = agent_indices[0]
        parsed["confidence"] = "low"
        parsed["reasoning"] = (
            f"LLM chose non-agent comment {parsed['comment_idx']}; "
            f"fell back to first agent comment {chosen_idx}"
        )

    answered = bool(parsed["answered"])

    # Step 3: Gold text from normalized comment
    gold_nc = normalized_comments[chosen_idx] if chosen_idx < len(normalized_comments) else None
    gold_text_normalized = gold_nc.text.strip() if gold_nc else ""

    # Short gold filter (config flag, default on)
    if answered and drop_short_gold_min_chars > 0:
        if len(gold_text_normalized) < drop_short_gold_min_chars:
            stderr_msgs.append(
                f"  SKIP ticket {tid}: gold comment {chosen_idx} is {len(gold_text_normalized)} chars "
                f"(< {drop_short_gold_min_chars}); marking answered=false"
            )
            answered = False

    # Step 4: Quality grading on normalized comment[0]
    question_text = normalized_comments[0].text if normalized_comments else ""
    quality_result = run_quality_grading(
        question_text,
        quality_system_template=quality_system_template,
        quality_user_template=quality_user_template,
        gen_cfg=gen_cfg,
        provider=provider,
    )
    if quality_result is None:
        stderr_msgs.append(f"  WARN ticket {tid}: quality grading failed; defaulting to med/low")
        question_quality = "med"
        question_quality_confidence = "low"
    else:
        question_quality = quality_result["question_quality"]
        question_quality_confidence = quality_result["question_quality_confidence"]

    # Step 5: Build audit record (stage_2_audit.jsonl)
    answers_record: dict[str, Any] = {
        "ticket_id": tid,
        "comment_id": raw_comments[chosen_idx].get("id") if chosen_idx < len(raw_comments) else None,
        "comment_idx": chosen_idx,
        "answered": answered,
        "llm_response": raw_response,
        "confidence": parsed["confidence"],
        "source": "llm",
        "model": model_name,
        "reasoning": parsed["reasoning"],
        "ticket_summary": parsed.get("ticket_summary"),
        "comments_summary": parsed.get("comments_summary"),
        "question_quality": question_quality,
        "question_quality_confidence": question_quality_confidence,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    # Step 6: Build ShareGPT row (approach-specific)
    sharegpt_row: dict[str, Any] | None = None
    agent_idx_set = set(agent_indices)

    if approach == APPROACH_MULTI_TURN:
        sharegpt_row = build_multi_turn_row(
            system_prompt=training_system_prompt,
            normalized_ticket=norm_ticket,
            gold_comment_index=chosen_idx,
            agent_comment_indices=agent_idx_set,
            answered=answered,
            question_quality=question_quality,
            question_quality_confidence=question_quality_confidence,
        )

    elif approach == APPROACH_SUMMARIZE:
        q_summary = (parsed.get("ticket_summary") or "").strip()
        a_summary = (parsed.get("comments_summary") or "").strip()
        if not q_summary or not a_summary:
            stderr_msgs.append(
                f"  WARN ticket {tid}: empty ticket_summary or comments_summary; sharegpt row skipped"
            )
        else:
            sharegpt_row = build_summarize_row(
                system_prompt=training_system_prompt,
                ticket_id=tid,
                comment_idx=chosen_idx,
                question_summary=q_summary,
                answer_summary=a_summary,
                answered=answered,
                question_quality=question_quality,
                question_quality_confidence=question_quality_confidence,
            )

    return answers_record, sharegpt_row, "llm", stderr_msgs, None


# ---------------------------------------------------------------------------
# Ticket / comment helpers
# ---------------------------------------------------------------------------

def classify_comments(
    comments: list[dict[str, Any]],
    agent_ids: set[int],
    requester_id: int,
) -> list[str]:
    """Return a list of role labels ('Agent' or 'Customer') for each comment."""
    roles: list[str] = []
    for c in comments:
        aid = c.get("author_id")
        if isinstance(aid, int) and aid in agent_ids:
            roles.append("Agent")
        elif isinstance(aid, int) and aid == requester_id:
            roles.append("Customer")
        elif isinstance(aid, int) and aid not in agent_ids:
            roles.append("Customer")
        else:
            roles.append("Unknown")
    return roles


def format_comments_for_prompt(
    comments: list[dict[str, Any]],
    roles: list[str],
    max_body_chars: int = 2000,
) -> str:
    lines: list[str] = []
    for i, (c, role) in enumerate(zip(comments, roles)):
        visibility = "public" if c.get("public", True) else "private"
        body = (c.get("body") or "").strip()
        if len(body) > max_body_chars:
            body = body[:max_body_chars] + " [truncated]"
        body_oneline = body.replace("\r\n", "\n").replace("\r", "\n")
        lines.append(f"Comment {i} [{role}, {visibility}]: {body_oneline}")
    return "\n\n".join(lines)


# ---------------------------------------------------------------------------
# LLM prompt / response helpers
# ---------------------------------------------------------------------------

def build_system_prompt(template: str, agent_comment_indices: str) -> str:
    """Fill system template. ``agent_comment_indices`` is e.g. ``"1, 3, 5"`` (global Comment N)."""
    return template.format(agent_comment_indices=agent_comment_indices)


def build_user_prompt(
    template: str,
    ticket: dict[str, Any],
    formatted_comments: str,
) -> str:
    """Fill user template with ticket thread fields only."""
    return template.format(
        subject=ticket.get("subject", ""),
        status=ticket.get("status", ""),
        tags="(none)",
        formatted_comments=formatted_comments,
    )


def parse_llm_response(text: str) -> dict[str, Any] | None:
    """Parse JSON from LLM output. Returns None if not valid per ``SELECT_ANSWER_JSON_SCHEMA``."""
    return parse_select_answer_json(text)


def _validation_failure_reason(
    parsed: dict[str, Any] | None,
    *,
    num_comments: int,
) -> str:
    """Human-readable reason why LLM output failed validation."""
    if parsed is None:
        return (
            "Could not parse valid JSON from LLM output "
            "(expected JSON object with answered, comment_idx, confidence, reasoning, "
            "ticket_summary, comments_summary)."
        )
    idx = parsed.get("comment_idx")
    if not isinstance(idx, int):
        return "comment_idx was not a valid integer."
    if idx not in range(num_comments):
        return (
            f"comment_idx {idx} is out of range for this ticket "
            f"(valid indices: 0..{num_comments - 1})."
        )
    return "unknown validation failure"


def answer_row_is_valid_mapping(rec: dict[str, Any]) -> bool:
    """True when this row represents a completed LLM selection (not a parse-fail stub)."""
    if rec.get("parse_failed") is True:
        return False
    if rec.get("source") == "llm_parse_fail":
        return False
    if rec.get("source") == "llm_api_fail":
        return False
    return True


def ticket_ids_with_valid_mapping(by_ticket: dict[int, dict[str, Any]]) -> set[int]:
    return {tid for tid, rec in by_ticket.items() if answer_row_is_valid_mapping(rec)}


def is_non_agent_fallback_row(rec: dict[str, Any]) -> bool:
    """True when an answer row came from non-agent fallback selection."""
    if rec.get("source") != "llm":
        return False
    reason = rec.get("reasoning")
    if not isinstance(reason, str):
        return False
    return bool(_NON_AGENT_FALLBACK_REASON_RE.search(reason))


def should_drop_non_agent_fallback_row(rec: dict[str, Any], *, enabled: bool) -> bool:
    """Config-gated predicate used before appending to answers.jsonl."""
    return enabled and is_non_agent_fallback_row(rec)


def process_single_ticket(
    ticket_rec: dict[str, Any],
    *,
    agent_ids: set[int],
    system_template: str,
    user_template: str,
    gen_cfg: dict[str, Any],
    provider: Any,
    model_name: str | None,
) -> tuple[dict[str, Any] | None, str, list[str], dict[str, Any] | None]:
    """Classify ticket and optionally call the LLM.

    Returns ``(record_or_none, outcome, stderr_messages, parse_failure_record)``.
    ``outcome`` is one of: ``skip``, ``llm``, ``parse_fail``, ``api_fail``.
    ``record_or_none`` is set unless outcome is ``skip``.
    For ``parse_fail``, ``record`` is a stub row (``parse_failed: true``) for ``answers.jsonl``.
    ``parse_failure_record`` is set only for ``parse_fail`` — append to ``parse_failures.jsonl``.
    """
    stderr_msgs: list[str] = []
    ticket = ticket_rec["ticket"]
    tid = ticket["id"]
    comments = ticket_rec.get("comments", [])
    requester_id = ticket.get("requester_id")
    roles = classify_comments(comments, agent_ids, requester_id)
    agent_indices = [j for j, r in enumerate(roles) if r == "Agent"]

    if not agent_indices:
        stderr_msgs.append(f"  SKIP ticket {tid}: no agent comments")
        return None, "skip", stderr_msgs, None

    if provider is None:
        raise RuntimeError(f"ticket {tid}: LLM required but provider is None")

    formatted = format_comments_for_prompt(comments, roles)
    allow = ", ".join(str(i) for i in agent_indices)
    system = build_system_prompt(system_template, allow)
    user = build_user_prompt(user_template, ticket, formatted)
    try:
        raw_response = provider.query(system, user, gen_cfg)
    except Exception as e:
        error_type = getattr(e, "error_type", type(e).__name__)
        http_status = getattr(e, "http_status", None)
        retry_attempts = getattr(e, "retry_attempts", 0)
        final_reason = getattr(e, "final_reason", str(e))
        stderr_msgs.append(
            f"  API FAIL ticket {tid}: {error_type} (status={http_status}, retries={retry_attempts}) - {final_reason}"
        )
        stub = {
            "ticket_id": tid,
            "comment_id": None,
            "comment_idx": None,
            "answered": None,
            "parse_failed": False,
            "api_failed": True,
            "llm_response": None,
            "confidence": None,
            "source": "llm_api_fail",
            "model": model_name,
            "reasoning": None,
            "ticket_summary": None,
            "comments_summary": None,
            "error_type": error_type,
            "http_status": http_status,
            "retry_attempts": retry_attempts,
            "final_reason": final_reason,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        return stub, "api_fail", stderr_msgs, None
    parsed = parse_llm_response(raw_response)

    idx_val = parsed.get("comment_idx") if parsed else None
    index_invalid = (
        parsed is None
        or not isinstance(idx_val, int)
        or idx_val not in range(len(comments))
    )
    if index_invalid:
        reason = _validation_failure_reason(parsed, num_comments=len(comments))
        stderr_msgs.append(
            f"  PARSE FAIL ticket {tid}: could not extract valid answer from LLM output:\n"
            f"    {raw_response!r}"
        )
        fail_record = {
            "ticket_id": tid,
            "reason": reason,
            "system_prompt": system,
            "user_prompt": user,
            "llm_response": raw_response,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        stub = {
            "ticket_id": tid,
            "comment_id": None,
            "comment_idx": None,
            "answered": None,
            "parse_failed": True,
            "parse_failure_reason": reason,
            "llm_response": raw_response,
            "confidence": None,
            "source": "llm_parse_fail",
            "model": model_name,
            "reasoning": None,
            "ticket_summary": None,
            "comments_summary": None,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        return stub, "parse_fail", stderr_msgs, fail_record

    chosen_idx = idx_val
    if roles[chosen_idx] != "Agent":
        stderr_msgs.append(
            f"  WARN ticket {tid}: LLM chose comment {chosen_idx} which is {roles[chosen_idx]}, "
            f"not Agent. Falling back to first agent comment."
        )
        chosen_idx = agent_indices[0]
        parsed["confidence"] = "low"
        parsed["reasoning"] = (
            f"LLM chose non-agent comment {parsed['comment_idx']}; "
            f"fell back to first agent comment {chosen_idx}"
        )

    record = {
        "ticket_id": tid,
        "comment_id": comments[chosen_idx].get("id"),
        "comment_idx": chosen_idx,
        "answered": bool(parsed["answered"]),
        "llm_response": raw_response,
        "confidence": parsed["confidence"],
        "source": "llm",
        "model": model_name,
        "reasoning": parsed["reasoning"],
        "ticket_summary": parsed["ticket_summary"],
        "comments_summary": parsed["comments_summary"],
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return record, "llm", stderr_msgs, None


# ---------------------------------------------------------------------------
# Answers file I/O (append-only JSONL, dedup by last-write-wins)
# ---------------------------------------------------------------------------

def load_parse_failure_ticket_ids(path: Path) -> set[int]:
    """Ticket IDs that already failed validation; do not send to the LLM again."""
    ids: set[int] = set()
    if not path.is_file():
        return ids
    with path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
                ids.add(int(obj["ticket_id"]))
            except (json.JSONDecodeError, KeyError, TypeError, ValueError) as e:
                print(
                    f"select-answers: {path} line {line_no}: skip bad record: {e}",
                    file=sys.stderr,
                )
    return ids


def load_existing_answers(path: Path) -> dict[int, dict[str, Any]]:
    mapping: dict[int, dict[str, Any]] = {}
    if not path.is_file():
        return mapping
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            mapping[obj["ticket_id"]] = obj
    return mapping


def append_answer(path: Path, record: dict[str, Any]) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def append_parse_failure(path: Path, record: dict[str, Any]) -> None:
    """Append one JSON object per line (same pattern as ``answers.jsonl``)."""
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------------------
# Summary generation
# ---------------------------------------------------------------------------

def write_summary(
    exp_dir: Path,
    cfg: dict[str, Any],
    total_tickets: int,
    mapped_previous: int,
    mapped_this_run: int,
    llm_selected: int,
    skipped_no_agent: int,
    parse_failures: int,
    api_failures: int,
    dropped_non_agent_fallback_rows: int,
    confidence_counts: dict[str, int],
    *,
    not_answered_count: int = 0,
    limit_note: str | None = None,
    model_display: str | None = None,
    skipped_prior_validation_failures: int = 0,
    ndjson_total: int | None = None,
    date_window_bounds: DateWindowBounds | None = None,
    parallel_requests: int = 1,
    retry_attempts_total: int = 0,
    rate_limit_events_total: int = 0,
    pacing_wait_seconds_total: float = 0.0,
    backoff_seconds_total: float = 0.0,
) -> None:
    sys_path, usr_path = resolve_prompt_paths(cfg, exp_dir)
    system_text = sys_path.read_text(encoding="utf-8")
    user_text = usr_path.read_text(encoding="utf-8")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S %Z")

    if not model_display:
        model_display = "(unknown)"

    lines = [
        f"# Experiment: {cfg['experiment']}",
        "",
        f"**Run date**: {now}",
        f"**Model**: {model_display}",
        f"**Parallel requests**: {parallel_requests}",
    ]
    if date_window_bounds is not None and ndjson_total is not None:
        lines += [
            f"**Input**: {cfg['input']}",
            "",
            f"- NDJSON rows: {ndjson_total}",
            f"- Date window: {format_date_window_header(date_window_bounds)}",
            f"- Tickets in window: {total_tickets}",
            "",
        ]
    else:
        lines += [
            f"**Input**: {cfg['input']} ({total_tickets} tickets)",
            "",
        ]
    if limit_note:
        lines.append(f"**Run mode**: {limit_note}")
        lines.append("")
    lines += [
        "## Stats",
        "",
        f"- Total tickets: {total_tickets}",
        f"- Mapped (this run): {mapped_this_run}",
        f"- Mapped (previous runs): {mapped_previous}",
        f"- LLM-selected (all tickets with agent comments): {llm_selected}",
        f"- Not answered (no gold comment, LLM): {not_answered_count}",
        f"- Skipped (no agent comments): {skipped_no_agent}",
        f"- Parse failures (this run): {parse_failures}",
        f"- API failures (this run): {api_failures}",
        f"- Dropped (non-agent fallback rows): {dropped_non_agent_fallback_rows}",
        f"- Retry attempts (provider): {retry_attempts_total}",
        f"- Rate-limit events (provider): {rate_limit_events_total}",
        f"- Pacing wait seconds (provider): {pacing_wait_seconds_total:.2f}",
        f"- Backoff sleep seconds (provider): {backoff_seconds_total:.2f}",
        "",
    ]
    if skipped_prior_validation_failures:
        lines += [
            f"- Excluded (already in parse_failures.jsonl): {skipped_prior_validation_failures}",
            "",
        ]
    lines += ["## Confidence breakdown", ""]
    if date_window_bounds is not None:
        lines.append(
            "_(High / medium / low counts include only tickets in the configured date window.)_"
        )
        lines.append("")
    lines += [
        f"- High: {confidence_counts.get('high', 0)}",
        f"- Medium: {confidence_counts.get('medium', 0)}",
        f"- Low: {confidence_counts.get('low', 0)} (review recommended)",
        "",
        "## Prompt used",
        "",
        "### System (template snapshot)",
        "",
        "```",
        system_text.rstrip(),
        "```",
        "",
        "### User (template snapshot)",
        "",
        "```",
        user_text.rstrip(),
        "```",
        "",
    ]

    (exp_dir / "experiment_summary.md").write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Phase 2 main loop
# ---------------------------------------------------------------------------


def _load_prompt_template(path_str: str) -> str:
    """Read a prompt template from disk, raising SystemExit on failure."""
    p = Path(path_str)
    if not p.is_file():
        raise SystemExit(f"select-answers: prompt file not found: {p}")
    return p.read_text(encoding="utf-8")


def _run_select_answers_phase2(
    cfg: dict[str, Any],
    *,
    config_path: Path,
    dry_run: bool,
    limit: int | None,
    skip_llm_probe: bool,
    no_progress: bool,
) -> int:
    """Phase 2 main loop: normalise → select gold → grade quality → (summarize) → ShareGPT."""
    from training.ingest.normalize import NormalizerConfig

    approach: str = cfg["approach"]
    drop_non_agent_fallback_rows = bool(cfg.get("drop_non_agent_fallback_rows", False))
    drop_short_gold_min_chars = get_drop_short_gold_min_chars(cfg)

    input_path = Path(cfg["input"])
    if not input_path.is_file():
        print(f"select-answers: input not found: {input_path}", file=sys.stderr)
        return 1

    exp_dir = init_prepared_dataset_v2(cfg, config_path)
    audit_path = exp_dir / "stage_2_audit.jsonl"
    sharegpt_path = exp_dir / "sharegpt.jsonl"
    parse_failures_path = exp_dir / "parse_failures.jsonl"

    agent_ids_path = Path(cfg["agent_ids_config"])
    if not agent_ids_path.is_file():
        print(f"select-answers: agent_ids_config not found: {agent_ids_path}", file=sys.stderr)
        return 1
    agent_map = load_author_map(agent_ids_path)
    agent_ids = set(agent_map.keys())

    # Load tickets
    tickets: list[dict[str, Any]] = []
    with input_path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError as e:
                print(f"select-answers: line {line_no}: bad JSON: {e}", file=sys.stderr)
                return 1
            tickets.append(obj)

    ndjson_total = len(tickets)
    bounds = parse_date_window_from_config(cfg)
    scoped_ids: set[int] | None = None
    if bounds is not None:
        tickets_for_queue, missing_ts, outside_win = filter_tickets_by_date_window(tickets, bounds)
        scoped_ids = {
            int(t["ticket"]["id"])
            for t in tickets_for_queue
            if isinstance(t.get("ticket"), dict) and isinstance(t["ticket"].get("id"), int)
        }
        tickets = tickets_for_queue
    else:
        missing_ts = 0
        outside_win = 0

    existing = load_existing_answers(audit_path)
    successful_at_start = ticket_ids_with_valid_mapping(existing)
    failed_validation_ids = load_parse_failure_ticket_ids(parse_failures_path)

    # Load prompt templates — prefer the frozen copy in exp_dir; fall back to source path.
    def _read_prompt(key: str, default: str = "", *, required: bool = False) -> str:
        raw = _resolve_prompt_key(cfg, key, default)
        if not raw:
            if required:
                raise SystemExit(f"select-answers: prompt key '{key}' is missing from config")
            return ""
        name = Path(raw).name
        # 1. Frozen copy in experiment folder
        frozen_p = exp_dir / name
        if frozen_p.is_file():
            return frozen_p.read_text(encoding="utf-8")
        # 2. Source path as specified in config (may be relative from server root)
        src_p = Path(raw)
        if src_p.is_file():
            return src_p.read_text(encoding="utf-8")
        # 3. config/prompts/ relative to CWD
        default_p = Path("config/prompts") / name
        if default_p.is_file():
            return default_p.read_text(encoding="utf-8")
        if required:
            raise SystemExit(
                f"select-answers: required prompt '{key}' not found.\n"
                f"  Tried: {frozen_p}, {src_p}, {default_p}"
            )
        print(f"  WARNING: prompt '{key}' not found; using empty string.", file=sys.stderr)
        return ""

    sys_tmpl = _read_prompt("system_prompt_file", required=True)
    usr_tmpl = _read_prompt("user_prompt_file", required=True)
    training_system_prompt = _read_prompt(
        "training_system_prompt_file", DEFAULT_TRAINING_SYSTEM_PROMPT, required=True
    )
    quality_system_template = _read_prompt("quality_system_prompt_file", DEFAULT_QUALITY_SYSTEM_PROMPT)
    quality_user_template = _read_prompt("quality_user_prompt_file", DEFAULT_QUALITY_USER_PROMPT)

    if scoped_ids is not None:
        mapped_already = len(successful_at_start & scoped_ids)
    else:
        mapped_already = len(successful_at_start)

    pending_answers = [t for t in tickets if t["ticket"]["id"] not in successful_at_start]
    skipped_prior_validation_failures = sum(
        1 for t in pending_answers if t["ticket"]["id"] in failed_validation_ids
    )
    unmapped = [
        t for t in pending_answers if t["ticket"]["id"] not in failed_validation_ids
    ]
    unmapped_total = len(unmapped)
    limit_note: str | None = None
    if limit is not None:
        if limit < 1:
            print("select-answers: --limit must be >= 1", file=sys.stderr)
            return 1
        if len(unmapped) > limit:
            limit_note = f"Partial run: only the first {limit} unmapped ticket(s) (of {unmapped_total} unmapped)."
            unmapped = unmapped[:limit]
        else:
            limit_note = f"Limit {limit} requested; {len(unmapped)} unmapped ticket(s) to process (all fit under limit)."

    print(f"select-answers (Phase 2 / approach={approach}): experiment '{cfg['experiment']}'")
    print(f"  Drop short gold: {drop_short_gold_min_chars} chars")
    if bounds is not None:
        print(f"  Date window: {format_date_window_header(bounds)}")
        print(
            f"  Input: {input_path} (NDJSON rows: {ndjson_total}; "
            f"in window: {len(tickets)}; outside window: {outside_win})"
        )
        print(f"  Already mapped (in window): {mapped_already}")
    else:
        print(f"  Input: {input_path} ({len(tickets)} tickets)")
        print(f"  Already mapped: {mapped_already}")
    print(f"  Unmapped (queue): {unmapped_total}")
    print(f"  To process this run: {len(unmapped)}")

    if dry_run:
        print("  --dry-run: stopping here (no API client, no tickets processed)")
        return 0

    provider = None
    needs_llm = False
    for t in unmapped:
        raw_comments = t.get("comments", [])
        requester_id = t["ticket"].get("requester_id")
        roles = classify_comments(raw_comments, agent_ids, requester_id)
        if roles.count("Agent") >= 1:
            needs_llm = True
            break

    gen_cfg = cfg.get("generation", {})

    if needs_llm:
        print("  Resolving LLM provider...")
        provider = get_provider(cfg)
        if not skip_llm_probe:
            try:
                provider.probe(gen_cfg)
            except RuntimeError as e:
                print(f"select-answers: LLM probe failed: {e}", file=sys.stderr)
                return 1
            print("  LLM probe OK.")
        else:
            print("  Skipping LLM probe (--skip-llm-probe).")
    else:
        print("  No tickets with agent comments to process; skipping LLM load")

    model_name = provider.model_display_name if provider else None
    parallel_requests = 1
    if provider is not None:
        raw_parallel = getattr(provider, "max_parallel_requests", 1)
        if isinstance(raw_parallel, bool) or not isinstance(raw_parallel, int) or raw_parallel < 1:
            parallel_requests = 1
        else:
            parallel_requests = raw_parallel

    # Normalizer config: disable PII for speed (enable via config flag if desired)
    normalizer_cfg = NormalizerConfig(
        enable_pii_redaction=bool(cfg.get("enable_pii_redaction", False)),
        enable_talon=bool(cfg.get("enable_talon", True)),
    )

    stats_llm = 0
    stats_skipped = 0
    stats_parse_fail = 0
    stats_api_fail = 0
    stats_drop_non_agent_fallback = 0
    mapped_this_run = 0

    pbar = tqdm(
        total=len(unmapped),
        desc="select-answers",
        unit="ticket",
        disable=no_progress,
        dynamic_ncols=True,
    )

    def _handle_result_p2(
        result: tuple[dict[str, Any] | None, dict[str, Any] | None, str, list[str], dict[str, Any] | None],
    ) -> None:
        nonlocal stats_skipped, stats_llm, mapped_this_run, stats_parse_fail, stats_api_fail, stats_drop_non_agent_fallback
        answers_rec, sharegpt_row, outcome, msgs, fail_detail = result
        for m in msgs:
            tqdm.write(m, file=sys.stderr)
        dropped = False
        if answers_rec is not None and outcome == "llm" and should_drop_non_agent_fallback_row(
            answers_rec, enabled=drop_non_agent_fallback_rows
        ):
            dropped = True
            stats_drop_non_agent_fallback += 1
            tqdm.write(
                f"  DROP ticket {answers_rec.get('ticket_id')}: non-agent fallback row removed by config",
                file=sys.stderr,
            )
        if answers_rec is not None and not dropped:
            append_answer(audit_path, answers_rec)
        if sharegpt_row is not None and not dropped:
            append_answer(sharegpt_path, sharegpt_row)
        if outcome == "parse_fail" and fail_detail is not None:
            append_parse_failure(parse_failures_path, fail_detail)
        if outcome == "skip":
            stats_skipped += 1
        elif outcome == "llm":
            stats_llm += 1
            if not dropped:
                mapped_this_run += 1
        elif outcome == "parse_fail":
            stats_parse_fail += 1
        elif outcome == "api_fail":
            stats_api_fail += 1
        pbar.update(1)

    def _process(ticket_rec: dict[str, Any]) -> tuple:
        return process_ticket_phase2(
            ticket_rec,
            approach=approach,
            agent_ids=agent_ids,
            system_template=sys_tmpl,
            user_template=usr_tmpl,
            training_system_prompt=training_system_prompt,
            quality_system_template=quality_system_template,
            quality_user_template=quality_user_template,
            gen_cfg=gen_cfg,
            provider=provider,
            model_name=model_name,
            normalizer_cfg=normalizer_cfg,
            drop_short_gold_min_chars=drop_short_gold_min_chars,
        )

    if parallel_requests == 1:
        for ticket_rec in unmapped:
            _handle_result_p2(_process(ticket_rec))
    else:
        with ThreadPoolExecutor(max_workers=parallel_requests) as executor:
            for result in executor.map(_process, unmapped):
                _handle_result_p2(result)
    pbar.close()

    print(
        f"\nselect-answers (Phase 2): done. "
        f"mapped={mapped_this_run} (llm={stats_llm}), "
        f"skipped={stats_skipped}, parse_failures={stats_parse_fail}, api_failures={stats_api_fail}"
    )
    print(f"  Audit log: {audit_path}")
    print(f"  ShareGPT (primary): {sharegpt_path}")
    return 0


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def run_select_answers(
    *,
    config_path: Path,
    dry_run: bool = False,
    limit: int | None = None,
    skip_llm_probe: bool = False,
    no_progress: bool = False,
) -> int:
    cfg = load_config(config_path)

    # Phase 2 path: configuration.yaml with approach field
    if _is_phase2_config(cfg):
        return _run_select_answers_phase2(
            cfg=cfg,
            config_path=config_path,
            dry_run=dry_run,
            limit=limit,
            skip_llm_probe=skip_llm_probe,
            no_progress=no_progress,
        )

    # Legacy path (answer_selection.yaml, schema_version 1)
    drop_non_agent_fallback_rows = bool(cfg.get("drop_non_agent_fallback_rows", False))

    input_path = Path(cfg["input"])
    if not input_path.is_file():
        print(f"select-answers: input not found: {input_path}", file=sys.stderr)
        return 1

    exp_dir = init_prepared_dataset(cfg, config_path)
    answers_path = exp_dir / "answers.jsonl"
    parse_failures_path = exp_dir / "parse_failures.jsonl"

    agent_ids_path = Path(cfg["agent_ids_config"])
    if not agent_ids_path.is_file():
        print(f"select-answers: agent_ids_config not found: {agent_ids_path}", file=sys.stderr)
        return 1
    agent_map = load_author_map(agent_ids_path)
    agent_ids = set(agent_map.keys())

    # Load tickets
    tickets: list[dict[str, Any]] = []
    with input_path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError as e:
                print(f"select-answers: line {line_no}: bad JSON: {e}", file=sys.stderr)
                return 1
            tickets.append(obj)

    ndjson_total = len(tickets)
    bounds = parse_date_window_from_config(cfg)
    scoped_ids: set[int] | None = None
    if bounds is not None:
        tickets_for_queue, missing_ts, outside_win = filter_tickets_by_date_window(tickets, bounds)
        scoped_ids = {
            int(t["ticket"]["id"])
            for t in tickets_for_queue
            if isinstance(t.get("ticket"), dict) and isinstance(t["ticket"].get("id"), int)
        }
        tickets = tickets_for_queue
    else:
        missing_ts = 0
        outside_win = 0

    existing = load_existing_answers(answers_path)
    successful_at_start = ticket_ids_with_valid_mapping(existing)
    failed_validation_ids = load_parse_failure_ticket_ids(parse_failures_path)
    sys_path, usr_path = resolve_prompt_paths(cfg, exp_dir)
    system_template = sys_path.read_text(encoding="utf-8")
    user_template = usr_path.read_text(encoding="utf-8")

    if scoped_ids is not None:
        mapped_already = len(successful_at_start & scoped_ids)
    else:
        mapped_already = len(successful_at_start)

    pending_answers = [t for t in tickets if t["ticket"]["id"] not in successful_at_start]
    skipped_prior_validation_failures = sum(
        1 for t in pending_answers if t["ticket"]["id"] in failed_validation_ids
    )
    unmapped = [
        t for t in pending_answers if t["ticket"]["id"] not in failed_validation_ids
    ]
    unmapped_total = len(unmapped)
    limit_note: str | None = None
    if limit is not None:
        if limit < 1:
            print("select-answers: --limit must be >= 1", file=sys.stderr)
            return 1
        if len(unmapped) > limit:
            limit_note = f"Partial run: only the first {limit} unmapped ticket(s) (of {unmapped_total} unmapped)."
            unmapped = unmapped[:limit]
        else:
            limit_note = f"Limit {limit} requested; {len(unmapped)} unmapped ticket(s) to process (all fit under limit)."

    print(f"select-answers: experiment '{cfg['experiment']}'")
    print(f"  Drop non-agent fallback rows: {'on' if drop_non_agent_fallback_rows else 'off'}")
    if bounds is not None:
        print(f"  Date window: {format_date_window_header(bounds)}")
        print(
            f"  Input: {input_path} (NDJSON rows: {ndjson_total}; "
            f"in window: {len(tickets)}; outside window: {outside_win}; "
            f"excluded missing/invalid {bounds.field}: {missing_ts})"
        )
        print(f"  Already mapped (in window): {mapped_already}")
    else:
        print(f"  Input: {input_path} ({len(tickets)} tickets)")
        print(f"  Already mapped: {mapped_already}")
    if skipped_prior_validation_failures:
        print(
            f"  Excluded (prior LLM validation failures in {parse_failures_path.name}): "
            f"{skipped_prior_validation_failures}"
        )
    print(f"  Unmapped (queue): {unmapped_total}")
    print(f"  To process this run: {len(unmapped)}")
    if limit is not None and limit_note:
        print(f"  {limit_note}")

    if dry_run:
        print("  --dry-run: stopping here (no API client, no tickets processed)")
        return 0

    # Load LLM whenever any unmapped ticket has at least one agent comment
    provider = None
    needs_llm = False
    for t in unmapped:
        comments = t.get("comments", [])
        requester_id = t["ticket"].get("requester_id")
        roles = classify_comments(comments, agent_ids, requester_id)
        if roles.count("Agent") >= 1:
            needs_llm = True
            break

    gen_cfg = cfg.get("generation", {})

    if needs_llm:
        print("  Resolving LLM provider...")
        provider = get_provider(cfg)
        if not skip_llm_probe:
            try:
                provider.probe(gen_cfg)
            except RuntimeError as e:
                print(f"select-answers: LLM probe failed: {e}", file=sys.stderr)
                return 1
            print("  LLM probe OK (smoke inference completed).")
        else:
            print("  Skipping LLM probe (--skip-llm-probe).")
    else:
        print("  No tickets with agent comments to process; skipping LLM load")

    model_name = provider.model_display_name if provider else None
    parallel_requests = 1
    if provider is not None:
        raw_parallel = getattr(provider, "max_parallel_requests", 1)
        if isinstance(raw_parallel, bool) or not isinstance(raw_parallel, int) or raw_parallel < 1:
            parallel_requests = 1
        else:
            parallel_requests = raw_parallel
        print(f"  LLM endpoint concurrency: {parallel_requests}")
        rpm = getattr(provider, "configured_rate_limit_rpm", None)
        tpm = getattr(provider, "configured_rate_limit_tpm", None)
        if rpm is None and tpm is None:
            print("  LLM endpoint limits: RPM=unbounded, TPM=unbounded")
        else:
            rpm_label = str(rpm) if isinstance(rpm, int) else "unbounded"
            tpm_label = str(tpm) if isinstance(tpm, int) else "unbounded"
            print(f"  LLM endpoint limits: RPM={rpm_label}, TPM={tpm_label}")

    stats_llm = 0
    stats_skipped = 0
    stats_parse_fail = 0
    stats_api_fail = 0
    stats_drop_non_agent_fallback = 0
    mapped_this_run = 0

    pbar = tqdm(
        total=len(unmapped),
        desc="select-answers",
        unit="ticket",
        disable=no_progress,
        dynamic_ncols=True,
    )

    def _handle_result(
        result: tuple[dict[str, Any] | None, str, list[str], dict[str, Any] | None],
    ) -> None:
        nonlocal stats_skipped, stats_llm, mapped_this_run, stats_parse_fail, stats_api_fail, stats_drop_non_agent_fallback
        record, outcome, msgs, fail_detail = result
        for m in msgs:
            tqdm.write(m, file=sys.stderr)
        dropped = False
        if record is not None and outcome == "llm" and should_drop_non_agent_fallback_row(
            record,
            enabled=drop_non_agent_fallback_rows,
        ):
            dropped = True
            stats_drop_non_agent_fallback += 1
            tqdm.write(
                f"  DROP ticket {record.get('ticket_id')}: non-agent fallback reasoning row removed by config",
                file=sys.stderr,
            )
        if record is not None:
            if not dropped:
                append_answer(answers_path, record)
        if outcome == "parse_fail" and fail_detail is not None:
            append_parse_failure(parse_failures_path, fail_detail)
        if outcome == "skip":
            stats_skipped += 1
        elif outcome == "llm":
            stats_llm += 1
            if not dropped:
                mapped_this_run += 1
        elif outcome == "parse_fail":
            stats_parse_fail += 1
        elif outcome == "api_fail":
            stats_api_fail += 1
        pbar.update(1)
        pbar.set_postfix(
            llm=stats_llm,
            skip=stats_skipped,
            fail=stats_parse_fail,
            api_fail=stats_api_fail,
            drop=stats_drop_non_agent_fallback,
        )

    if parallel_requests == 1:
        for ticket_rec in unmapped:
            result = process_single_ticket(
                ticket_rec,
                agent_ids=agent_ids,
                system_template=system_template,
                user_template=user_template,
                gen_cfg=gen_cfg,
                provider=provider,
                model_name=model_name,
            )
            _handle_result(result)
    else:
        with ThreadPoolExecutor(max_workers=parallel_requests) as executor:
            for result in executor.map(
                lambda ticket_rec: process_single_ticket(
                    ticket_rec,
                    agent_ids=agent_ids,
                    system_template=system_template,
                    user_template=user_template,
                    gen_cfg=gen_cfg,
                    provider=provider,
                    model_name=model_name,
                ),
                unmapped,
            ):
                _handle_result(result)
    pbar.close()

    # Confidence breakdown from answers file (scoped to date window when configured)
    all_answers = load_existing_answers(answers_path)
    confidence_counts: dict[str, int] = {"high": 0, "medium": 0, "low": 0}
    not_answered_total = 0
    for ans in all_answers.values():
        if not answer_row_is_valid_mapping(ans):
            continue
        tid = ans.get("ticket_id")
        if scoped_ids is not None:
            if not isinstance(tid, int) or tid not in scoped_ids:
                continue
        level = ans.get("confidence", "low")
        confidence_counts[level] = confidence_counts.get(level, 0) + 1
        if (
            ans.get("answered") is False
            or ans.get("answer_status") == "not_answered"
            or ans.get("selected") is False
        ):
            not_answered_total += 1

    write_summary(
        exp_dir=exp_dir,
        cfg=cfg,
        total_tickets=len(tickets),
        mapped_previous=mapped_already,
        mapped_this_run=mapped_this_run,
        llm_selected=stats_llm,
        skipped_no_agent=stats_skipped,
        parse_failures=stats_parse_fail,
        api_failures=stats_api_fail,
        dropped_non_agent_fallback_rows=stats_drop_non_agent_fallback,
        confidence_counts=confidence_counts,
        not_answered_count=not_answered_total,
        limit_note=limit_note,
        model_display=model_name,
        skipped_prior_validation_failures=skipped_prior_validation_failures,
        ndjson_total=ndjson_total if bounds is not None else None,
        date_window_bounds=bounds,
        parallel_requests=parallel_requests,
        retry_attempts_total=int(getattr(provider, "total_retry_attempts", 0)) if provider else 0,
        rate_limit_events_total=int(getattr(provider, "total_rate_limit_events", 0)) if provider else 0,
        pacing_wait_seconds_total=float(getattr(provider, "total_pacing_wait_seconds", 0.0))
        if provider
        else 0.0,
        backoff_seconds_total=float(getattr(provider, "total_backoff_seconds", 0.0)) if provider else 0.0,
    )

    print(
        f"\nselect-answers: done. "
        f"mapped={mapped_this_run} (llm={stats_llm}), "
        f"skipped={stats_skipped}, parse_failures={stats_parse_fail}, "
        f"api_failures={stats_api_fail}, dropped_non_agent_fallback={stats_drop_non_agent_fallback}"
    )
    print(f"  Answers:  {answers_path}")
    print(f"  Parse failures (JSONL):  {parse_failures_path}")
    print(f"  Summary:  {exp_dir / 'experiment_summary.md'}")

    return 0
