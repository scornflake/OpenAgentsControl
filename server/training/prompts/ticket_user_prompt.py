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
    desc = (ticket.get("description") or "").strip()
    desc = desc.replace("\r\n", "\n").replace("\r", "\n")
    parts = [
        f"Subject: {subject}",
        "Tags: (none)",
    ]
    if desc:
        parts.append(f"Ticket description (web form):\n{desc}")
    parts.append("Thread so far:\n" + thread)
    parts.append("Write the next public agent reply. Be accurate and on-brand.")
    return "\n\n".join(parts)


def format_approach_b(ticket: dict[str, Any], ticket_summary: str) -> str:
    """Subject, tags, problem summary (Approach B)."""
    subject = (ticket.get("subject") or "").strip()
    ts = (ticket_summary or "").strip()
    return (
        f"Subject: {subject}\n\n"
        "Tags: (none)\n\n"
        f"Problem summary:\n{ts}\n\n"
        f"Write the next agent reply. Be accurate and on-brand."
    )


def format_approach_a_web(*, subject: str, request: str) -> str:
    """Build an Approach A-compatible user message from web-form fields."""
    req = (request or "").strip()
    subj = (subject or "").strip()
    return (
        f"Subject: {subj}\n\n"
        "Tags: (none)\n\n"
        f"Ticket description (web form):\n{req}\n\n"
        f"Thread so far:\n(no prior comments)\n\n"
        f"Write the next public agent reply. Be accurate and on-brand."
    )


def ticket_stub(*, subject: str = "") -> dict[str, Any]:
    """Minimal ticket dict for ``format_approach_b`` in CLI (stage 9)."""
    return {"subject": subject or "", "tags": []}


def format_approach_a_from_prior_comments(ticket: dict[str, Any], prior_comments: list[dict[str, Any]]) -> str:
    """Build Approach A prompt from generic SFT row fields."""
    comments: list[dict[str, Any]] = []
    roles: list[str] = []
    for item in prior_comments:
        if not isinstance(item, dict):
            continue
        comments.append(
            {
                "body": str(item.get("body") or ""),
                "public": bool(item.get("public", True)),
            }
        )
        role_raw = item.get("role")
        role = str(role_raw).strip() if isinstance(role_raw, str) else "Unknown"
        roles.append(role or "Unknown")
    return format_approach_a(ticket, comments, roles, up_to=len(comments))


def build_messages_from_generic_row(row: dict[str, Any], *, approach: str) -> list[dict[str, str]]:
    """Convert generic Stage-5 row to chat ``messages`` for training/eval."""
    if approach not in ("A", "B"):
        raise ValueError(f"invalid approach: {approach!r}")
    system_prompt = row.get("system_prompt")
    if not isinstance(system_prompt, str) or not system_prompt.strip():
        raise ValueError("missing system_prompt")
    ticket = row.get("ticket")
    if not isinstance(ticket, dict):
        raise ValueError("missing ticket")
    if approach == "A":
        prior = row.get("prior_comments")
        if not isinstance(prior, list):
            raise ValueError("missing prior_comments for approach A")
        user_text = format_approach_a_from_prior_comments(ticket, prior)
    else:
        ts = row.get("ticket_summary")
        if not isinstance(ts, str):
            raise ValueError("missing ticket_summary for approach B")
        user_text = format_approach_b(ticket, ts)
    assistant_target = row.get("assistant_target")
    if not isinstance(assistant_target, str) or not assistant_target.strip():
        raise ValueError("missing assistant_target")
    return [
        {"role": "system", "content": system_prompt.strip()},
        {"role": "user", "content": user_text},
        {"role": "assistant", "content": assistant_target.strip()},
    ]
