"""SFT split/export helpers (Phase 4: filter/split only; no HTML/body stripping).

Ingest builds ChatML ``messages`` (system/user/assistant). Legacy ``sharegpt_conversations_to_hf_messages``
remains for tests and any remaining conversation-shaped fixtures.
"""

from __future__ import annotations

from typing import Any, Literal

from training.ingest.chatml import validate_chatml_row

MinQuality = Literal["high", "med", "low"]

_QUALITY_RANK: dict[str, int] = {"high": 3, "med": 2, "low": 1}


def quality_meets_floor(question_quality: str, floor: MinQuality) -> bool:
    """True if ``question_quality`` is at or above *floor* (high > med > low)."""
    q = str(question_quality).strip()
    rq = _QUALITY_RANK.get(q, 0)
    fq = _QUALITY_RANK[floor]
    return rq >= fq


def validate_export_sharegpt_row(row: dict[str, Any]) -> list[str]:
    """Validate a dataset JSONL row for export-sft (strict ``ticket_id``)."""
    errs = validate_chatml_row(row)
    tid = row.get("ticket_id")
    if not isinstance(tid, int):
        errs.append("ticket_id must be an int")
    return errs


def sharegpt_conversations_to_hf_messages(conversations: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Map ShareGPT turns to HF chat ``messages`` (system/user/assistant)."""
    role_map = {"system": "system", "human": "user", "gpt": "assistant"}
    out: list[dict[str, str]] = []
    for turn in conversations:
        if not isinstance(turn, dict):
            continue
        from_ = turn.get("from")
        val = turn.get("value")
        if from_ not in role_map or not isinstance(val, str):
            continue
        out.append({"role": role_map[str(from_)], "content": val})
    return out


def last_assistant_content(messages: list[dict[str, str]]) -> str:
    """Content of the last assistant message, or empty string."""
    for m in reversed(messages):
        if m.get("role") == "assistant":
            c = m.get("content")
            return str(c).strip() if isinstance(c, str) else ""
    return ""


def last_user_content(messages: list[dict[str, str]]) -> str:
    """Content of the last user message, or empty string."""
    for m in reversed(messages):
        if m.get("role") == "user":
            c = m.get("content")
            return str(c).strip() if isinstance(c, str) else ""
    return ""


def sft_supervision_content(messages: list[dict[str, str]], row: dict[str, Any]) -> str:
    """Text used as the SFT training target: assistant turn for agent gold, user turn for customer gold."""
    gfr = row.get("gold_from_role")
    if gfr == "customer":
        return last_user_content(messages)
    return last_assistant_content(messages)


def apply_platinum_to_conversations(conversations: list[dict[str, Any]], ideal: str) -> bool:
    """Set the last ``gpt`` turn ``value`` to *ideal* (stripped). Returns True if a turn was updated."""
    ideal_stripped = ideal.strip()
    for i in range(len(conversations) - 1, -1, -1):
        t = conversations[i]
        if isinstance(t, dict) and t.get("from") == "gpt":
            t["value"] = ideal_stripped
            return True
    return False


def apply_platinum_to_messages(messages: list[dict[str, Any]], ideal: str) -> bool:
    """Set the last assistant turn's ``content`` to *ideal* (stripped). Returns True if updated."""
    ideal_stripped = ideal.strip()
    for i in range(len(messages) - 1, -1, -1):
        m = messages[i]
        if isinstance(m, dict) and m.get("role") == "assistant":
            m["content"] = ideal_stripped
            return True
    return False


def dedupe_sharegpt_by_ticket_id(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Later lines win when the same ``ticket_id`` appears more than once."""
    by_tid: dict[int, dict[str, Any]] = {}
    for row in rows:
        tid = row.get("ticket_id")
        if isinstance(tid, int):
            by_tid[tid] = row
    return list(by_tid.values())


def load_sharegpt_rows(path: Any) -> list[dict[str, Any]]:
    """Load all non-empty JSON objects from a JSONL file (order preserved)."""
    import json
    from pathlib import Path

    p = Path(path)
    rows: list[dict[str, Any]] = []
    with p.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError as e:
                raise SystemExit(f"export-sft: {p} line {line_no}: {e}") from e
            if isinstance(obj, dict):
                rows.append(obj)
            else:
                raise SystemExit(f"export-sft: {p} line {line_no}: expected JSON object")
    return rows
