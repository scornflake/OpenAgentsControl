"""Per-field token counts for Zendesk NDJSON records (stage 2 size gate)."""

from __future__ import annotations

from typing import Any

# OpenAI-style tokenizer for recent chat models (GPT-4o family).
DEFAULT_TIKTOKEN_ENCODING = "o200k_base"


def field_token_count(text: Any, *, enc: Any) -> int:
    """Token count for a single string field; ``None`` / non-str treated as empty."""
    if not isinstance(text, str):
        text = str(text or "")
    return len(enc.encode(text))


def skip_reason_oversized_fields(
    out_obj: dict[str, Any],
    *,
    enc: Any,
    max_tokens: int,
) -> str | None:
    """
    If any ``ticket.description`` or ``comments[i].body`` exceeds ``max_tokens``, return a stable
    skip reason; else ``None``. If ``max_tokens <= 0``, never skip.
    """
    if max_tokens <= 0:
        return None

    ticket = out_obj.get("ticket")
    if isinstance(ticket, dict):
        desc = ticket.get("description")
        if field_token_count(desc, enc=enc) > max_tokens:
            return "oversized_description"

    comments = out_obj.get("comments")
    if isinstance(comments, list):
        for i, c in enumerate(comments):
            if not isinstance(c, dict):
                continue
            body = c.get("body")
            if field_token_count(body, enc=enc) > max_tokens:
                return f"oversized_comment_{i}"

    return None
