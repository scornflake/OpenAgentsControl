from __future__ import annotations

import html
import re
from typing import Any, Sequence

# Zendesk duplicate ticket: last comment is a system note that the real thread is elsewhere.
MERGED_REDIRECT_PREFIX = "This request was closed and merged"

# Same phrase list as docs/detect_spam.md (parity with reference SpamDetector).
# Short tokens (e.g. "eth") can false-positive on legitimate text; tune if needed.
DEFAULT_SPAM_PHRASES: tuple[str, ...] = (
    "eth coins",
    "eth",
    "unclaimed coin",
    "unclaimed bitcoin",
    "receipt of your coins",
    "miss out on your coins",
    "bitcoin",
    "your coins",
    "coin receipt",
    "coin balance",
    "verify your wallet",
    "acne",
)


def is_spam_ticket(
    ticket: dict[str, Any],
    spam_phrases: Sequence[str] | None = None,
) -> bool:
    """
    True if any phrase appears in subject or description (case-insensitive substring match).
    """
    phrases = spam_phrases if spam_phrases is not None else DEFAULT_SPAM_PHRASES
    subj = str(ticket.get("subject") or "").lower()
    desc = str(ticket.get("description") or "").lower()
    hay = f"{subj}\n{desc}"
    return any(p.lower() in hay for p in phrases)


def should_skip_ticket(ticket: dict[str, Any]) -> bool:
    """Privacy scrub or spam: omit from export / downstream."""
    if str(ticket.get("subject") or "") == "SCRUBBED":
        return True
    return is_spam_ticket(ticket)


def _comment_leading_plain_text(body: Any) -> str:
    """Strip HTML-ish markup and entities so we can match Zendesk merge notices."""
    raw = str(body or "")
    no_tags = re.sub(r"<[^>]+>", "", raw)
    return html.unescape(no_tags).strip()


def last_comment_is_merged_redirect(record: dict[str, Any]) -> bool:
    """
    True when the last thread comment begins with Zendesk's merged-duplicate notice.
    Those tickets are shells; the real conversation lives on another request id.
    """
    comments = record.get("comments")
    if not isinstance(comments, list) or not comments:
        return False
    last = comments[-1]
    if not isinstance(last, dict):
        return False
    lead = _comment_leading_plain_text(last.get("body"))
    return lead.startswith(MERGED_REDIRECT_PREFIX)


def skip_reason_for_stored_export(record: dict[str, Any]) -> str | None:
    """
    If this record should be skipped, return a short reason (for logging); else None.
    """
    raw = record.get("ticket")
    if not isinstance(raw, dict):
        return None
    if str(raw.get("subject") or "") == "SCRUBBED":
        return "SCRUBBED"
    if is_spam_ticket(raw):
        return "spam"
    if last_comment_is_merged_redirect(record):
        return "merged_redirect"
    return None


def should_skip_stored_export(record: dict[str, Any]) -> bool:
    """
    Second-pass filter for raw per-ticket JSON ({ "ticket", "comments", ... }).
    Use when walking data/raw_zendesk/*.json (e.g. to-ndjson).
    """
    return skip_reason_for_stored_export(record) is not None
