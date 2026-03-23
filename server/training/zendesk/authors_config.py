from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from training.zendesk.fields_config import ProjectionError


def load_author_map(path: Path) -> dict[int, str]:
    """Load `authors: {zendesk_user_id: display_name}` from YAML."""
    raw_text = path.read_text(encoding="utf-8")
    doc = yaml.safe_load(raw_text)
    if not isinstance(doc, dict):
        raise ProjectionError(f"authors config {path}: root must be a mapping")
    authors = doc.get("authors")
    if authors is None:
        raise ProjectionError(f"authors config {path}: missing 'authors' mapping")
    if not isinstance(authors, dict):
        raise ProjectionError(f"authors config {path}: 'authors' must be a mapping")

    out: dict[int, str] = {}
    for k, v in authors.items():
        kid = _coerce_int_key(k, path)
        if not isinstance(v, str) or not v.strip():
            raise ProjectionError(f"authors config {path}: invalid name for id {kid!r}")
        if kid in out:
            raise ProjectionError(f"authors config {path}: duplicate id {kid}")
        out[kid] = v.strip()
    return out


def _coerce_int_key(k: Any, path: Path) -> int:
    if type(k) is int:
        return k
    if isinstance(k, str) and k.strip().isdigit():
        return int(k.strip())
    raise ProjectionError(f"authors config {path}: author id must be an integer, got {k!r}")


def validate_agent_comment_authors(
    record: dict[str, Any],
    author_map: dict[int, str],
    *,
    ticket_ctx: str,
) -> None:
    """
    Every comment whose author_id is not the ticket requester must appear in author_map
    (staff/agent replies). Skips validation for comments without integer author_id.
    """
    ticket = record.get("ticket")
    if not isinstance(ticket, dict):
        raise ProjectionError(f"{ticket_ctx}: ticket must be an object")
    validate_requester_for_agent_check(ticket, ticket_ctx)
    requester_id = ticket["requester_id"]

    comments = record.get("comments")
    if not isinstance(comments, list):
        raise ProjectionError(f"{ticket_ctx}: comments must be an array")

    for i, c in enumerate(comments):
        if not isinstance(c, dict):
            continue
        aid = c.get("author_id")
        if type(aid) is not int:
            raise ProjectionError(f"{ticket_ctx} comments[{i}]: author_id must be an integer")
        if aid == requester_id:
            continue
        if aid not in author_map:
            raise ProjectionError(
                f"{ticket_ctx} comments[{i}]: author_id {aid} not in zendesk_author_ids.yaml; "
                "add it there or disable --validate-agent-authors"
            )


def validate_requester_for_agent_check(ticket: dict[str, Any], ticket_ctx: str) -> None:
    if type(ticket.get("requester_id")) is not int:
        raise ProjectionError(
            f"{ticket_ctx}: ticket.requester_id must be an integer when using --validate-agent-authors"
        )
