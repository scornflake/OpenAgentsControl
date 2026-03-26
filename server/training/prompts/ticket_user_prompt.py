"""User-turn strings for Approach A / B — must match ``export_sft`` / ``train.jsonl``."""

from __future__ import annotations

from typing import Any


def format_approach_a(
    ticket: dict[str, Any],
    comments: list[dict[str, Any]],
    roles: list[str],
    *,
    up_to: int,
) -> str:
    """Serialize comments[0:up_to] with [Customer]/[Agent] labels (Approach A)."""
    lines: list[str] = []
    for i in range(up_to):
        if i >= len(comments):
            break
        c = comments[i]
        role = roles[i] if i < len(roles) else "Unknown"
        label = "Customer" if role == "Customer" else ("Agent" if role == "Agent" else role)
        body = (c.get("body") or "").strip()
        body = body.replace("\r\n", "\n").replace("\r", "\n")
        pub = "public" if c.get("public", True) else "private"
        lines.append(f"[{label}, {pub}] {body}")
    thread = "\n\n".join(lines) if lines else "(no prior comments)"
    subject = (ticket.get("subject") or "").strip()
    tags = ticket.get("tags") or []
    tag_s = ", ".join(tags) if isinstance(tags, list) and tags else "(none)"
    desc = (ticket.get("description") or "").strip()
    desc = desc.replace("\r\n", "\n").replace("\r", "\n")
    parts = [
        f"Subject: {subject}",
        f"Tags: {tag_s}",
    ]
    if desc:
        parts.append(f"Ticket description (web form):\n{desc}")
    parts.append("Thread so far:\n" + thread)
    parts.append("Write the next public agent reply. Be accurate and on-brand.")
    return "\n\n".join(parts)


def format_approach_b(ticket: dict[str, Any], ticket_summary: str) -> str:
    """Subject, tags, problem summary (Approach B)."""
    subject = (ticket.get("subject") or "").strip()
    tags = ticket.get("tags") or []
    tag_s = ", ".join(tags) if isinstance(tags, list) and tags else "(none)"
    ts = (ticket_summary or "").strip()
    return (
        f"Subject: {subject}\n\n"
        f"Tags: {tag_s}\n\n"
        f"Problem summary:\n{ts}\n\n"
        f"Write the next agent reply. Be accurate and on-brand."
    )


def format_approach_a_web(*, subject: str, tags: list[str] | None = None, request: str) -> str:
    """Build an Approach A-compatible user message from web-form fields."""
    tag_s = ", ".join([t.strip() for t in (tags or []) if t and t.strip()]) or "(none)"
    req = (request or "").strip()
    subj = (subject or "").strip()
    return (
        f"Subject: {subj}\n\n"
        f"Tags: {tag_s}\n\n"
        f"Ticket description (web form):\n{req}\n\n"
        f"Thread so far:\n(no prior comments)\n\n"
        f"Write the next public agent reply. Be accurate and on-brand."
    )


def ticket_stub(*, subject: str = "", tags: list[str] | None = None) -> dict[str, Any]:
    """Minimal ticket dict for ``format_approach_b`` in CLI (stage 9)."""
    return {"subject": subject or "", "tags": list(tags) if tags else []}
