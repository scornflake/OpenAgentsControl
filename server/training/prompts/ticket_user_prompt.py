"""Assemble chat ``messages`` for SFT / eval / chat.

Rows from **export-sft** on **ChatML** pipeline data embed HF ``messages`` directly; use
:func:`messages_for_sft_row` to prefer those. When a row has no non-empty ``messages`` list,
:func:`build_messages_from_generic_row` builds chat turns from generic ticket fields
(**multi-turn** / **C** — thread via ``prior_comments``; **summarize** / **D** — summary-conditioned).
"""

from __future__ import annotations

from typing import Any


def ticket_stub(*, subject: str = "") -> dict[str, Any]:
    """Minimal ticket dict for summarize-style prompts (e.g. stage 9 terminal chat)."""
    return {"subject": subject or "", "tags": []}


def _ticket_header_user_content(ticket: dict[str, Any]) -> str:
    """Subject, tags line, optional opening message from ``ticket.description`` (no thread)."""
    subject = (ticket.get("subject") or "").strip()
    desc = (ticket.get("description") or "").strip()
    desc = desc.replace("\r\n", "\n").replace("\r", "\n")
    parts = [
        f"Subject: {subject}",
        "Tags: (none)",
    ]
    if desc:
        parts.append(f"Initial message:\n{desc}")
    return "\n\n".join(parts)


def _one_comment_body_text(item: dict[str, Any]) -> str:
    body = str(item.get("body") or "").strip()
    return body.replace("\r\n", "\n").replace("\r", "\n")


def build_messages_approach_c(row: dict[str, Any]) -> list[dict[str, str]]:
    """Multi-turn: ticket header as first user turn, then each prior comment body only (user/assistant from role)."""
    system_prompt = row.get("system_prompt")
    if not isinstance(system_prompt, str) or not system_prompt.strip():
        raise ValueError("missing system_prompt")
    ticket = row.get("ticket")
    if not isinstance(ticket, dict):
        raise ValueError("missing ticket")
    prior = row.get("prior_comments")
    if not isinstance(prior, list):
        raise ValueError("missing prior_comments for approach C")
    assistant_target = row.get("assistant_target")
    if not isinstance(assistant_target, str) or not assistant_target.strip():
        raise ValueError("missing assistant_target")

    msgs: list[dict[str, str]] = [{"role": "system", "content": system_prompt.strip()}]
    header = _ticket_header_user_content(ticket)
    msgs.append({"role": "user", "content": header})

    for item in prior:
        if not isinstance(item, dict):
            continue
        role_raw = item.get("role")
        role = str(role_raw).strip() if isinstance(role_raw, str) else "Unknown"
        chat_role = "assistant" if role == "Agent" else "user"
        body = _one_comment_body_text(item)
        msgs.append({"role": chat_role, "content": body})

    msgs.append({"role": "assistant", "content": assistant_target.strip()})
    return msgs


def build_messages_approach_d(row: dict[str, Any]) -> list[dict[str, str]]:
    """Summary-conditioned multi-turn: subject/tags as first user, problem summary as second user."""
    system_prompt = row.get("system_prompt")
    if not isinstance(system_prompt, str) or not system_prompt.strip():
        raise ValueError("missing system_prompt")
    ticket = row.get("ticket")
    if not isinstance(ticket, dict):
        raise ValueError("missing ticket")
    ts = row.get("ticket_summary")
    if not isinstance(ts, str):
        raise ValueError("missing ticket_summary for approach D")
    assistant_target = row.get("assistant_target")
    if not isinstance(assistant_target, str) or not assistant_target.strip():
        raise ValueError("missing assistant_target")

    subject = (ticket.get("subject") or "").strip()
    u1 = f"Subject: {subject}\n\nTags: (none)"
    u2 = f"Problem summary:\n{(ts or '').strip()}"
    return [
        {"role": "system", "content": system_prompt.strip()},
        {"role": "user", "content": u1},
        {"role": "user", "content": u2},
        {"role": "assistant", "content": assistant_target.strip()},
    ]


def messages_for_inference(
    *,
    approach: str,
    system_text: str,
    ticket: dict[str, Any],
    prior_comments: list[dict[str, Any]] | None = None,
    ticket_summary: str | None = None,
) -> list[dict[str, str]]:
    """Chat prefix for generation (no gold assistant): same layout as training, last turn dropped."""
    row: dict[str, Any] = {
        "system_prompt": system_text,
        "ticket": ticket,
        "prior_comments": list(prior_comments or []),
        "ticket_summary": (ticket_summary if ticket_summary is not None else ""),
        "assistant_target": ".",
    }
    msgs = build_messages_from_generic_row(row, approach=approach)
    return msgs[:-1]


def ticket_prompt_text_from_messages(msgs: list[dict[str, str]]) -> str:
    """All user-visible turns before the final assistant (gold), for eval/judge display."""
    if len(msgs) < 2:
        return ""
    parts: list[str] = []
    for m in msgs[:-1]:
        if not isinstance(m, dict):
            continue
        if m.get("role") == "system":
            continue
        if m.get("role") == "user":
            c = m.get("content")
            if isinstance(c, str) and c.strip():
                parts.append(c.strip())
    return "\n\n".join(parts)


def messages_for_sft_row(row: dict[str, Any], *, approach: str) -> list[dict[str, str]]:
    """Resolve chat ``messages`` for one SFT JSONL object.

    Uses embedded ``messages`` when present (typical after ``export-sft``). Otherwise builds
    from generic ticket fields (``system_prompt``, ``ticket``, ``prior_comments``, …).
    """
    pre = row.get("messages")
    if isinstance(pre, list) and len(pre) > 0:
        return pre
    return build_messages_from_generic_row(row, approach=approach)


def build_messages_from_generic_row(row: dict[str, Any], *, approach: str) -> list[dict[str, str]]:
    """Build chat ``messages`` from a generic (non–embedded-messages) Stage-5 row."""
    if approach in ("multi-turn", "C"):
        return build_messages_approach_c(row)
    if approach in ("summarize", "D"):
        return build_messages_approach_d(row)
    raise ValueError(
        f"invalid approach: {approach!r} (expected multi-turn, summarize, or legacy C/D aliases)"
    )
