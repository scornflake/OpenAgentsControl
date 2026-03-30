"""Build ShareGPT-format conversation rows from normalized tickets (Phase 2).

ShareGPT format used by Unsloth / LLaMA-Factory / Axolotl training pipelines::

    {
        "conversations": [
            {"from": "system",  "value": "...system prompt..."},
            {"from": "human",   "value": "...user turn..."},
            {"from": "gpt",     "value": "...assistant turn..."}
        ],
        "ticket_id": 123,
        "comment_idx": 1,
        "answered": true,
        "suppressed": false,
        "gold_from_role": "agent",
        "question_quality": "high",
        "question_quality_confidence": "high"
    }

Approach semantics
------------------
**multi-turn** (replaces old approach C):
    - First human turn: normalized ``comment[0]`` text (includes prepended subject).
    - Subsequent turns: prior comments interleaved as human/gpt based on author role.
    - Final turn: normalized gold comment — **gpt** if gold author is staff, **human** if gold is a customer resolution.

**summarize** (replaces old approach D):
    - Single human turn: ``ticket_summary`` from the gold-selection JSON (customer voice).
    - Single gpt turn: ``comments_summary`` from the gold-selection JSON.
    - No prior-comment turns; no separate summarize LLM step.

Both formats include top-level ``comment_idx``, ``answered``, ``suppressed``, ``gold_from_role``,
``question_quality``, and ``question_quality_confidence`` — used by Phase 3+ for filtering.
"""

from __future__ import annotations

from typing import Any, Literal

from training.ingest.normalize import NormalizedTicket


# ---------------------------------------------------------------------------
# Public type aliases
# ---------------------------------------------------------------------------

ConversationTurn = dict[str, str]  # {"from": "human"|"gpt"|"system", "value": str}
ShareGPTRow = dict[str, Any]
GoldFromRole = Literal["agent", "customer"]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_turn(from_: str, value: str) -> ConversationTurn:
    return {"from": from_, "value": value.strip()}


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
) -> ShareGPTRow | None:
    """Build a ShareGPT row for the ``multi-turn`` approach.

    The first human turn is ``comment[0]`` (normalized, with subject already
    prepended by the Phase 1 normalizer).  Prior comments (indices 1 …
    gold_comment_index - 1) are added as human/gpt turns based on whether the
    author is an agent.  The final turn is the gold comment: **gpt** when
    ``gold_from_role == "agent"``, **human** when the gold is a customer comment.

    Returns ``None`` if the normalized ticket has no comments or if the gold
    comment index is out of range.
    """
    comments = normalized_ticket.comments
    if not comments:
        return None
    if gold_comment_index not in range(len(comments)):
        return None

    turns: list[ConversationTurn] = [_make_turn("system", system_prompt)]

    # First human turn — normalized comment[0] (includes subject prefix)
    c0 = comments[0]
    turns.append(_make_turn("human", c0.text))

    # Interleaved prior comments: indices 1 … gold_comment_index - 1
    for i in range(1, gold_comment_index):
        if i >= len(comments):
            break
        c = comments[i]
        role = "gpt" if i in agent_comment_indices else "human"
        if c.text.strip():
            turns.append(_make_turn(role, c.text))

    # Final turn: gold comment (assistant target only when staff wrote it)
    gold_nc = comments[gold_comment_index]
    final_from: str = "gpt" if gold_from_role == "agent" else "human"
    turns.append(_make_turn(final_from, gold_nc.text))

    return _assemble_row(
        turns=turns,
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
) -> ShareGPTRow | None:
    """Build a ShareGPT row for the ``summarize`` approach.

    Single human turn (selection ``ticket_summary``) → single gpt turn
    (selection ``comments_summary``).

    Returns ``None`` if either summary is empty.
    """
    if not question_summary.strip() or not answer_summary.strip():
        return None

    turns: list[ConversationTurn] = [
        _make_turn("system", system_prompt),
        _make_turn("human", question_summary),
        _make_turn("gpt", answer_summary),
    ]

    return _assemble_row(
        turns=turns,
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
    turns: list[ConversationTurn],
    ticket_id: int | str | None,
    comment_idx: int,
    answered: bool,
    suppressed: bool,
    gold_from_role: GoldFromRole,
    question_quality: str,
    question_quality_confidence: str,
) -> ShareGPTRow:
    row: ShareGPTRow = {
        "conversations": turns,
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


def validate_sharegpt_row(row: dict[str, Any]) -> list[str]:
    """Return a list of validation error strings (empty = valid)."""
    errors: list[str] = []

    convs = row.get("conversations")
    if not isinstance(convs, list) or not convs:
        errors.append("conversations must be a non-empty list")
    else:
        for i, turn in enumerate(convs):
            if not isinstance(turn, dict):
                errors.append(f"conversations[{i}] must be a dict")
                continue
            if turn.get("from") not in ("system", "human", "gpt"):
                errors.append(f"conversations[{i}].from must be system|human|gpt")
            if not isinstance(turn.get("value"), str):
                errors.append(f"conversations[{i}].value must be a string")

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
