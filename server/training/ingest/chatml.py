"""Build ChatML (OpenAI chat) rows from normalized tickets (Phase 2).

Each row has a ``messages`` array of ``{"role", "content"}`` turns (system / user / assistant)
plus ticket metadata used by later stages.

**multi-turn**
    First user turn: normalized ``comment[0]`` (subject included). Prior comments are
    interleaved as user/assistant by author role. Final turn is the gold comment:
    **assistant** when ``gold_from_role == "agent"``, **user** when gold is a customer comment.

**summarize**
    One user turn (``ticket_summary``) and one assistant turn (``comments_summary``).
"""

from __future__ import annotations

from typing import Any, Literal

from training.ingest.normalize import NormalizedTicket


# ---------------------------------------------------------------------------
# Public type aliases
# ---------------------------------------------------------------------------

ChatMLRow = dict[str, Any]
GoldFromRole = Literal["agent", "customer"]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _msg(role: Literal["system", "user", "assistant"], content: str) -> dict[str, str]:
    return {"role": role, "content": content.strip()}


# ---------------------------------------------------------------------------
# Multi-turn builder
# ---------------------------------------------------------------------------


def build_multi_turn_row(
    *,
    system_prompt: str,
    normalized_ticket: NormalizedTicket,
    gold_comment_index: int,
    agent_comment_indices: set[int],
    answered: bool,
    suppressed: bool,
    gold_from_role: GoldFromRole,
    question_quality: str,
    question_quality_confidence: str,
) -> ChatMLRow | None:
    """Build a ChatML row for the ``multi-turn`` approach."""
    comments = normalized_ticket.comments
    if not comments:
        return None
    if gold_comment_index not in range(len(comments)):
        return None

    messages: list[dict[str, str]] = [_msg("system", system_prompt)]

    c0 = comments[0]
    messages.append(_msg("user", c0.text))

    for i in range(1, gold_comment_index):
        if i >= len(comments):
            break
        c = comments[i]
        role = "assistant" if i in agent_comment_indices else "user"
        if c.text.strip():
            messages.append(_msg(role, c.text))

    gold_nc = comments[gold_comment_index]
    final_role: Literal["user", "assistant"] = "assistant" if gold_from_role == "agent" else "user"
    messages.append(_msg(final_role, gold_nc.text))

    return _assemble_row(
        messages=messages,
        ticket_id=normalized_ticket.ticket_id,
        comment_idx=gold_comment_index,
        answered=answered,
        suppressed=suppressed,
        gold_from_role=gold_from_role,
        question_quality=question_quality,
        question_quality_confidence=question_quality_confidence,
    )


# ---------------------------------------------------------------------------
# Summarize builder
# ---------------------------------------------------------------------------


def build_summarize_row(
    *,
    system_prompt: str,
    ticket_id: int | str | None,
    comment_idx: int,
    question_summary: str,
    answer_summary: str,
    answered: bool,
    suppressed: bool,
    gold_from_role: GoldFromRole,
    question_quality: str,
    question_quality_confidence: str,
) -> ChatMLRow | None:
    """Build a ChatML row for the ``summarize`` approach."""
    if not question_summary.strip() or not answer_summary.strip():
        return None

    messages: list[dict[str, str]] = [
        _msg("system", system_prompt),
        _msg("user", question_summary),
        _msg("assistant", answer_summary),
    ]

    return _assemble_row(
        messages=messages,
        ticket_id=ticket_id,
        comment_idx=comment_idx,
        answered=answered,
        suppressed=suppressed,
        gold_from_role=gold_from_role,
        question_quality=question_quality,
        question_quality_confidence=question_quality_confidence,
    )


# ---------------------------------------------------------------------------
# Row assembly
# ---------------------------------------------------------------------------


def _assemble_row(
    *,
    messages: list[dict[str, str]],
    ticket_id: int | str | None,
    comment_idx: int,
    answered: bool,
    suppressed: bool,
    gold_from_role: GoldFromRole,
    question_quality: str,
    question_quality_confidence: str,
) -> ChatMLRow:
    row: ChatMLRow = {
        "messages": messages,
        "ticket_id": ticket_id,
        "comment_idx": comment_idx,
        "answered": answered,
        "suppressed": suppressed,
        "gold_from_role": gold_from_role,
        "question_quality": question_quality,
        "question_quality_confidence": question_quality_confidence,
    }
    return row


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

VALID_QUALITY_VALUES: frozenset[str] = frozenset({"high", "med", "low"})
VALID_CONFIDENCE_VALUES: frozenset[str] = frozenset({"high", "low"})
VALID_GOLD_FROM_ROLE: frozenset[str] = frozenset({"agent", "customer"})


def validate_chatml_row(row: dict[str, Any]) -> list[str]:
    """Return a list of validation error strings (empty = valid)."""
    errors: list[str] = []

    msgs = row.get("messages")
    if not isinstance(msgs, list) or not msgs:
        errors.append("messages must be a non-empty list")
    else:
        for i, m in enumerate(msgs):
            if not isinstance(m, dict):
                errors.append(f"messages[{i}] must be a dict")
                continue
            if m.get("role") not in ("system", "user", "assistant"):
                errors.append(f"messages[{i}].role must be system|user|assistant")
            c = m.get("content")
            if not isinstance(c, str):
                errors.append(f"messages[{i}].content must be a string")
        if msgs and isinstance(msgs[0], dict) and msgs[0].get("role") != "system":
            errors.append("messages[0].role must be system")

    if not isinstance(row.get("answered"), bool):
        errors.append("answered must be a boolean")
    if not isinstance(row.get("suppressed"), bool):
        errors.append("suppressed must be a boolean")
    gfr = row.get("gold_from_role")
    if gfr not in VALID_GOLD_FROM_ROLE:
        errors.append(f"gold_from_role must be one of {sorted(VALID_GOLD_FROM_ROLE)}")
    ci = row.get("comment_idx")
    if ci is not None and not isinstance(ci, int):
        errors.append("comment_idx must be an int when present")
    elif isinstance(ci, int) and ci < 0:
        errors.append("comment_idx must be >= 0")
    if row.get("question_quality") not in VALID_QUALITY_VALUES:
        errors.append(f"question_quality must be one of {sorted(VALID_QUALITY_VALUES)}")
    if row.get("question_quality_confidence") not in VALID_CONFIDENCE_VALUES:
        errors.append(f"question_quality_confidence must be one of {sorted(VALID_CONFIDENCE_VALUES)}")

    return errors
