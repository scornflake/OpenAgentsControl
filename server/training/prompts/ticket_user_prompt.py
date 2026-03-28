"""User-turn strings for Approach A / B / C / D.

Generic SFT JSONL does not embed ``messages``; training/eval/chat assemble turns
via ``build_messages_from_generic_row`` and these formatters so one change applies everywhere.

**C** — multi-turn full thread (ordered ``prior_comments`` → user/assistant turns).
**D** — multi-turn summary-conditioned (split user turns; same facts as B).
"""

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
    return "\n\n".join(parts)


def format_approach_b(ticket: dict[str, Any], ticket_summary: str) -> str:
    """Subject, tags, problem summary (Approach B)."""
    subject = (ticket.get("subject") or "").strip()
    ts = (ticket_summary or "").strip()
    return (
        f"Subject: {subject}\n\n"
        "Tags: (none)\n\n"
        f"Problem summary:\n{ts}"
    )


def format_approach_a_web(*, subject: str, request: str) -> str:
    """Build an Approach A-compatible user message from web-form fields."""
    req = (request or "").strip()
    subj = (subject or "").strip()
    return (
        f"Subject: {subj}\n\n"
        "Tags: (none)\n\n"
        f"Ticket description (web form):\n{req}\n\n"
        f"Thread so far:\n(no prior comments)"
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


def _ticket_header_user_content(ticket: dict[str, Any]) -> str:
    """Subject, tags line, optional web-form description (no thread). Used by Approach C."""
    subject = (ticket.get("subject") or "").strip()
    desc = (ticket.get("description") or "").strip()
    desc = desc.replace("\r\n", "\n").replace("\r", "\n")
    parts = [
        f"Subject: {subject}",
        "Tags: (none)",
    ]
    if desc:
        parts.append(f"Ticket description (web form):\n{desc}")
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


def build_messages_from_generic_row(row: dict[str, Any], *, approach: str) -> list[dict[str, str]]:
    """Convert generic Stage-5 row to chat ``messages`` for training/eval."""
    if approach == "C":
        return build_messages_approach_c(row)
    if approach == "D":
        return build_messages_approach_d(row)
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
